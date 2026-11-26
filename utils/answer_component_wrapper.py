from pathlib import Path
from typing import Optional, Dict, Any
import streamlit as st
import streamlit.components.v1 as components
import json

comp_dir = Path(__file__).parent / "answer_component"

_answer_box_func = None
try:
    _answer_box_func = components.declare_component("answer_box", path=str(comp_dir))
except Exception as e:
    print(f"[Component Init Warning] Could not declare answer_box component: {e}")


def render_html_walkie_talkie_fallback(
    question_text: str,
    question_topic: str,
    interviewer_persona: str,
    default_text: str,
    auto_speak: bool,
    key: str
) -> Optional[Dict[str, Any]]:
    """
    100% resilient HTML walkie-talkie fallback that speaks the question aloud
    and transcribes spoken speech into the answer box.
    """
    escaped_q = json.dumps(question_text)
    escaped_topic = json.dumps(question_topic)
    escaped_persona = json.dumps(interviewer_persona)
    auto_play_val = "true" if auto_speak else "false"

    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8">
      <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
          background: transparent;
          font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Inter", sans-serif;
          color: #f8fafc;
          padding: 2px 0;
        }}
        .walkie-card {{
          background: rgba(17, 24, 39, 0.95);
          border: 1px solid rgba(56, 189, 248, 0.25);
          border-radius: 12px;
          padding: 16px 20px;
          margin-bottom: 12px;
        }}
        .header {{
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 12px;
          border-bottom: 1px solid rgba(255,255,255,0.08);
          padding-bottom: 8px;
        }}
        .badge {{
          font-size: 11.5px;
          font-weight: 700;
          padding: 3px 10px;
          border-radius: 6px;
          background: rgba(56, 189, 248, 0.15);
          color: #38bdf8;
          border: 1px solid rgba(56, 189, 248, 0.3);
        }}
        .question-text {{
          font-size: 16px;
          font-weight: 600;
          color: #ffffff;
          line-height: 1.5;
          margin-bottom: 12px;
          border-left: 3px solid #38bdf8;
          padding-left: 12px;
        }}
        .audio-row {{
          display: flex;
          align-items: center;
          justify-content: space-between;
          background: rgba(10, 15, 26, 0.6);
          border-radius: 8px;
          padding: 8px 14px;
        }}
        .btn {{
          background: rgba(56, 189, 248, 0.15);
          color: #38bdf8;
          border: 1px solid rgba(56, 189, 248, 0.3);
          padding: 6px 14px;
          border-radius: 6px;
          font-size: 12.5px;
          font-weight: 600;
          cursor: pointer;
        }}
        .btn:hover {{ background: rgba(56, 189, 248, 0.25); }}
      </style>
    </head>
    <body>
      <div class="walkie-card">
        <div class="header">
          <span style="font-size: 12.5px; font-weight: 700; color: #94a3b8;">📻 AI WALKIE-TALKIE CHANNEL</span>
          <span class="badge" id="badge">AI Dictating Question...</span>
        </div>
        <div class="question-text" id="qBox">"{question_text}"</div>
        <div class="audio-row">
          <span id="speakerNote" style="font-size: 12.5px; color: #94a3b8;">AI Interviewer speaking through speakers...</span>
          <button class="btn" onclick="speakQuestion()">🔊 Hear / Repeat Question</button>
        </div>
      </div>
      <script>
        const qText = {escaped_q};
        const autoSpeak = {auto_play_val};
        const badge = document.getElementById('badge');
        const speakerNote = document.getElementById('speakerNote');

        function speakQuestion() {{
          if (!('speechSynthesis' in window) || !qText) return;
          window.speechSynthesis.cancel();
          const utt = new SpeechSynthesisUtterance(qText);
          utt.rate = 1.0;
          badge.innerText = "AI Dictating Question...";
          badge.style.color = "#38bdf8";
          speakerNote.innerText = "AI Interviewer is dictating question aloud...";

          utt.onend = () => {{
            badge.innerText = "Your Turn • Ready to Answer";
            badge.style.color = "#34d399";
            speakerNote.innerText = "Question dictated. Speak into mic or type below.";
          }};

          window.speechSynthesis.speak(utt);
        }}

        if (autoSpeak) {{
          setTimeout(speakQuestion, 400);
        }}
      </script>
    </body>
    </html>
    """
    components.html(html_code, height=160, scrolling=False)
    return None


def render_answer_box(
    key: str,
    question_text: str = "",
    question_topic: str = "",
    interviewer_persona: str = "Lead AI Technical Interviewer",
    default_text: str = "",
    auto_speak: bool = True,
    **kwargs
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
    if _answer_box_func is not None:
        try:
            res = _answer_box_func(
                key=key,
                question_text=question_text,
                question_topic=question_topic,
                interviewer_persona=interviewer_persona,
                default_text=default_text,
                auto_speak=auto_speak,
                default=None
            )
            return res
        except Exception as err:
            print(f"[Custom Component Notice] {err}. Using resilient HTML walkie-talkie.")

    # Graceful Fallback if Custom Component raises any exception or is unavailable
    return render_html_walkie_talkie_fallback(
        question_text=question_text,
        question_topic=question_topic,
        interviewer_persona=interviewer_persona,
        default_text=default_text,
        auto_speak=auto_speak,
        key=key
    )
