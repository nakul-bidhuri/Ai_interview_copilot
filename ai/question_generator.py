import json
import random
from typing import Dict, Any, List, Optional
from ai.llm import call_llm, clean_json_response
from ai.adaptive_engine import SessionContext


def generate_adaptive_question(
    context: SessionContext,
    request_new_question: bool = False,
    api_key: Optional[str] = None,
    provider: str = "gemini"
) -> Dict[str, Any]:
    """
    Dynamically generates the next question for the candidate based on:
    - Candidate resume and background
    - Target role and company
    - Selected interview mode
    - Current difficulty (Beginner, Intermediate, Advanced)
    - Previous questions and answers
    - Detected weak areas in the skill map
    - Intelligent follow-up logic based on what the candidate just answered
    - 'New Question' requests (same skill tested differently without penalty)
    """
    resume_summary = context.resume_data.get("projects_summary", "General software engineering background")
    skills = ", ".join(context.resume_data.get("skills", [])) or "Python, SQL, Web Development"
    grace_years = context.grace_years

    # Determine previous question & answer context
    last_q_text = ""
    last_answer_text = ""
    last_topic = ""
    last_score = 7.0

    if context.questions:
        last_q = context.questions[-1]
        last_q_text = last_q.get("question", "")
        last_topic = last_q.get("topic", "")
        attempts = last_q.get("attempts", [])
        if attempts:
            last_answer_text = attempts[-1].get("answer", "")
            last_score = attempts[-1].get("coaching", {}).get("score", 7.0)

    # Decide strategy
    strategy = "STANDARD_NEXT"
    target_topic = ""

    if request_new_question:
        strategy = "ALTERNATIVE_SAME_SKILL"
        target_topic = last_topic or "Core Technical"
    elif last_answer_text and len(last_answer_text.split()) > 25 and random.random() < 0.5 and not last_q.get("type", "").startswith("Follow-up"):
        # Intelligent follow-up question
        strategy = "INTELLIGENT_FOLLOWUP"
    elif context.weaknesses and random.random() < 0.4:
        # Smart weakness reinforcement
        strategy = "WEAKNESS_PRACTICE"
        target_topic = random.choice(context.weaknesses)

    q_number = len(context.questions) + 1

    system_instruction = (
        f"You are {context.persona}, conducting an adaptive, professional mock interview for a student "
        f"applying for '{context.target_role}' at '{context.target_company or 'a top tech company'}'. "
        f"Mode: {context.interview_mode}. Current Difficulty: {context.current_difficulty}. "
        "Your mission is to ask sharp, realistic, highly tailored questions that build real interview competence. "
        "Always respond in valid parseable JSON only."
    )

    prompt = f"""
GENERATE THE NEXT ADAPTIVE INTERVIEW QUESTION (Question #{q_number}):

CANDIDATE: {context.candidate_name}
TARGET ROLE: {context.target_role}
TARGET COMPANY: {context.target_company or 'Tech Industry'}
EXPERIENCE LEVEL: {context.experience_level}
GRACE / CAREER GAP: {grace_years} year(s)
INTERVIEW MODE: {context.interview_mode}
CURRENT DIFFICULTY: {context.current_difficulty}
KEY RESUME SKILLS: {skills}
RESUME PROJECTS & HIGHLIGHTS:
{resume_summary}

PREVIOUS TOPICS COVERED:
{', '.join(context.topics_covered) if context.topics_covered else 'None yet (First Question)'}

LAST QUESTION: "{last_q_text}"
LAST CANDIDATE ANSWER: "{last_answer_text}"
LAST SCORE: {last_score}/10
DETECTED WEAK AREAS: {', '.join(context.weaknesses) if context.weaknesses else 'None yet'}
STRATEGY: {strategy}
TARGET TOPIC HINT: {target_topic}

GENERATION RULES:
1. If STRATEGY is 'ALTERNATIVE_SAME_SKILL':
   - Generate a fresh question testing the same topic/skill ({target_topic}) from a different angle or scenario.
   - Do NOT penalize or shame the candidate.
2. If STRATEGY is 'INTELLIGENT_FOLLOWUP':
   - Pick an exact technology, trade-off, or architectural choice the candidate mentioned in their last answer.
   - Formulate a natural conversational follow-up (e.g. "You mentioned choosing X, why did you pick that over Y?", "What happens if that API times out?", "What was your specific personal contribution?").
3. If STRATEGY is 'WEAKNESS_PRACTICE':
   - Target the candidate's detected weak area ({target_topic}) with clear, scaffolded difficulty to help them build confidence.
4. If STRATEGY is 'STANDARD_NEXT':
   - Advance to an uncovered topic aligned with the interview mode ({context.interview_mode}).
   - Calibrate strictly to difficulty: {context.current_difficulty}.
   - Never repeat a question already asked.

RETURN STRICT JSON WITH THIS SCHEMA:
{{
  "id": {q_number},
  "topic": "Specific Skill/Topic Name (e.g. DBMS Indexing, REST API Auth, Behavioral STAR, System Scalability)",
  "type": "Initial Question / Follow-up Question / Alternative Question / Deep Dive",
  "difficulty": "{context.current_difficulty}",
  "question": "Conversational, direct, professional question ready for audio walkie-talkie speech",
  "focus": "What the interviewer is evaluating in this question",
  "hint_for_candidate": "Concise advice on how to structure a winning answer (1-2 sentences)"
}}
"""

    raw_response = call_llm(
        prompt=prompt,
        system_instruction=system_instruction,
        api_key=api_key,
        provider=provider,
        temperature=0.65
    )

    try:
        cleaned = clean_json_response(raw_response)
        data = json.loads(cleaned)
        if "question" in data and "topic" in data:
            data["id"] = q_number
            data["difficulty"] = context.current_difficulty
            return data
    except Exception as e:
        print(f"[Question Generator] JSON parse failed: {e}. Raw: {raw_response[:150]}")

    # Fallback Adaptive Simulator
    return simulate_adaptive_question(context, strategy, target_topic, q_number)


