from pathlib import Path
from typing import Optional, Dict, Any
import streamlit.components.v1 as components

comp_dir = Path(__file__).parent / "answer_component"
_answer_box_func = components.declare_component("answer_box", path=str(comp_dir))

def render_answer_box(
    key: str,
    default_text: str = ""
) -> Optional[Dict[str, Any]]:
    """
    Renders an all-in-one, clean, minimal Answer Box:
    1. Single Text Area where the answer appears live as the user speaks.
    2. Below the box: '🎙️ Speak Answer' (toggles to '🛑 Stop Speaking' while active).
    3. '🚀 Submit Answer' button (submits immediately to the AI Coach).
    4. '🔄 New Question' button.
    """
    return _answer_box_func(
        key=key,
        default_text=default_text,
        default=None
    )
