import streamlit.components.v1 as components
import json

def render_walkie_talkie_widget(
    current_question: str,
    candidate_name: str = "Candidate",
    interviewer_persona: str = "Interviewer",
    auto_speak: bool = True,
    current_state: str = "ready"
):
    """
    Renders an enhanced, professional Walkie-Talkie voice console with:
    1. Polished state indicators (AI Speaking, Listening, Transcribing, Ready).
    2. Animated audio waveform visualizer.
    3. Browser-native Text-to-Speech (TTS) and Speech-to-Text (STT).
    4. Two-way walkie-talkie radio chirp sound effects.
    5. Automatic sync to the fallback transcript input.
    """
    escaped_question = json.dumps(current_question)
    escaped_name = json.dumps(candidate_name)

    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8">
      <style>
        body {{
          margin: 0;
          font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Inter", sans-serif;
          background: transparent;
          color: #f8fafc;
        }}
        .console-card {{
          background: linear-gradient(135deg, rgba(20, 27, 45, 0.95) 0%, rgba(11, 15, 25, 0.98) 100%);
          border: 1px solid rgba(255, 255, 255, 0.1);
          border-radius: 14px;
          padding: 18px 22px;
          box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35);
          box-sizing: border-box;
          backdrop-filter: blur(10px);
        }}
        .console-header {{
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 12px;
          border-bottom: 1px solid rgba(255, 255, 255, 0.08);
          padding-bottom: 10px;
        }}
        .channel-info {{
          display: flex;
          align-items: center;
          gap: 10px;
          font-size: 12px;
          font-weight: 600;
          letter-spacing: 0.8px;
          text-transform: uppercase;
          color: #94a3b8;
        }}
        .status-dot {{
          width: 8px;
          height: 8px;
          border-radius: 50%;
          background: #10b981;
          box-shadow: 0 0 8px #10b981;
          transition: all 0.3s ease;
        }}
        .status-badge {{
          font-size: 11px;
          font-weight: 700;
          padding: 3px 10px;
          border-radius: 20px;
          background: rgba(56, 189, 248, 0.15);
          color: #38bdf8;
          border: 1px solid rgba(56, 189, 248, 0.3);
          letter-spacing: 0.5px;
          transition: all 0.25s ease;
        }}
        
        /* Waveform Animation */
        .waveform-container {{
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 4px;
          height: 28px;
          margin: 10px 0;
        }}
        .wave-bar {{
          width: 3px;
          height: 6px;
          background: #475569;
          border-radius: 3px;
          transition: height 0.15s ease, background 0.3s ease;
        }}
        .waveform-container.active .wave-bar {{
          background: #38bdf8;
          animation: wavePulse 1s ease-in-out infinite alternate;
        }}
        .waveform-container.recording .wave-bar {{
          background: #ef4444;
          animation: wavePulse 0.7s ease-in-out infinite alternate;
        }}
        .wave-bar:nth-child(1) {{ animation-delay: 0.0s; }}
        .wave-bar:nth-child(2) {{ animation-delay: 0.15s; }}
        .wave-bar:nth-child(3) {{ animation-delay: 0.3s; }}
        .wave-bar:nth-child(4) {{ animation-delay: 0.45s; }}
        .wave-bar:nth-child(5) {{ animation-delay: 0.6s; }}
        .wave-bar:nth-child(6) {{ animation-delay: 0.45s; }}
        .wave-bar:nth-child(7) {{ animation-delay: 0.3s; }}
        .wave-bar:nth-child(8) {{ animation-delay: 0.15s; }}
        .wave-bar:nth-child(9) {{ animation-delay: 0.0s; }}
        
        @keyframes wavePulse {{
          0% {{ height: 5px; }}
          100% {{ height: 26px; }}
        }}

        .transcript-screen {{
          background: rgba(10, 14, 23, 0.85);
          border: 1px solid rgba(255, 255, 255, 0.06);
          border-radius: 10px;
          padding: 12px 14px;
          min-height: 52px;
          max-height: 75px;
          overflow-y: auto;
          font-size: 13px;
          line-height: 1.45;
          color: #cbd5e1;
          margin-bottom: 14px;
        }}
        .live-preview {{
          color: #38bdf8;
          font-style: italic;
        }}

        .controls-row {{
          display: flex;
          align-items: center;
          gap: 12px;
          flex-wrap: wrap;
        }}
        .btn {{
          display: inline-flex;
          align-items: center;
          justify-content: center;
          gap: 6px;
          font-size: 13px;
          font-weight: 600;
          padding: 9px 18px;
          border-radius: 10px;
          border: none;
          cursor: pointer;
          transition: all 0.2s ease;
        }}
        .btn-listen {{
          background: rgba(37, 99, 235, 0.2);
          color: #60a5fa;
          border: 1px solid rgba(59, 130, 246, 0.4);
        }}
        .btn-listen:hover {{
          background: rgba(37, 99, 235, 0.35);
          color: #ffffff;
        }}
        .btn-mic {{
          background: linear-gradient(135deg, #0284c7, #0369a1);
          color: #ffffff;
          box-shadow: 0 2px 10px rgba(2, 132, 199, 0.3);
        }}
        .btn-mic:hover {{
          background: linear-gradient(135deg, #0ea5e9, #0284c7);
          transform: translateY(-1px);
        }}
        .btn-mic.recording {{
          background: linear-gradient(135deg, #dc2626, #b91c1c);
          box-shadow: 0 0 14px rgba(239, 68, 68, 0.5);
          animation: pulseMic 1.2s infinite;
        }}
        @keyframes pulseMic {{
          0% {{ transform: scale(1); }}
          50% {{ transform: scale(1.02); }}
          100% {{ transform: scale(1); }}
        }}
        .btn-copy {{
          background: rgba(51, 65, 85, 0.5);
          color: #94a3b8;
          border: 1px solid rgba(255, 255, 255, 0.05);
          font-size: 12px;
          padding: 8px 14px;
        }}
        .btn-copy:hover {{
          background: rgba(51, 65, 85, 0.8);
          color: #f1f5f9;
        }}
        .hint-bar {{
          font-size: 11px;
          color: #64748b;
          margin-top: 10px;
          display: flex;
          align-items: center;
          gap: 6px;
        }}
      </style>
    </head>
    <body>
      <div class="console-card">
        <div class="console-header">
          <div class="channel-info">
            <div class="status-dot" id="statusDot"></div>
            <span>Adaptive Audio Link • Ch-1</span>
          </div>
          <div class="status-badge" id="statusBadge">Ready</div>
        </div>

        <!-- Animated Waveform -->
        <div class="waveform-container" id="waveContainer">
          <div class="wave-bar"></div>
          <div class="wave-bar"></div>
          <div class="wave-bar"></div>
          <div class="wave-bar"></div>
          <div class="wave-bar"></div>
          <div class="wave-bar"></div>
          <div class="wave-bar"></div>
          <div class="wave-bar"></div>
          <div class="wave-bar"></div>
        </div>

        <div class="transcript-screen" id="transcriptScreen">
          <span id="screenPrompt" style="color: #64748b;">Click "🔊 Hear Question" or tap "🎙️ Speak Answer" to talk...</span>
          <span class="live-preview" id="liveText"></span>
        </div>

        <div class="controls-row">
          <button class="btn btn-listen" id="btnListen">
            🔊 Hear Question
          </button>

          <button class="btn btn-mic" id="btnMic">
            🎙️ Push to Talk / Speak
          </button>

          <button class="btn btn-copy" id="btnCopy" style="display: none;">
            📋 Copy to Input
          </button>
        </div>

        <div class="hint-bar">
          <span>💡 <b>Voice Tip:</b> Spoken words appear in real-time and auto-sync into your answer box below for review.</span>
        </div>
      </div>

      <script>
        const questionText = {escaped_question};
        const candidateName = {escaped_name};
        const autoPlay = {"true" if auto_speak else "false"};

        const btnListen = document.getElementById('btnListen');
        const btnMic = document.getElementById('btnMic');
        const btnCopy = document.getElementById('btnCopy');
        const screenPrompt = document.getElementById('screenPrompt');
        const liveText = document.getElementById('liveText');
        const statusBadge = document.getElementById('statusBadge');
        const statusDot = document.getElementById('statusDot');
        const waveContainer = document.getElementById('waveContainer');

        let isRecording = false;
        let recognition = null;
        let accumulated = "";

        // Web Audio Radio Beep
        function playChirp(f1, f2) {{
          try {{
            const ctx = new (window.AudioContext || window.webkitAudioContext)();
            const osc = ctx.createOscillator();
            const g = ctx.createGain();
            osc.connect(g);
            g.connect(ctx.destination);
            osc.frequency.setValueAtTime(f1, ctx.currentTime);
            osc.frequency.exponentialRampToValueAtTime(f2, ctx.currentTime + 0.07);
            g.gain.setValueAtTime(0.12, ctx.currentTime);
            g.gain.linearRampToValueAtTime(0.01, ctx.currentTime + 0.09);
            osc.start(ctx.currentTime);
            osc.stop(ctx.currentTime + 0.09);
          }} catch(e) {{}}
        }}

        // Text-to-Speech
        function speakQuestion() {{
          if (!('speechSynthesis' in window)) return;
          window.speechSynthesis.cancel();
          playChirp(750, 1100);

          const utt = new SpeechSynthesisUtterance(questionText);
          utt.rate = 1.0;
          utt.pitch = 1.0;

          const voices = window.speechSynthesis.getVoices();
          const enVoice = voices.find(v => v.lang.startsWith('en')) || voices[0];
          if (enVoice) utt.voice = enVoice;

          statusBadge.innerText = "AI Speaking...";
          statusBadge.style.background = "rgba(59, 130, 246, 0.2)";
          statusBadge.style.color = "#60a5fa";
          statusDot.style.background = "#3b82f6";
          statusDot.style.boxShadow = "0 0 10px #3b82f6";
          waveContainer.className = "waveform-container active";

          utt.onend = () => {{
            playChirp(1100, 750);
            statusBadge.innerText = "Ready • Your Turn";
            statusBadge.style.background = "rgba(16, 185, 129, 0.2)";
            statusBadge.style.color = "#34d399";
            statusDot.style.background = "#10b981";
            statusDot.style.boxShadow = "0 0 8px #10b981";
            waveContainer.className = "waveform-container";
          }};

          window.speechSynthesis.speak(utt);
        }}

        // Speech Recognition Setup
        const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (SpeechRec) {{
          recognition = new SpeechRec();
          recognition.continuous = true;
          recognition.interimResults = true;
          recognition.lang = 'en-US';

          recognition.onstart = () => {{
            isRecording = true;
            btnMic.classList.add('recording');
            btnMic.innerText = "🛑 Stop & Finish";
            statusBadge.innerText = "Listening...";
            statusBadge.style.background = "rgba(239, 68, 68, 0.2)";
            statusBadge.style.color = "#f87171";
            statusDot.style.background = "#ef4444";
            statusDot.style.boxShadow = "0 0 10px #ef4444";
            waveContainer.className = "waveform-container recording";
            screenPrompt.innerText = "";
            playChirp(600, 1300);
          }};

          recognition.onresult = (ev) => {{
            statusBadge.innerText = "Transcribing...";
            let interim = "";
            let finalT = "";
            for (let i = ev.resultIndex; i < ev.results.length; ++i) {{
              if (ev.results[i].isFinal) {{
                accumulated += " " + ev.results[i][0].transcript;
              }} else {{
                interim += ev.results[i][0].transcript;
              }}
            }}
            const fullText = (accumulated + " " + interim).trim();
            liveText.innerText = fullText;
            btnCopy.style.display = "inline-flex";

            // Sync to parent document text area
            try {{
              const pDoc = window.parent.document;
              const textareas = pDoc.querySelectorAll('textarea');
              if (textareas.length > 0) {{
                const ta = textareas[textareas.length - 1];
                ta.value = fullText;
                ta.dispatchEvent(new Event('input', {{ bubbles: true }}));
              }}
            }} catch(err) {{}}
          }};

          recognition.onerror = (e) => {{
            console.warn("Speech error:", e.error);
            isRecording = false;
            btnMic.classList.remove('recording');
            btnMic.innerText = "🎙️ Push to Talk / Speak";
            statusBadge.innerText = "Microphone Error";
            waveContainer.className = "waveform-container";
          }};

          recognition.onend = () => {{
            isRecording = false;
            btnMic.classList.remove('recording');
            btnMic.innerText = "🎙️ Push to Talk / Speak";
            statusBadge.innerText = "Answer Captured";
            statusBadge.style.background = "rgba(16, 185, 129, 0.2)";
            statusBadge.style.color = "#34d399";
            statusDot.style.background = "#10b981";
            waveContainer.className = "waveform-container";
            playChirp(1300, 600);
          }};
        }} else {{
          btnMic.innerText = "⚠️ Voice Not Supported";
          btnMic.disabled = true;
        }}

        btnListen.addEventListener('click', speakQuestion);

        btnMic.addEventListener('click', () => {{
          if (!recognition) return;
          if (!isRecording) {{
            accumulated = "";
            liveText.innerText = "";
            try {{ recognition.start(); }} catch(e) {{}}
          }} else {{
            recognition.stop();
          }}
        }});

        btnCopy.addEventListener('click', () => {{
          if (liveText.innerText) {{
            navigator.clipboard.writeText(liveText.innerText);
            btnCopy.innerText = "✅ Synced!";
            setTimeout(() => {{ btnCopy.innerText = "📋 Copy to Input"; }}, 2000);
          }}
        }});

        if (autoPlay) {{
          setTimeout(speakQuestion, 500);
        }}
      </script>
    </body>
    </html>
    """
    components.html(html_code, height=230, scrolling=False)
