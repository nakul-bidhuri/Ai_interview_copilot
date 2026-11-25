import streamlit as st
import time
import uuid
from pathlib import Path
from datetime import datetime

from utils.resume_parser import extract_text_from_pdf, parse_resume
from ai.adaptive_engine import SessionContext
from ai.question_generator import generate_adaptive_question
from ai.coaching import evaluate_answer_realtime
from ai.evaluator import evaluate_interview
from database.database import save_interview
from utils.pdf_generator import generate_interview_pdf, get_pdf_bytes
from utils.audio_walkie_talkie import render_walkie_talkie_widget

st.set_page_config(
    page_title="Adaptive AI Interview Studio | AI Interview Copilot Pro",
    page_icon="🎙️",
    layout="wide"
)

# Load CSS
css_file = Path("assets/style.css")
if css_file.exists():
    with open(css_file) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Initialize Session State
if "interview_stage" not in st.session_state:
    st.session_state.interview_stage = "SETUP"  # SETUP, LIVE, EVALUATION
if "session_context" not in st.session_state:
    st.session_state.session_context = None
if "eval_result" not in st.session_state:
    st.session_state.eval_result = {}
if "pdf_path" not in st.session_state:
    st.session_state.pdf_path = None
if "current_question_state" not in st.session_state:
    st.session_state.current_question_state = "answering"  # answering, reviewed, retrying
if "active_answer_buffer" not in st.session_state:
    st.session_state.active_answer_buffer = ""
if "new_q_warning" not in st.session_state:
    st.session_state.new_q_warning = None


def reset_interview():
    st.session_state.interview_stage = "SETUP"
    st.session_state.session_context = None
    st.session_state.eval_result = {}
    st.session_state.pdf_path = None
    st.session_state.current_question_state = "answering"
    st.session_state.active_answer_buffer = ""
    st.session_state.new_q_warning = None
    st.rerun()


