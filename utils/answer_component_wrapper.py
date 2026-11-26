from pathlib import Path
from typing import Optional, Dict, Any
import streamlit.components.v1 as components

comp_dir = Path(__file__).parent / "answer_component"
_answer_box_func = components.declare_component("answer_box", path=str(comp_dir))

def render_answer_box(
    key: str,
    question_text: str = "",
    question_topic: str = "",
    interviewer_persona: str = "Lead AI Technical Interviewer",
    default_text: str = "",
    auto_speak: bool = True
) -> Optional[Dict[str, Any]]:
    """
    Renders the unified AI Walkie-Talkie Console:
    1. AI speaks/dictates the question aloud automatically with Text-to-Speech (TTS).
    2. '🔊 Hear / Repeat Question' button to replay speech anytime.
    3. Waveform visualizer showing audio activity.
    4. Text Area where candidate's spoken speech transcribes live in real-time.
    5. '🎙️ Push to Talk / Speak' (switches to '🛑 Stop Speaking' while recording).
    6. '🚀 Transmit & Submit Answer' button for immediate AI evaluation.
    7. '🔄 New Question' button.
    """
    return _answer_box_func(
        key=key,
        question_text=question_text,
        question_topic=question_topic,
        interviewer_persona=interviewer_persona,
        default_text=default_text,
        auto_speak=auto_speak,
        default=None
    )
