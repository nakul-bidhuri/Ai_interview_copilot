import streamlit.components.v1 as components
import json

def render_walkie_talkie_widget(
    current_question: str,
    candidate_name: str = "Candidate",
    interviewer_persona: str = "Interviewer",
    auto_speak: bool = True
):
    """
    Renders an executive Walkie-Talkie voice console with:
    1. Calm cool-slate theme (no harsh neon).
    2. Polished state indicators (Ready, AI Speaking, Listening, Transcribing).
    3. Waveform visualizer.
    4. Text-to-Speech (TTS) & Speech-to-Text (STT).
    5. Direct clipboard sync for 100% reliable answer submission.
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
          background: rgba(17, 24, 39, 0.95);
          border: 1px solid rgba(255, 255, 255, 0.08);
          border-radius: 12px;
          padding: 16px 20px;
          box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
          box-sizing: border-box;
        }}
        .console-header {{
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 10px;
          border-bottom: 1px solid rgba(255, 255, 255, 0.06);
          padding-bottom: 8px;
        }}
        .channel-info {{
          display: flex;
          align-items: center;
          gap: 8px;
          font-size: 12px;
          font-weight: 600;
          color: #94a3b8;
          text-transform: uppercase;
          letter-spacing: 0.6px;
        }}
        .status-dot {{
          width: 8px;
          height: 8px;
          border-radius: 50%;
          background: #10b981;
          transition: all 0.3s ease;
        }}
        .status-badge {{
          font-size: 11px;
          font-weight: 700;
          padding: 3px 10px;
          border-radius: 6px;
          background: rgba(56, 189, 248, 0.12);
          color: #38bdf8;
          border: 1px solid rgba(56, 189, 248, 0.2);
          letter-spacing: 0.5px;
        }}
        
        /* Waveform Animation */
        .waveform-container {{
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 4px;
          height: 24px;
          margin: 8px 0;
        }}
        .wave-bar {{
          width: 3px;
          height: 5px;
          background: #334155;
          border-radius: 2px;
          transition: height 0.15s ease, background 0.3s ease;
        }}
        .waveform-container.active .wave-bar {{
          background: #38bdf8;
          animation: wavePulse 0.9s ease-in-out infinite alternate;
        }}
        .waveform-container.recording .wave-bar {{
          background: #10b981;
          animation: wavePulse 0.6s ease-in-out infinite alternate;
        }}
        .wave-bar:nth-child(1) {{ animation-delay: 0.0s; }}
        .wave-bar:nth-child(2) {{ animation-delay: 0.12s; }}
        .wave-bar:nth-child(3) {{ animation-delay: 0.24s; }}
        .wave-bar:nth-child(4) {{ animation-delay: 0.36s; }}
        .wave-bar:nth-child(5) {{ animation-delay: 0.48s; }}
        .wave-bar:nth-child(6) {{ animation-delay: 0.36s; }}
        .wave-bar:nth-child(7) {{ animation-delay: 0.24s; }}
        .wave-bar:nth-child(8) {{ animation-delay: 0.12s; }}
        .wave-bar:nth-child(9) {{ animation-delay: 0.0s; }}
        
        @keyframes wavePulse {{
          0% {{ height: 4px; }}
          100% {{ height: 22px; }}
        }}

        .transcript-screen {{
          background: #090d16;
          border: 1px solid rgba(255, 255, 255, 0.06);
          border-radius: 8px;
          padding: 10px 14px;
          min-height: 44px;
          max-height: 65px;
          overflow-y: auto;
          font-size: 13px;
          line-height: 1.4;
          color: #cbd5e1;
          margin-bottom: 12px;
        }}
        .live-preview {{
          color: #38bdf8;
          font-style: italic;
        }}

        .controls-row {{
          display: flex;
          align-items: center;
          gap: 10px;
          flex-wrap: wrap;
        }}
        .btn {{
          display: inline-flex;
          align-items: center;
          justify-content: center;
          gap: 6px;
          font-size: 13px;
          font-weight: 600;
          padding: 8px 16px;
          border-radius: 8px;
          border: none;
          cursor: pointer;
          transition: all 0.15s ease;
        }}
        .btn-listen {{
          background: rgba(56, 189, 248, 0.15);
          color: #38bdf8;
          border: 1px solid rgba(56, 189, 248, 0.3);
        }}
        .btn-listen:hover {{
          background: rgba(56, 189, 248, 0.25);
        }}
        .btn-mic {{
          background: #0284c7;
          color: #ffffff;
        }}
        .btn-mic:hover {{
          background: #0369a1;
        }}
        .btn-mic.recording {{
          background: #059669;
          animation: pulseMic 1.2s infinite;
        }}
        @keyframes pulseMic {{
          0% {{ opacity: 0.9; }}
          50% {{ opacity: 1; }}
          100% {{ opacity: 0.9; }}
        }}
        .btn-copy {{
          background: rgba(51, 65, 85, 0.5);
          color: #cbd5e1;
          font-size: 12px;
          padding: 7px 12px;
        }}
        .btn-copy:hover {{
          background: rgba(51, 65, 85, 0.8);
        }}
        .hint-bar {{
          font-size: 11.5px;
          color: #64748b;
          margin-top: 8px;
        }}
      </style>
    </head>
    <body>
      <div class="console-card">
        <div class="console-header">
          <div class="channel-info">
            <div class="status-dot" id="statusDot"></div>
            <span>Audio Channel • Active</span>
          </div>
          <div class="status-badge" id="statusBadge">Ready</div>
        </div>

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
          <span id="screenPrompt" style="color: #64748b;">Click "🔊 Hear Question" or press "🎙️ Push to Talk" to answer...</span>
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
            📋 Copy Spoken Words
          </button>
        </div>

        <div class="hint-bar">
          💡 <b>Tip:</b> Listen to the question with "Hear Question". Use "Push to Talk" or click the microphone recorder below to speak and auto-transcribe your answer.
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

        // Web Audio Chirp
        function playChirp(f1, f2) {{
          try {{
            const ctx = new (window.AudioContext || window.webkitAudioContext)();
            const osc = ctx.createOscillator();
            const g = ctx.createGain();
            osc.connect(g);
            g.connect(ctx.destination);
            osc.frequency.setValueAtTime(f1, ctx.currentTime);
            osc.frequency.exponentialRampToValueAtTime(f2, ctx.currentTime + 0.07);
            g.gain.setValueAtTime(0.1, ctx.currentTime);
            g.gain.linearRampToValueAtTime(0.01, ctx.currentTime + 0.08);
            osc.start(ctx.currentTime);
            osc.stop(ctx.currentTime + 0.08);
          }} catch(e) {{}}
        }}

        // Text-to-Speech
        function speakQuestion() {{
          if (!('speechSynthesis' in window)) return;
          window.speechSynthesis.cancel();
          playChirp(700, 1000);

          const utt = new SpeechSynthesisUtterance(questionText);
          utt.rate = 1.0;
          utt.pitch = 1.0;

          const voices = window.speechSynthesis.getVoices();
          const enVoice = voices.find(v => v.lang.startsWith('en')) || voices[0];
          if (enVoice) utt.voice = enVoice;

          statusBadge.innerText = "AI Speaking...";
          statusBadge.style.color = "#38bdf8";
          statusDot.style.background = "#38bdf8";
          waveContainer.className = "waveform-container active";

          utt.onend = () => {{
            playChirp(1000, 700);
            statusBadge.innerText = "Ready • Your Turn";
            statusBadge.style.color = "#34d399";
            statusDot.style.background = "#10b981";
            waveContainer.className = "waveform-container";
          }};

          window.speechSynthesis.speak(utt);
        }}

        // Speech Recognition
        const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (SpeechRec) {{
          recognition = new SpeechRec();
          recognition.continuous = true;
          recognition.interimResults = true;
          recognition.lang = 'en-US';

          recognition.onstart = () => {{
            isRecording = true;
            btnMic.classList.add('recording');
            btnMic.innerText = "🛑 Stop Speaking";
            statusBadge.innerText = "Listening...";
            statusBadge.style.color = "#34d399";
            statusDot.style.background = "#10b981";
            waveContainer.className = "waveform-container recording";
            screenPrompt.innerText = "";
            playChirp(550, 1100);
          }};

          recognition.onresult = (ev) => {{
            statusBadge.innerText = "Transcribing...";
            let interim = "";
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
            isRecording = false;
            btnMic.classList.remove('recording');
            btnMic.innerText = "🎙️ Push to Talk / Speak";
            statusBadge.innerText = "Mic Ready";
            waveContainer.className = "waveform-container";
          }};

          recognition.onend = () => {{
            isRecording = false;
            btnMic.classList.remove('recording');
            btnMic.innerText = "🎙️ Push to Talk / Speak";
            statusBadge.innerText = "Captured • Ready";
            waveContainer.className = "waveform-container";
            playChirp(1100, 550);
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
            btnCopy.innerText = "✅ Copied!";
            setTimeout(() => {{ btnCopy.innerText = "📋 Copy Spoken Words"; }}, 2000);
          }}
        }});

        if (autoPlay) {{
          setTimeout(speakQuestion, 400);
        }}
      </script>
    </body>
    </html>
    """
    components.html(html_code, height=210, scrolling=False)
