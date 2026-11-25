import json
import re
from typing import Dict, Any, List, Optional
from ai.llm import call_llm, clean_json_response
from ai.question_generator import generate_adaptive_question
from ai.coaching import evaluate_answer_realtime


def clean_json_response(raw_text: str) -> str:
    """Extracts JSON substring from markdown code blocks or raw text."""
    match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", raw_text)
    if match:
        return match.group(1).strip()
    match_braces = re.search(r"(\{[\s\S]*\})", raw_text)
    if match_braces:
        return match_braces.group(1).strip()
    return raw_text.strip()


def generate_interview_plan(
    resume_data: Dict[str, Any],
    target_role: str,
    target_company: str = "",
    experience_level: str = "Fresher / College Student",
    grace_years: int = 0,
    persona: str = "Professional & Encouraging Tech Lead",
    num_questions: int = 5,
    api_key: Optional[str] = None,
    provider: str = "gemini"
) -> Dict[str, Any]:
    """
    Backwards-compatible helper that generates an initial set of questions.
    In the new Adaptive architecture, questions are generated turn-by-turn.
    """
    candidate_name = resume_data.get("candidate_name", "Candidate")
    skills = ", ".join(resume_data.get("skills", [])) or "General Software Development"
    projects = resume_data.get("projects_summary", "Projects detailed in resume")
    education = resume_data.get("education_summary", "Undergraduate Degree")
    detected_grace = grace_years or resume_data.get("detected_grace_years", 0)

    system_instruction = (
        f"You are {persona}, conducting an adaptive mock interview for a student "
        f"applying for '{target_role}' at '{target_company or 'a top tech company'}'. "
        "Always respond in valid parseable JSON only."
    )

    prompt = f"""
Create an initial interview roadmap of {num_questions} questions for {candidate_name}:
Target Role: {target_role} | Company: {target_company} | Experience: {experience_level} | Grace Years: {detected_grace}
Skills: {skills}
Projects:
{projects}

Return JSON with "candidate_profile_summary", "detected_grace_years_analysis", and "questions" (id, topic, type, question, focus, hint_for_candidate).
"""
    raw_response = call_llm(prompt=prompt, system_instruction=system_instruction, api_key=api_key, provider=provider)
    try:
        cleaned = clean_json_response(raw_response)
        data = json.loads(cleaned)
        if "questions" in data and isinstance(data["questions"], list):
            return data
    except Exception:
        pass

    from ai.llm import simulate_response
    fallback_sim = simulate_response("generate interview questions", system_instruction)
    return json.loads(clean_json_response(fallback_sim))


def generate_walkie_reaction(
    candidate_name: str,
    question: str,
    candidate_answer: str,
    persona: str = "Professional & Encouraging Tech Lead",
    question_idx: int = 1,
    total_questions: int = 5,
    api_key: Optional[str] = None,
    provider: str = "gemini"
) -> Dict[str, str]:
    """
    Generates a concise audio greeting/acknowledgment for walkie-talkie mode.
    """
    if not candidate_answer or len(candidate_answer.strip()) < 10:
        return {
            "greeting_reaction": "I noticed that was quite brief. In a real interview, feel free to elaborate with specific examples.",
            "follow_up_note": "Don't hesitate to share more context about your projects and decisions.",
            "transition": "Let's proceed so you can practice expanding your answers."
        }

    system_instruction = (
        f"You are {persona} conducting a voice walkie-talkie interview. "
        "Provide a concise, encouraging, professional audio reaction (2 sentences) to the student's answer. Output strict JSON."
    )
    prompt = f"Candidate {candidate_name} answered: '{candidate_answer}' to question: '{question}'. Generate 'greeting_reaction', 'follow_up_note', 'transition'."

    raw = call_llm(prompt=prompt, system_instruction=system_instruction, api_key=api_key, provider=provider)
    try:
        data = json.loads(clean_json_response(raw))
        if "greeting_reaction" in data:
            return data
    except Exception:
        pass

    return {
        "greeting_reaction": f"Thank you, {candidate_name}. You addressed the core principles well.",
        "follow_up_note": "Clear articulation and structure leave a great impression on hiring teams.",
        "transition": "Let's move ahead to explore our next topic."
    }