def simulate_adaptive_question(
    context: SessionContext,
    strategy: str,
    target_topic: str,
    q_number: int
) -> Dict[str, Any]:
    """Fallback generator providing realistic adaptive questions offline."""
    role = context.target_role
    diff = context.current_difficulty
    mode = context.interview_mode

    if strategy == "ALTERNATIVE_SAME_SKILL":
        return {
            "id": q_number,
            "topic": target_topic or "Problem Solving",
            "type": "Alternative Question",
            "difficulty": diff,
            "question": f"No problem at all! Let's explore {target_topic or 'a related scenario'} from another perspective: Can you walk me through a situation where you had to debug an unexpected error or performance bottleneck?",
            "focus": "Debugging methodology, analytical reasoning, and practical problem-solving.",
            "hint_for_candidate": "Explain your step-by-step diagnostic process: isolating the bug, checking logs, and verifying the fix."
        }

    if strategy == "INTELLIGENT_FOLLOWUP":
        followup_pool = [
            f"You mentioned using that technology stack in your project. If you were rebuilding that system today for 100x the users, what specific bottleneck would you refactor first?",
            f"Regarding the project you just described, how did you handle data validation, edge cases, or potential service failures?",
            f"What was the single most difficult technical challenge you personally tackled in that implementation, and what did you learn from it?"
        ]
        return {
            "id": q_number,
            "topic": "Project Deep Dive",
            "type": "Follow-up Question",
            "difficulty": diff,
            "question": random.choice(followup_pool),
            "focus": "Architectural depth, personal ownership, and scalability foresight.",
            "hint_for_candidate": "Be specific about technical trade-offs rather than generic high-level descriptions."
        }

    if strategy == "WEAKNESS_PRACTICE":
        return {
            "id": q_number,
            "topic": target_topic,
            "type": "Skill Reinforcement",
            "difficulty": diff,
            "question": f"Let's strengthen our discussion around {target_topic}. In modern application development, how do you ensure high reliability and clean code structure when implementing {target_topic}?",
            "focus": f"Fundamental mastery and structured reasoning in {target_topic}.",
            "hint_for_candidate": f"Focus on core principles of {target_topic}, common pitfalls, and best practices."
        }

    # Standard progression based on mode & q_number
    if "HR" in mode or "Behavioral" in mode:
        q_pool = [
            ("Behavioral (STAR)", "Tell me about a time when you had to work with a difficult team member or conflicting priorities. How did you handle it?"),
            ("Grace Years & Growth", "Could you share an experience where you had to learn a completely new framework or recover from an unexpected delay or setback?"),
            ("Leadership & Impact", "Describe a project where you took initiative beyond what was formally assigned to you.")
        ]
    elif "Resume" in mode or "Project" in mode:
        q_pool = [
            ("Architecture Overview", "Walk me through the high-level architecture of your primary resume project. What led you to your key architectural choices?"),
            ("Technical Decisions", "What alternative libraries or databases did you evaluate before settling on your chosen stack, and why did you reject the alternatives?"),
            ("Security & Performance", "How did you ensure security, authentication, and optimal response times across your application endpoints?")
        ]
    else:  # Mixed / Technical / Pressure
        q_pool = [
            ("Introduction & Narrative", f"Welcome! Walk me through your technical background, your key projects, and why you are targeting this {role} role."),
            ("System Design & APIs", "When designing a scalable RESTful API or backend service, how do you handle state, rate limiting, and database indexing?"),
            ("Concurrency & Error Handling", "Imagine an asynchronous job fails halfway through execution. How would you design idempotency and error recovery?"),
            ("Behavioral & Accountability", "Tell me about a high-pressure situation where a production bug occurred right before a deadline. How did you react?")
        ]

    chosen_topic, chosen_q = q_pool[(q_number - 1) % len(q_pool)]

    return {
        "id": q_number,
        "topic": chosen_topic,
        "type": "Initial Question",
        "difficulty": diff,
        "question": chosen_q,
        "focus": f"Evaluates {chosen_topic} at {diff} level.",
        "hint_for_candidate": "Structure your response with clear headlines, concrete examples, and measurable outcomes."
    }
