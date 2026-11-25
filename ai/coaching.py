import json
from typing import Dict, Any, Optional
from ai.llm import call_llm, clean_json_response


def evaluate_answer_realtime(
    question_obj: Dict[str, Any],
    answer: str,
    attempt_number: int = 1,
    previous_attempt: Optional[Dict[str, Any]] = None,
    context: Optional[Dict[str, Any]] = None,
    api_key: Optional[str] = None,
    provider: str = "gemini"
) -> Dict[str, Any]:
    """
    Evaluates a candidate's answer in real-time to provide immediate, actionable coaching.
    Analyzes technical correctness, relevance, completeness, communication quality,
    STAR structure, missing concepts, and compares attempts on retries.
    """
    q_text = question_obj.get("question", "")
    q_topic = question_obj.get("topic", "General")
    q_type = question_obj.get("type", "Technical / Behavioral")
    q_focus = question_obj.get("focus", "")
    mode = context.get("interview_mode", "Mixed Interview") if context else "Mixed Interview"
    difficulty = question_obj.get("difficulty", "Intermediate")
    role = context.get("target_role", "Software Engineer") if context else "Software Engineer"

    # Handle empty or trivial answer
    if not answer or len(answer.strip()) < 10:
        return {
            "score": 3.0,
            "communication_score": 4.0,
            "what_was_good": ["You made an initial attempt to acknowledge the question."],
            "what_could_be_improved": ["The response was too brief to demonstrate your knowledge or skill."],
            "what_was_missing": ["Specific examples, architectural context, and concrete problem-solving steps."],
            "how_to_structure": "Use 3 parts: 1) Direct answer, 2) Technical explanation or project example, 3) Outcome/result.",
            "star_detected": False,
            "answered_question": False,
            "attempt_comparison": "Try again by expanding your thoughts with a real example or framework concept."
        }

    prev_answer_str = ""
    if attempt_number > 1 and previous_attempt:
        prev_ans = previous_attempt.get("answer", "")
        prev_score = previous_attempt.get("coaching", {}).get("score", 0.0)
        prev_answer_str = f"""
PREVIOUS ATTEMPT (Attempt {attempt_number - 1}, Score {prev_score}/10):
"{prev_ans}"
"""

    system_instruction = (
        "You are an Elite AI Interview Coach and Senior Engineering Lead. "
        "Your mission is to teach, coach, and build confidence in candidates. "
        "Analyze the candidate's answer thoroughly but deliver concise, constructive feedback. "
        "Do NOT overwhelm beginners with huge text. Be practical and encouraging. "
        "Output strict valid JSON only."
    )

    prompt = f"""
EVALUATE THIS CANDIDATE ANSWER IN REAL-TIME:

TARGET ROLE: {role}
INTERVIEW MODE: {mode}
CURRENT DIFFICULTY: {difficulty}
TOPIC: {q_topic} ({q_type})
QUESTION ASKED:
"{q_text}"
FOCUS: {q_focus}

CANDIDATE ANSWER (Attempt {attempt_number}):
"{answer}"
{prev_answer_str}

CRITERIA:
1. Technical correctness & depth
2. Relevance (did they actually answer the question?)
3. Communication clarity & conciseness (no unnecessary filler)
4. Structure (STAR method for behavioral questions, top-down structure for technical)
5. Missing critical concepts or edge cases
6. If Attempt {attempt_number} > 1: explicitly compare with the previous attempt and praise improvement!

RETURN STRICT JSON WITH THIS SCHEMA:
{{
  "score": 7.5,
  "communication_score": 8.0,
  "what_was_good": [
    "1-2 concise bullet points highlighting strengths"
  ],
  "what_could_be_improved": [
    "1-2 concise bullet points highlighting actionable improvements"
  ],
  "what_was_missing": [
    "1-2 specific technical concepts or details omitted"
  ],
  "how_to_structure": "A concise 1-sentence structure formula (e.g. 'State the core technology -> explain trade-off -> cite real project metric.')",
  "star_detected": true/false,
  "answered_question": true/false,
  "attempt_comparison": "Brief comparison of improvement from Attempt 1 to 2, or empty string if attempt 1"
}}
"""

    raw_response = call_llm(
        prompt=prompt,
        system_instruction=system_instruction,
        api_key=api_key,
        provider=provider,
        temperature=0.4
    )

    try:
        cleaned = clean_json_response(raw_response)
        data = json.loads(cleaned)
        if "score" in data and "what_was_good" in data:
            data["score"] = round(float(data["score"]), 1)
            data["communication_score"] = round(float(data.get("communication_score", data["score"])), 1)
            return data
    except Exception as e:
        print(f"[Coaching Warning] Real-time JSON parse error: {e}")

    # Fallback Coaching Simulator
    return simulate_realtime_coaching(q_text, answer, attempt_number, previous_attempt)


def simulate_realtime_coaching(
    question: str,
    answer: str,
    attempt_number: int = 1,
    previous_attempt: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Fallback intelligent coaching simulation when offline."""
    ans_lower = answer.lower()
    word_count = len(answer.split())

    has_tech = any(w in ans_lower for w in ["database", "api", "cache", "server", "architecture", "query", "python", "sql", "git", "test"])
    has_star = any(w in ans_lower for w in ["situation", "task", "action", "result", "when", "challenge", "solved", "outcome", "team"])

    base_score = 7.0
    if word_count > 40:
        base_score += 0.8
    if has_tech:
        base_score += 0.6
    if has_star:
        base_score += 0.4
    if word_count < 20:
        base_score -= 1.5

    base_score = min(9.5, max(4.0, base_score))

    comparison = ""
    if attempt_number > 1 and previous_attempt:
        prev_score = previous_attempt.get("coaching", {}).get("score", 6.5)
        improved_score = min(9.8, max(base_score, prev_score + 1.2))
        base_score = improved_score
        comparison = f"Attempt {attempt_number} is noticeably stronger! You provided more depth and addressed the key concepts with higher clarity."

    return {
        "score": round(base_score, 1),
        "communication_score": round(min(10.0, base_score + 0.3), 1),
        "what_was_good": [
            "Good foundational understanding and direct response to the core topic.",
            "Spoke clearly without overly defensive language."
        ],
        "what_could_be_improved": [
            "Back up claims with a concrete metric or specific project experience.",
            "Keep the response structured using top-down hierarchy (headline first, then details)."
        ],
        "what_was_missing": [
            "Mentioning error handling, scalability constraints, or alternative approaches considered."
        ],
        "how_to_structure": "Start with a direct 1-sentence answer, explain your architectural reasoning, and finish with a measurable outcome.",
        "star_detected": has_star,
        "answered_question": True,
        "attempt_comparison": comparison
    }