# ==========================================
# STAGE 1: ADAPTIVE SETUP & CONFIGURATION
# ==========================================
if st.session_state.interview_stage == "SETUP":
    st.markdown("<div class='main-title'>🎙️ Professional Adaptive AI Interview Coach</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Tailored to your resume • Real-time coaching • Adaptive difficulty • Unlimited practice</div>", unsafe_allow_html=True)

    col_setup, col_info = st.columns([1.6, 1], gap="large")

    with col_setup:
        st.markdown("### 📄 1. Candidate Resume")
        uploaded_file = st.file_uploader(
            "Upload Resume (PDF or TXT format)",
            type=["pdf", "txt"],
            help="AI will parse your projects, skills, and experience to generate personalized questions."
        )

        sample_resume_btn = st.checkbox("Or use sample software engineering student resume for quick practice", value=False)

        st.markdown("### 🎯 2. Interview Track & Mode")
        c1, c2 = st.columns(2)
        with c1:
            target_role = st.selectbox(
                "Target Job Role",
                [
                    "Software Engineer / Developer",
                    "Full Stack Web Developer",
                    "Frontend Engineer (React / Next.js)",
                    "Backend Engineer (Python / Node / Java)",
                    "Data Scientist / AI Engineer",
                    "Mobile App Developer (Flutter / Android)",
                    "DevOps / Cloud Engineer",
                    "Product Manager / Analyst"
                ]
            )
            interview_mode = st.selectbox(
                "Interview Mode",
                [
                    "Mixed Interview (Recommended)",
                    "Technical Mastery",
                    "HR / Behavioral (STAR Focus)",
                    "Project Deep Dive",
                    "Resume Deep Dive",
                    "Practice / Learning Mode (High Coaching)",
                    "Pressure Interview (Challenging Edge Cases)"
                ],
                help="Adapts the types of questions and coaching style to your interview goal."
            )
            session_duration_mode = st.selectbox(
                "Session Duration / Target",
                [
                    "Quick Practice (5 Questions)",
                    "15-minute Session (~8 Questions)",
                    "30-minute Session (~14 Questions)",
                    "45-minute Session (~20 Questions)",
                    "Unlimited Practice (End anytime manually)"
                ]
            )

        with c2:
            target_company = st.text_input("Target Company (Optional)", placeholder="e.g. Google, Amazon, Microsoft, Startup")
            starting_difficulty = st.selectbox(
                "Starting Difficulty",
                ["Beginner", "Intermediate", "Advanced"],
                index=0,
                help="The AI will adaptively promote or simplify difficulty based on how you answer."
            )
            experience_level = st.selectbox(
                "Experience Level",
                ["Fresher / College Student", "Junior Developer (1-2 Years)", "Mid-Level Engineer (3-5 Years)", "Career Switcher / Transitioning"]
            )
            grace_years = st.number_input(
                "Grace / Career Gap Years to Address",
                min_value=0,
                max_value=10,
                value=0,
                help="If you had an academic or career delay, the coach will train you to explain it with high confidence."
            )

        persona = st.selectbox(
            "Interviewer Persona & Style",
            [
                "Professional & Encouraging Tech Lead",
                "Friendly HR & Culture Specialist",
                "Strict FAANG Bar Raiser",
                "Startup Founder / CTO"
            ]
        )

        st.write("")
        if st.button("🚀 Initialize Adaptive Interview Room", type="primary", use_container_width=True):
            raw_text = ""
            filename = "Sample_Resume.txt"

            if uploaded_file is not None:
                filename = uploaded_file.name
                if uploaded_file.type == "application/pdf":
                    raw_text = extract_text_from_pdf(uploaded_file.read())
                else:
                    raw_text = uploaded_file.read().decode("utf-8", errors="ignore")
            elif sample_resume_btn:
                raw_text = """
                NAKUL BIDHURI
                Computer Science Graduate | Email: nakul@example.com | Phone: +91 9876543210
                
                EDUCATION:
                B.Tech in Computer Science & Engineering (2020 - 2024), GPA: 8.5/10
                
                TECHNICAL SKILLS:
                Languages: Python, JavaScript, SQL, HTML/CSS
                Frameworks: Streamlit, FastAPI, React, Node.js, Django
                Databases & Tools: PostgreSQL, SQLite, Git, GitHub, Docker, Postman
                Concepts: REST APIs, Data Structures, Machine Learning, System Design Basics
                
                PROJECTS:
                1. AI Interview Copilot:
                   - Built an interactive conversational voice interview platform using Python, Streamlit, and LLMs.
                   - Implemented real-time Speech-to-Text and Text-to-Speech walkie-talkie mode for realistic practice.
                   - Integrated automated candidate evaluation, scoring, and PDF report generation.
                2. Real-Time Chat Application:
                   - Developed responsive multi-room web app using Node.js, WebSockets, and MongoDB.
                   - Handled concurrency for up to 500 simultaneous users with sub-50ms message latency.
                
                ACHIEVEMENTS & CERTIFICATIONS:
                - Solved 250+ problems on LeetCode across Data Structures and Algorithms.
                - Certified in Full Stack Python Development.
                """
            else:
                st.warning("Please upload a resume or select the sample resume to begin.")
                st.stop()

            with st.spinner("🔍 Analyzing resume & establishing candidate profile..."):
                parsed = parse_resume(raw_text)
                detected_grace = grace_years or parsed.get("detected_grace_years", 0)

                # Initialize SessionContext
                session_id = str(uuid.uuid4())
                ctx = SessionContext(
                    session_id=session_id,
                    candidate_name=parsed.get("candidate_name", "Candidate"),
                    target_role=target_role,
                    target_company=target_company,
                    experience_level=experience_level,
                    grace_years=detected_grace,
                    persona=persona,
                    interview_mode=interview_mode,
                    session_duration_mode=session_duration_mode,
                    starting_difficulty=starting_difficulty,
                    resume_data=parsed
                )

            with st.spinner("🤖 AI Coach is crafting your first tailored question..."):
                first_q = generate_adaptive_question(
                    context=ctx,
                    request_new_question=False,
                    api_key=st.session_state.get("api_key"),
                    provider=st.session_state.get("llm_provider", "gemini")
                )
                ctx.add_question(first_q)
                st.session_state.session_context = ctx
                st.session_state.current_question_state = "answering"
                st.session_state.interview_stage = "LIVE"
                st.rerun()

    with col_info:
        st.markdown(
            """
            <div class="card" style="text-align: left;">
              <h3 style="color: #38bdf8;">🧠 How Adaptive Coaching Works</h3>
              <p style="color: #cbd5e1; font-size: 13.5px; line-height: 1.5;">
                Unlike fixed quizzes, this platform listens to your exact answers, adapts future questions, 
                and provides immediate feedback so you learn while practicing:
              </p>
              <ul style="color: #94a3b8; font-size: 13px; line-height: 1.6; padding-left: 18px; margin-top: 10px;">
                <li><b>No Fixed Limits:</b> Practice in 5-question bursts, timed rounds, or unlimited mode.</li>
                <li><b>Smart Follow-ups:</b> The AI asks conversational follow-ups on your projects and stack choices.</li>
                <li><b>Try Again (Retry):</b> Rework any answer with guidance to see measurable improvement.</li>
                <li><b>New Question Option:</b> Switch questions without penalty if you get stuck.</li>
                <li><b>Adaptive Difficulty:</b> Automatically scales from Beginner to Advanced as you excel.</li>
              </ul>
            </div>
            """,
            unsafe_allow_html=True
        )


