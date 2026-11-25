import os
import json
import re
from typing import Optional, Dict, Any, List
from pathlib import Path
from dotenv import load_dotenv

# Automatically load .env if present
env_path = Path(__file__).resolve().parent.parent / ".env"
if env_path.exists():
    load_dotenv(dotenv_path=env_path)


def clean_json_response(raw_text: str) -> str:
    """Extracts JSON substring from markdown code blocks or raw text."""
    match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", raw_text)
    if match:
        return match.group(1).strip()
    match_braces = re.search(r"(\{[\s\S]*\})", raw_text)
    if match_braces:
        return match_braces.group(1).strip()
    return raw_text.strip()


def get_configured_api_key(provider: str = "gemini") -> Optional[str]:
    """Retrieves API key for the requested provider from environment or .env."""
    if provider.lower() == "gemini":
        return os.getenv("GEMINI_API_KEY")
    elif provider.lower() in ("openai", "groq"):
        return os.getenv("OPENAI_API_KEY") or os.getenv("GROQ_API_KEY")
    return None


def call_llm(
    prompt: str,
    system_instruction: str = "You are an expert AI Technical and HR Interviewer.",
    api_key: Optional[str] = None,
    provider: str = "gemini",
    model_name: Optional[str] = None,
    temperature: float = 0.7
) -> str:
    """
    Unified LLM call supporting Google Gemini and OpenAI-compatible endpoints,
    with an intelligent fallback simulator when no API key is provided or models are busy.
    """
    active_key = api_key or get_configured_api_key(provider)

    # 1. Google Gemini Provider
    if provider.lower() == "gemini" and active_key:
        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=active_key)
            
            # List of models to try in order of availability and speed
            candidate_models = [model_name] if model_name else [
                "gemini-3.5-flash-lite",
                "gemini-3.8-flash",
                "gemini-3.1-flash-lite",
                "gemini-flash-latest"
            ]

            config = types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=temperature,
            )

            last_error = None
            for model in candidate_models:
                if not model:
                    continue
                try:
                    response = client.models.generate_content(
                        model=model,
                        contents=prompt,
                        config=config
                    )
                    if response and response.text:
                        return response.text.strip()
                except Exception as model_err:
                    last_error = model_err
                    continue

            if last_error:
                print(f"[LLM Warning] Gemini models failed: {last_error}. Falling back to simulation.")
        except Exception as e:
            print(f"[LLM Warning] Gemini initialization failed: {e}. Falling back to simulation.")

    # 2. OpenAI / Groq Provider
    elif provider.lower() in ("openai", "groq") and active_key:
        try:
            from openai import OpenAI
            base_url = "https://api.groq.com/openai/v1" if provider.lower() == "groq" else None
            client = OpenAI(api_key=active_key, base_url=base_url)
            model = model_name or ("llama-3.3-70b-versatile" if provider.lower() == "groq" else "gpt-4o-mini")
            
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_instruction},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"[LLM Warning] OpenAI/Groq call failed: {e}. Falling back to simulation.")

    # 3. Intelligent Simulation Fallback (Offline / Free Mode)
    return simulate_response(prompt, system_instruction)


def transcribe_audio_bytes(
    audio_bytes: bytes,
    mime_type: str = "audio/wav",
    api_key: Optional[str] = None
) -> str:
    """
    Transcribes audio bytes into text using Google Gemini multimodal speech processing.
    """
    if not audio_bytes or len(audio_bytes) < 100:
        return ""

    active_key = api_key or get_configured_api_key("gemini")
    if not active_key:
        return ""

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=active_key)
        candidate_models = [
            "gemini-3.5-flash-lite",
            "gemini-3.8-flash",
            "gemini-3.1-flash-lite",
            "gemini-flash-latest"
        ]

        clean_mime = mime_type.split(";")[0].strip() if mime_type else "audio/wav"
        if not clean_mime.startswith("audio/"):
            clean_mime = "audio/wav"

        for model in candidate_models:
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=[
                        types.Part.from_bytes(data=audio_bytes, mime_type=clean_mime),
                        "Transcribe the spoken speech in this audio exactly. Return only the spoken words, nothing else. If there is no speech or it is completely silent, reply with SILENT."
                    ]
                )
                if response and response.text:
                    res = response.text.strip()
                    if res.upper() == "SILENT":
                        return ""
                    return res
            except Exception as e:
                continue
    except Exception as e:
        print(f"[Transcription Error] {e}")

    return ""


def simulate_response(prompt: str, system_instruction: str) -> str:
    """
    Realistic simulation engine when no API key is configured or services are offline.
    Generates structured, dynamic interview plans and detailed feedback.
    """
    prompt_lower = prompt.lower()

    if "generate" in prompt_lower and "questions" in prompt_lower:
        return json.dumps({
            "candidate_profile_summary": "Software engineering candidate with foundational skills in programming and application building.",
            "detected_grace_years_analysis": "The candidate has a potential career transition / grace gap period. This will be explored constructively.",
            "questions": [
                {
                    "id": 1,
                    "topic": "Introduction & Background",
                    "type": "Introduction",
                    "question": "Welcome! To start off, walk me through your technical background, your key projects, and what motivated you to pursue this role.",
                    "focus": "Communication, clarity, professional self-introduction, and narrative.",
                    "hint_for_candidate": "Keep it under 90 seconds. Cover education, top 1-2 skills, and role passion."
                }
            ]
        })

    return json.dumps({
        "greeting_reaction": "Thank you for that thoughtful answer! I like how you explained your thought process.",
        "follow_up_note": "You demonstrated clear awareness of the core concepts.",
        "transition": "Let's move directly to our next question."
    })