# ==========================================
# STAGE 2: LIVE ADAPTIVE INTERVIEW STUDIO
# ==========================================
elif st.session_state.interview_stage == "LIVE":
    ctx: SessionContext = st.session_state.session_context
    if not ctx or not ctx.questions:
        st.warning("No active session found. Returning to setup.")
        reset_interview()

    curr_q = ctx.get_current_question()
    q_id = curr_q.get("id", 1)
    q_topic = curr_q.get("topic", "General")
    q_type = curr_q.get("type", "Question")
    q_diff = curr_q.get("difficulty", ctx.current_difficulty)
    q_text = curr_q.get("question", "")
    q_focus = curr_q.get("focus", "")
    q_hint = curr_q.get("hint_for_candidate", "")
    attempts = curr_q.get("attempts", [])
    attempt_count = len(attempts)

    # 1. Top Bar: Restrained, Professional Console Header
    h_col1, h_col2, h_col3, h_col4 = st.columns([1.5, 1.2, 1.2, 1.1])
    with h_col1:
        st.markdown(f"**🎯 {ctx.target_role}**")
        st.caption(f"Mode: `{ctx.interview_mode}`")
    with h_col2:
        diff_color = "#10b981" if q_diff == "Beginner" else ("#0284c7" if q_diff == "Intermediate" else "#a855f7")
        st.markdown(f"**Difficulty:** <span style='color: {diff_color}; font-weight: bold;'>{q_diff}</span>", unsafe_allow_html=True)
        st.caption(f"Track: {ctx.session_duration_mode.split('(')[0].strip()}")
    with h_col3:
        target_q = ctx.get_target_question_count()
        progress_label = f"Question #{len(ctx.questions)}" + (f" of ~{target_q}" if target_q else "")
        st.markdown(f"**{progress_label}**")
        st.caption(f"Elapsed: ⏱️ {ctx.get_elapsed_formatted()}")
    with h_col4:
        if st.button("🛑 End Session & Review", type="secondary", use_container_width=True):
            st.session_state.interview_stage = "EVALUATION"
            st.rerun()

    st.markdown("<hr style='border: 0; border-top: 1px solid rgba(255,255,255,0.08); margin: 8px 0 16px 0;'>", unsafe_allow_html=True)

    # Secondary Info & Warning if applicable
    if st.session_state.new_q_warning:
        st.info(st.session_state.new_q_warning)
        st.session_state.new_q_warning = None

    # 2. Main Question Card & Audio Widget
    st.markdown(
        f"""
        <div class="question-banner">
          <div class="question-meta">{q_topic.upper()} • {q_type.upper()} • FOCUS: {q_focus}</div>
          <div class="question-text">"{q_text}"</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Walkie-Talkie Console
    render_walkie_talkie_widget(
        current_question=q_text,
        candidate_name=ctx.candidate_name,
        interviewer_persona=ctx.persona,
        auto_speak=True
    )

    st.write("")

    # ==========================================
    # SUB-STATE A: CANDIDATE ANSWERING
    # ==========================================
    if st.session_state.current_question_state in ("answering", "retrying"):
        is_retry = (st.session_state.current_question_state == "retrying") or (attempt_count > 0)
        attempt_label = f"Attempt #{attempt_count + 1}" if is_retry else "First Attempt"

        st.markdown(f"#### 🎙️ Your Spoken Answer ({attempt_label})")
        with st.expander("💡 Pro Tip: How to structure this answer", expanded=False):
            st.info(q_hint)

        candidate_answer_input = st.text_area(
            "Spoken transcript appears here in real-time (you can also edit or type directly):",
            value=st.session_state.active_answer_buffer,
            height=130,
            placeholder="Click '🎙️ Push to Talk / Speak' above and speak your answer. Your words will appear here...",
            key=f"text_input_{q_id}_{attempt_count}"
        )

        # Control Row
        c_sub, c_new, c_hint = st.columns([1.8, 1.2, 1])

        with c_sub:
            submit_label = "🚀 Submit Retry Answer" if is_retry else "🚀 Transmit Answer (Over & Out)"
            if st.button(submit_label, type="primary", use_container_width=True):
                final_answer = candidate_answer_input.strip()
                if not final_answer:
                    st.warning("Please speak or type your answer before transmitting.")
                else:
                    with st.spinner("🧠 AI Interview Coach is analyzing your answer in real-time..."):
                        prev_attempt = attempts[-1] if attempts else None
                        coaching = evaluate_answer_realtime(
                            question_obj=curr_q,
                            answer=final_answer,
                            attempt_number=attempt_count + 1,
                            previous_attempt=prev_attempt,
                            context=ctx.to_dict(),
                            api_key=st.session_state.get("api_key"),
                            provider=st.session_state.get("llm_provider", "gemini")
                        )
                        ctx.record_attempt(final_answer, coaching)
                        st.session_state.current_question_state = "reviewed"
                        st.session_state.active_answer_buffer = ""
                        st.rerun()

        with c_new:
            # "New Question" replaces "Skip Question"
            if st.button("🔄 Request New Question", use_container_width=True, help="Don't know this question? Request another question testing the same competency without penalty."):
                if ctx.new_question_count_for_current >= ctx.max_new_questions_per_topic:
                    st.session_state.new_q_warning = "⚠️ You have reached the replacement limit for this specific topic. Give this question your best try!"
                    st.rerun()
                else:
                    ctx.new_question_count_for_current += 1
                    with st.spinner("🔄 Generating an alternative question testing the same competency..."):
                        new_q = generate_adaptive_question(
                            context=ctx,
                            request_new_question=True,
                            api_key=st.session_state.get("api_key"),
                            provider=st.session_state.get("llm_provider", "gemini")
                        )
                        ctx.add_question(new_q)
                        st.session_state.current_question_state = "answering"
                        st.session_state.active_answer_buffer = ""
                        st.rerun()

    # ==========================================
    # SUB-STATE B: REVIEWED & REAL-TIME COACHING
    # ==========================================
    elif st.session_state.current_question_state == "reviewed":
        latest_attempt = attempts[-1] if attempts else {}
        coaching = latest_attempt.get("coaching", {})
        att_num = latest_attempt.get("attempt_number", 1)
        score_val = coaching.get("score", 7.0)

        # Coaching Card
        st.markdown(
            f"""
            <div style="background: rgba(15, 23, 42, 0.95); border: 1px solid rgba(56, 189, 248, 0.3); border-radius: 14px; padding: 20px; margin: 15px 0;">
              <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid rgba(255,255,255,0.08); padding-bottom: 10px; margin-bottom: 12px;">
                <div>
                  <span style="font-size: 16px; font-weight: bold; color: #38bdf8;">🎯 AI Coach Feedback • Attempt #{att_num}</span>
                  <span style="font-size: 13px; color: #94a3b8; margin-left: 8px;">(Topic: {q_topic})</span>
                </div>
                <div>
                  <span style="font-size: 22px; font-weight: 800; color: #10b981;">{score_val}</span>
                  <span style="font-size: 13px; color: #94a3b8;">/ 10</span>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Retry Comparison Badge if applicable
        comparison = coaching.get("attempt_comparison", "")
        if comparison and att_num > 1:
            st.success(f"📈 **Improvement Recognized:** {comparison}")

        # Feedback Columns
        c_good, c_imp = st.columns(2, gap="medium")
        with c_good:
            st.markdown("##### 🟢 What was good:")
            for g in coaching.get("what_was_good", ["Solid understanding demonstrated."]):
                st.markdown(f"• {g}")

        with c_imp:
            st.markdown("##### 🟡 What could be improved:")
            for imp in coaching.get("what_could_be_improved", ["Add more technical depth."]):
                st.markdown(f"• {imp}")

        # Missing concepts & structure
        missing = coaching.get("what_was_missing", [])
        if missing:
            st.markdown("##### 🔴 What was missing or omitted:")
            for m in missing:
                st.markdown(f"• *{m}*")

        formula = coaching.get("how_to_structure", "")
        if formula:
            st.info(f"📐 **Winning Structure Formula:** {formula}")

        st.write("")
        st.markdown("<hr style='border: 0; border-top: 1px solid rgba(255,255,255,0.08); margin: 12px 0;'>", unsafe_allow_html=True)

        # Next Step Actions: "Try Again" vs "Next Question"
        col_retry, col_next = st.columns(2, gap="large")

        with col_retry:
            if st.button("🔁 Try Again (Retry This Question)", type="secondary", use_container_width=True, help="Practice makes perfect! Re-answer applying the feedback above."):
                ctx.total_retries += 1
                st.session_state.current_question_state = "retrying"
                st.session_state.active_answer_buffer = ""
                st.rerun()

        with col_next:
            if st.button("➡️ Proceed to Next Question", type="primary", use_container_width=True):
                # Check if session should naturally conclude
                if ctx.is_time_or_count_reached():
                    st.session_state.interview_stage = "EVALUATION"
                    st.rerun()
                else:
                    with st.spinner("🤖 AI Interviewer is preparing the next adaptive question..."):
                        next_q = generate_adaptive_question(
                            context=ctx,
                            request_new_question=False,
                            api_key=st.session_state.get("api_key"),
                            provider=st.session_state.get("llm_provider", "gemini")
                        )
                        ctx.add_question(next_q)
                        st.session_state.current_question_state = "answering"
                        st.session_state.active_answer_buffer = ""
                        st.rerun()


# ==========================================
# STAGE 3: POST-INTERVIEW COMPREHENSIVE EVALUATION
# ==========================================
elif st.session_state.interview_stage == "EVALUATION":
    ctx: SessionContext = st.session_state.session_context

    st.markdown("<div class='main-title'>🏆 Comprehensive Interview Performance Report</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Detailed scorecard, retry improvements, questions struggled with, and personalized next steps.</div>", unsafe_allow_html=True)

    # Run evaluation if not already done
    if not st.session_state.eval_result and ctx:
        with st.spinner("🧠 Executive AI Hiring Director is evaluating your complete adaptive session..."):
            eval_data = evaluate_interview(
                candidate_name=ctx.candidate_name,
                target_role=ctx.target_role,
                target_company=ctx.target_company,
                experience_level=ctx.experience_level,
                grace_years=ctx.grace_years,
                resume_summary=ctx.resume_data.get("projects_summary", ""),
                transcript=ctx.questions,
                api_key=st.session_state.get("api_key"),
                provider=st.session_state.get("llm_provider", "gemini"),
                session_context=ctx
            )
            st.session_state.eval_result = eval_data

            # Generate PDF
            pdf_path = generate_interview_pdf(
                session_id=ctx.session_id,
                candidate_name=ctx.candidate_name,
                target_role=ctx.target_role,
                target_company=ctx.target_company,
                experience_level=ctx.experience_level,
                grace_years=ctx.grace_years,
                overall_score=eval_data.get("overall_score", 8.2),
                scores=eval_data.get("scores", {}),
                feedback=eval_data,
                transcript=ctx.questions
            )
            st.session_state.pdf_path = pdf_path

            # Save in SQLite Database
            save_interview(
                session_id=ctx.session_id,
                candidate_name=ctx.candidate_name,
                target_role=ctx.target_role,
                target_company=ctx.target_company,
                experience_level=ctx.experience_level,
                grace_years=ctx.grace_years,
                interviewer_persona=ctx.persona,
                resume_filename=ctx.resume_data.get("candidate_name", "Resume") + ".pdf",
                resume_summary=ctx.resume_data.get("projects_summary", ""),
                overall_score=eval_data.get("overall_score", 8.2),
                scores=eval_data.get("scores", {}),
                transcript=ctx.questions,
                feedback=eval_data,
                report_path=pdf_path
            )

    eval_data = st.session_state.eval_result
    overall = eval_data.get("overall_score", 8.2)
    verdict = eval_data.get("readiness_verdict", "Interview Ready")
    scores = eval_data.get("scores", {})

    # 1. Highlights & Score Card
    top1, top2 = st.columns([1, 2], gap="large")

    with top1:
        st.markdown(
            f"""
            <div class="card">
              <h3>Interview Readiness Score</h3>
              <div class="score-big">{overall:.1f} <span style="font-size: 22px; color: #94a3b8;">/ 10</span></div>
              <div style="margin-top: 10px;">
                <span class="pill-badge pill-green" style="font-size: 14px;">{verdict}</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.write("")
        if st.session_state.pdf_path and Path(st.session_state.pdf_path).exists():
            pdf_bytes = get_pdf_bytes(st.session_state.pdf_path)
            st.download_button(
                label="📥 Download Official PDF Report",
                data=pdf_bytes,
                file_name=Path(st.session_state.pdf_path).name,
                mime="application/pdf",
                type="primary",
                use_container_width=True
            )

        if st.button("🔄 Practice Another Interview", use_container_width=True):
            reset_interview()

    with top2:
        st.markdown("### 📊 Core Competencies Evaluated")
        sc1, sc2, sc3 = st.columns(3)
        with sc1:
            st.metric("Technical Knowledge", f"{scores.get('technical_knowledge', 8.0):.1f} / 10")
            st.metric("Problem Solving", f"{scores.get('problem_solving', 8.0):.1f} / 10")
            st.metric("Resume Mastery", f"{scores.get('resume_knowledge', 8.5):.1f} / 10")
        with sc2:
            st.metric("Communication Clarity", f"{scores.get('communication', 8.2):.1f} / 10")
            st.metric("Answer Structure", f"{scores.get('answer_structure', 8.0):.1f} / 10")
        with sc3:
            st.metric("Confidence & Delivery", f"{scores.get('confidence', 8.0):.1f} / 10")
            st.metric("Behavioral Performance", f"{scores.get('behavioral_performance', 7.8):.1f} / 10")

    st.write("")
    st.divider()

    # 2. Most Improved Answer Highlight
    most_imp = eval_data.get("most_improved_answer")
    if most_imp and isinstance(most_imp, dict) and most_imp.get("question"):
        st.markdown("### 🚀 Most Improved Answer Spotlight")
        st.markdown(
            f"""
            <div style="background: rgba(16, 185, 129, 0.12); border-left: 4px solid #10b981; border-radius: 10px; padding: 16px 20px; margin-bottom: 20px;">
              <span style="color: #34d399; font-weight: bold; font-size: 14px;">🌟 {most_imp.get('topic', 'Key Question')}</span>
              <p style="margin: 4px 0 8px 0; color: #ffffff; font-size: 15px; font-weight: 600;">"{most_imp.get('question', '')}"</p>
              <div style="font-size: 13.5px; color: #cbd5e1; line-height: 1.5;">
                <b>Improvement Analysis:</b> {most_imp.get('improvement_analysis', 'Demonstrated clear growth from initial answer to second attempt.')}
              </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    # 3. Strengths vs Weaknesses
    c_str, c_weak = st.columns(2, gap="medium")
    with c_str:
        st.markdown("### 💪 Key Strengths")
        for s in eval_data.get("top_strengths", []):
            st.success(f"✔ **{s}**")

    with c_weak:
        st.markdown("### ⚠️ Areas for Targeted Polish")
        for w in eval_data.get("weak_areas", []):
            st.warning(f"⚡ **{w}**")

    # 4. Questions Struggled With
    struggled = eval_data.get("questions_struggled_with", [])
    if struggled:
        st.write("")
        st.markdown("### 🧗 Questions Struggled With & How to Recover")
        for item in struggled:
            if isinstance(item, dict):
                st.info(f"**{item.get('topic', 'Question')}:** {item.get('question', '')}\n\n*How to master this:* {item.get('reason', '')}")

    # 5. Concepts to Revise & Actionable Next Steps
    st.write("")
    c_rev, c_plan = st.columns(2, gap="medium")
    with c_rev:
        st.markdown("### 📚 Key Concepts to Revise")
        for c in eval_data.get("concepts_to_revise", []):
            st.markdown(f"• **{c}**")

    with c_plan:
        st.markdown("### 🚀 Personalized Next Interview Plan")
        for step in eval_data.get("personalized_next_interview_plan", []):
            st.markdown(f"✔ **{step}**")

    # 6. Grace Years Coaching
    if ctx and ctx.grace_years > 0:
        st.write("")
        st.markdown("### ⏳ Grace Years & Career Gap Strategy")
        gy = eval_data.get("grace_years_coaching", {})
        if isinstance(gy, dict):
            st.markdown(f"**Coach Analysis:** {gy.get('analysis', '')}")
            st.markdown(
                f"""
                <div style="background: rgba(0, 114, 255, 0.12); border-left: 4px solid #0072ff; padding: 14px 18px; border-radius: 8px; margin: 10px 0;">
                  <span style="color: #38bdf8; font-weight: bold; font-size: 13px;">🎯 Recommended Script to Say:</span>
                  <p style="margin: 4px 0 0 0; color: #ffffff; font-style: italic; font-size: 14px;">"{gy.get('power_statement', '')}"</p>
                </div>
                """,
                unsafe_allow_html=True
            )
