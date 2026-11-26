import streamlit as st
import time
import uuid
from pathlib import Path
from datetime import datetime
import pandas as pd

from database.database import init_db, save_interview, get_all_interviews, get_dashboard_metrics, delete_interview
from utils.resume_parser import extract_text_from_pdf, parse_resume
from ai.adaptive_engine import SessionContext
from ai.question_generator import generate_adaptive_question
from ai.coaching import evaluate_answer_realtime
from ai.evaluator import evaluate_interview
from ai.llm import transcribe_audio_bytes
from utils.pdf_generator import generate_interview_pdf, get_pdf_bytes
from utils.answer_component_wrapper import render_answer_box

# Initialize Database
init_db()

# Page configuration - Sidebar completely collapsed by default
st.set_page_config(
    page_title="AI Interview Copilot Pro",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Load calm, professional executive CSS
css_file = Path("assets/style.css")
if css_file.exists():
    with open(css_file, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Initialize Session State
if "app_stage" not in st.session_state:
    st.session_state.app_stage = "SETUP"  # SETUP, BRIEFING, LIVE, EVALUATION
if "session_context" not in st.session_state:
    st.session_state.session_context = None
if "current_q_state" not in st.session_state:
    st.session_state.current_q_state = "answering"  # answering, reviewed, retrying
if "eval_result" not in st.session_state:
    st.session_state.eval_result = {}
if "pdf_path" not in st.session_state:
    st.session_state.pdf_path = None
if "user_typed_answer" not in st.session_state:
    st.session_state.user_typed_answer = ""
if "new_q_notice" not in st.session_state:
    st.session_state.new_q_notice = None
if "last_transcribed_hash" not in st.session_state:
    st.session_state.last_transcribed_hash = None


def reset_to_setup():
    st.session_state.app_stage = "SETUP"
    st.session_state.session_context = None
    st.session_state.current_q_state = "answering"
    st.session_state.eval_result = {}
    st.session_state.pdf_path = None
    st.session_state.user_typed_answer = ""
    st.session_state.new_q_notice = None
    st.session_state.last_transcribed_hash = None
    st.rerun()


# ==============================================================================
# STAGE 1: DIRECT INTERVIEW SETUP
# ==============================================================================
if st.session_state.app_stage == "SETUP":
    st.markdown("<div class='main-title'>🎯 AI Interview Copilot Pro</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Professional Adaptive AI Interview Coach • Upload your resume to begin your personalized session</div>", unsafe_allow_html=True)

    col_setup, col_info = st.columns([1.6, 1], gap="large")

    with col_setup:
        st.markdown("### 📄 1. Upload Your Resume")
        uploaded_file = st.file_uploader(
            "Upload Resume (PDF or TXT format)",
            type=["pdf", "txt"],
            help="AI will read your projects, skills, and background to tailor every interview question."
        )

        sample_resume_btn = st.checkbox("Or use sample software engineering student resume for quick practice", value=False)

        st.markdown("### 🎯 2. Interview Track & Difficulty")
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
            selected_difficulty = st.selectbox(
                "Select Difficulty Level",
                ["Beginner (Easy)", "Intermediate (Medium)", "Advanced (Hard)"],
                index=1,
                help="Choose your preferred difficulty. You can also adjust it anytime during the interview."
            )
            session_duration_mode = st.selectbox(
                "Session Duration",
                [
                    "Quick Practice (5 Questions)",
                    "15-minute Session (~8 Questions)",
                    "30-minute Session (~14 Questions)",
                    "Unlimited Practice (End whenever ready)"
                ]
            )

        with c2:
            target_company = st.text_input("Target Company (Optional)", placeholder="e.g. Google, Amazon, Microsoft, Startup")
            interview_mode = st.selectbox(
                "Interview Mode",
                [
                    "Mixed Interview (Recommended)",
                    "Technical Mastery",
                    "HR / Behavioral (STAR Focus)",
                    "Project Deep Dive",
                    "Resume Deep Dive",
                    "Practice / Learning Mode"
                ]
            )
            grace_years = st.number_input(
                "Grace / Career Gap Years to Address",
                min_value=0,
                max_value=10,
                value=0,
                help="If you took a career gap or graduation delay, the coach will train you to explain it positively."
            )

        st.write("")
        if st.button("🚀 Analyze Resume & Prepare Interview", type="primary", use_container_width=True):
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

            diff_clean = selected_difficulty.split()[0].strip()

            with st.spinner("🔍 Reading resume & extracting skills, projects, and specializations..."):
                parsed = parse_resume(raw_text)
                detected_grace = grace_years or parsed.get("detected_grace_years", 0)

                ctx = SessionContext(
                    session_id=str(uuid.uuid4()),
                    candidate_name=parsed.get("candidate_name", "Candidate"),
                    target_role=target_role,
                    target_company=target_company,
                    experience_level="Student / Graduate",
                    grace_years=detected_grace,
                    persona="Professional & Encouraging Tech Lead",
                    interview_mode=interview_mode,
                    session_duration_mode=session_duration_mode,
                    starting_difficulty=diff_clean,
                    resume_data=parsed
                )

            with st.spinner("🤖 Preparing your personalized candidate briefing & opening question..."):
                opening_q = generate_adaptive_question(
                    context=ctx,
                    request_new_question=False,
                    api_key=st.session_state.get("api_key"),
                    provider=st.session_state.get("llm_provider", "gemini")
                )
                ctx.add_question(opening_q)
                st.session_state.session_context = ctx
                st.session_state.app_stage = "BRIEFING"
                st.session_state.current_q_state = "answering"
                st.rerun()

    with col_info:
        st.markdown(
            """
            <div class="card" style="text-align: left;">
              <h3 style="color: #38bdf8;">💡 How Your Session Runs</h3>
              <p style="color: #cbd5e1; font-size: 13.5px; line-height: 1.55;">
                This platform is built to coach and prepare you, not judge or reject:
              </p>
              <ul style="color: #94a3b8; font-size: 13px; line-height: 1.6; padding-left: 18px; margin-top: 8px;">
                <li><b>Profile Briefing:</b> The AI summarizes what you've done, your projects, and your core qualities.</li>
                <li><b>Voice / Audio Mode:</b> Hear questions spoken aloud (TTS) and speak your answer (STT).</li>
                <li><b>Instant Coaching:</b> Get immediate guidance on what was good and what was missing.</li>
                <li><b>Try Again:</b> Re-answer any question to improve your score immediately.</li>
                <li><b>New Question:</b> Request a different question on the same skill without penalty.</li>
                <li><b>Adjustable Difficulty:</b> Set to Beginner, Intermediate, or Advanced anytime.</li>
              </ul>
            </div>
            """,
            unsafe_allow_html=True
        )


# ==============================================================================
# STAGE 2: RESUME ANALYSIS & INTRO BRIEFING
# ==============================================================================
elif st.session_state.app_stage == "BRIEFING":
    ctx: SessionContext = st.session_state.session_context
    resume = ctx.resume_data

    st.markdown("<div class='main-title'>📋 Candidate Profile & Interview Briefing</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>The AI has analyzed your resume. Review your briefing and intro pitch before opening the live interview room.</div>", unsafe_allow_html=True)

    col_b1, col_b2 = st.columns([1.5, 1], gap="large")

    with col_b1:
        with st.container(border=True):
            st.caption("👤 CANDIDATE OVERVIEW")
            st.subheader(resume.get("candidate_name", "Candidate"))
            
            c_meta1, c_meta2 = st.columns(2)
            with c_meta1:
                st.markdown(f"**🎯 Target Role:** {ctx.target_role}")
                if ctx.target_company:
                    st.caption(f"Target Company: {ctx.target_company}")
            with c_meta2:
                st.markdown(f"**⚡ Mode:** `{ctx.interview_mode}`")
                st.markdown(f"**📊 Difficulty:** `{ctx.current_difficulty}`")
            
            if ctx.grace_years > 0:
                st.markdown(f"**⏳ Grace / Gap Years:** {ctx.grace_years} year(s)")

            st.divider()

            st.markdown("#### 🛠️ What You Have Done (Key Projects & Highlights)")
            projects_summary = resume.get("projects_summary", "Demonstrated hands-on software development projects.")
            st.markdown(projects_summary)

            st.divider()

            st.markdown("#### ⭐ Main Specialization & Top Qualities")
            st.markdown(
                "• Strong foundation in core technical principles & hands-on development.  \n"
                "• Demonstrated ability to build working solutions and articulate engineering trade-offs.  \n"
                "• Adaptable mindset tailored for growth and immediate team contribution."
            )

        st.write("")
        curr_q = ctx.get_current_question()
        st.markdown("### 🎙️ Your Opening Interview Question:")
        with st.container(border=True):
            q_topic_str = curr_q.get("topic", "INTRODUCTION").upper()
            st.caption(f"🎯 {q_topic_str} • OPENING ROUND")
            st.markdown(f"### \"{curr_q.get('question', '')}\"")

        st.write("")
        c_edit, c_enter = st.columns(2)
        with c_edit:
            if st.button("⬅ Adjust Resume / Settings", use_container_width=True):
                st.session_state.app_stage = "SETUP"
                st.rerun()
        with c_enter:
            if st.button("🎙️ Enter Live Interview Room", type="primary", use_container_width=True):
                st.session_state.app_stage = "LIVE"
                st.session_state.current_q_state = "answering"
                st.session_state.user_typed_answer = ""
                st.session_state.last_transcribed_hash = None
                st.rerun()

    with col_b2:
        with st.container(border=True):
            st.markdown("### 🛠️ Identified Skills Taxonomy")
            skills = resume.get("skills", [])
            if skills:
                st.markdown(" ".join([f"`{s}`" for s in skills[:20]]))
            else:
                st.info("Core software development and general computing skills.")

            st.divider()
            st.markdown("### ⏳ Grace Years Narrative")
            if ctx.grace_years > 0:
                st.info(f"Coach Note: Frame your {ctx.grace_years} gap year(s) around deliberate learning, portfolio creation, and mastering key tools.")
            else:
                st.success("Clean timeline detected with no graduation delays.")
            
            st.divider()
            st.markdown("### 💡 Interviewer Persona")
            st.caption(f"Persona: **{ctx.persona}**")
            st.write("Your coach will ask tailored questions based on your background, analyze your answers, and provide real-time coaching to strengthen your skills.")


# ==============================================================================
# STAGE 3: LIVE CONVERSATIONAL INTERVIEW ROOM
# ==============================================================================
elif st.session_state.app_stage == "LIVE":
    ctx: SessionContext = st.session_state.session_context
    if not ctx or not ctx.questions:
        reset_to_setup()

    curr_q = ctx.get_current_question()
    q_id = curr_q.get("id", 1)
    q_topic = curr_q.get("topic", "General")
    q_type = curr_q.get("type", "Question")
    q_text = curr_q.get("question", "")
    q_focus = curr_q.get("focus", "")
    q_hint = curr_q.get("hint_for_candidate", "")
    attempts = curr_q.get("attempts", [])
    attempt_count = len(attempts)

    # Top Bar: Clean, calm status bar with interactive Difficulty Selector!
    col_t1, col_t2, col_t3, col_t4 = st.columns([1.5, 1.4, 1.2, 1.1])
    with col_t1:
        st.markdown(f"**🎯 {ctx.target_role}**")
        st.caption(f"Mode: `{ctx.interview_mode}`")

    with col_t2:
        # Interactive Difficulty selector so student can easily select or see their difficulty!
        diff_options = ["Beginner", "Intermediate", "Advanced"]
        current_diff_idx = diff_options.index(ctx.current_difficulty) if ctx.current_difficulty in diff_options else 1
        new_diff = st.selectbox(
            "Difficulty Level:",
            diff_options,
            index=current_diff_idx,
            key=f"diff_sel_{q_id}",
            help="You can change the difficulty level at any time during the interview."
        )
        if new_diff != ctx.current_difficulty:
            ctx.current_difficulty = new_diff
            curr_q["difficulty"] = new_diff

    with col_t3:
        target_q = ctx.get_target_question_count()
        progress_str = f"Question #{len(ctx.questions)}" + (f" of ~{target_q}" if target_q else "")
        st.markdown(f"**{progress_str}**")
        st.caption(f"Elapsed: ⏱️ {ctx.get_elapsed_formatted()}")

    with col_t4:
        if st.button("🛑 End Session & Review", type="secondary", use_container_width=True):
            st.session_state.app_stage = "EVALUATION"
            st.rerun()

    st.markdown("<hr style='border: 0; border-top: 1px solid rgba(255,255,255,0.06); margin: 6px 0 14px 0;'>", unsafe_allow_html=True)

    if st.session_state.new_q_notice:
        st.info(st.session_state.new_q_notice)
        st.session_state.new_q_notice = None

    st.write("")

    # ==========================================
    # SUB-STATE: ANSWERING / RETRYING
    # ==========================================
    if st.session_state.current_q_state in ("answering", "retrying"):
        is_retry = (st.session_state.current_q_state == "retrying") or (attempt_count > 0)
        attempt_label = f"Attempt #{attempt_count + 1}" if is_retry else "First Attempt"

        # AI Walkie-Talkie Console (Question Dictation + Voice Answer + Direct Submission)
        ans_event = render_answer_box(
            key=f"walkie_{q_id}_{attempt_count}",
            question_text=q_text,
            question_topic=f"{q_topic} • {q_type} • FOCUS: {q_focus}",
            interviewer_persona=ctx.persona,
            default_text=st.session_state.user_typed_answer,
            auto_speak=True
        )

        if ans_event and isinstance(ans_event, dict):
            action = ans_event.get("action")
            if action == "submit":
                clean_ans = ans_event.get("text", "").strip()
                if not clean_ans:
                    st.warning("⚠️ Please speak into the mic or type your answer before submitting.")
                else:
                    with st.spinner("🧠 AI Interview Coach is analyzing your answer in real-time..."):
                        prev_attempt = attempts[-1] if attempts else None
                        coaching = evaluate_answer_realtime(
                            question_obj=curr_q,
                            answer=clean_ans,
                            attempt_number=attempt_count + 1,
                            previous_attempt=prev_attempt,
                            context=ctx.to_dict(),
                            api_key=st.session_state.get("api_key"),
                            provider=st.session_state.get("llm_provider", "gemini")
                        )
                        ctx.record_attempt(clean_ans, coaching)
                        st.session_state.current_q_state = "reviewed"
                        st.session_state.user_typed_answer = ""
                        st.rerun()

            elif action == "new_question":
                if ctx.new_question_count_for_current >= ctx.max_new_questions_per_topic:
                    st.session_state.new_q_notice = "⚠️ Replacement limit reached for this specific topic. Give it your best try!"
                    st.rerun()
                else:
                    ctx.new_question_count_for_current += 1
                    with st.spinner("🔄 Generating an alternative question testing the same competency..."):
                        alt_q = generate_adaptive_question(
                            context=ctx,
                            request_new_question=True,
                            api_key=st.session_state.get("api_key"),
                            provider=st.session_state.get("llm_provider", "gemini")
                        )
                        ctx.add_question(alt_q)
                        st.session_state.current_q_state = "answering"
                        st.session_state.user_typed_answer = ""
                        st.rerun()

        # Fallback controls if custom component returns None or in standard HTML mode
        if ans_event is None:
            ans_input = st.text_area(
                "💬 Your Answer (You can edit or type directly):",
                value=st.session_state.user_typed_answer,
                height=110,
                placeholder="Speak in the Walkie-Talkie above or type your answer here...",
                key=f"fb_ans_{q_id}_{attempt_count}"
            )
            col_sub, col_new = st.columns([1.6, 1.2])
            with col_sub:
                if st.button("🚀 Transmit & Submit Answer", type="primary", use_container_width=True, key=f"btn_sub_{q_id}_{attempt_count}"):
                    clean_ans = ans_input.strip()
                    if not clean_ans:
                        st.warning("⚠️ Please speak into the mic or type your answer before submitting.")
                    else:
                        with st.spinner("🧠 AI Interview Coach is analyzing your answer in real-time..."):
                            prev_attempt = attempts[-1] if attempts else None
                            coaching = evaluate_answer_realtime(
                                question_obj=curr_q,
                                answer=clean_ans,
                                attempt_number=attempt_count + 1,
                                previous_attempt=prev_attempt,
                                context=ctx.to_dict(),
                                api_key=st.session_state.get("api_key"),
                                provider=st.session_state.get("llm_provider", "gemini")
                            )
                            ctx.record_attempt(clean_ans, coaching)
                            st.session_state.current_q_state = "reviewed"
                            st.session_state.user_typed_answer = ""
                            st.rerun()
            with col_new:
                if st.button("🔄 Request New Question", use_container_width=True, key=f"btn_new_{q_id}_{attempt_count}"):
                    if ctx.new_question_count_for_current >= ctx.max_new_questions_per_topic:
                        st.session_state.new_q_notice = "⚠️ Replacement limit reached for this specific topic. Give it your best try!"
                        st.rerun()
                    else:
                        ctx.new_question_count_for_current += 1
                        with st.spinner("🔄 Generating an alternative question testing the same competency..."):
                            alt_q = generate_adaptive_question(
                                context=ctx,
                                request_new_question=True,
                                api_key=st.session_state.get("api_key"),
                                provider=st.session_state.get("llm_provider", "gemini")
                            )
                            ctx.add_question(alt_q)
                            st.session_state.current_q_state = "answering"
                            st.session_state.user_typed_answer = ""
                            st.rerun()

    # ==========================================
    # SUB-STATE: REVIEWED & REAL-TIME COACHING
    # ==========================================
    elif st.session_state.current_q_state == "reviewed":
        latest = attempts[-1] if attempts else {}
        coaching = latest.get("coaching", {})
        att_num = latest.get("attempt_number", 1)
        score_val = coaching.get("score", 7.0)

        with st.container(border=True):
            cf1, cf2 = st.columns([3, 1])
            with cf1:
                st.markdown(f"### 🎯 AI Coach Feedback • Attempt #{att_num}")
                st.caption(f"Topic: **{q_topic}**")
            with cf2:
                st.metric("Score", f"{score_val:.1f} / 10")

        comparison = coaching.get("attempt_comparison", "")
        if comparison and att_num > 1:
            st.success(f"📈 **Improvement Recognized:** {comparison}")

        cg1, cg2 = st.columns(2, gap="medium")
        with cg1:
            st.markdown("##### 🟢 What was good:")
            for g in coaching.get("what_was_good", ["Good foundational answer."]):
                st.markdown(f"• {g}")

        with cg2:
            st.markdown("##### 🟡 What could be improved:")
            for imp in coaching.get("what_could_be_improved", ["Deepen technical terminology."]):
                st.markdown(f"• {imp}")

        missing = coaching.get("what_was_missing", [])
        if missing:
            st.markdown("##### 🔴 What was missing or omitted:")
            for m in missing:
                st.markdown(f"• *{m}*")

        formula = coaching.get("how_to_structure", "")
        if formula:
            st.info(f"📐 **Winning Structure:** {formula}")

        st.write("")
        st.divider()

        col_try, col_fwd = st.columns(2, gap="large")

        with col_try:
            if st.button("🔁 Try Again (Retry This Question)", type="secondary", use_container_width=True, help="Practice makes perfect! Re-answer with the coaching advice applied."):
                ctx.total_retries += 1
                st.session_state.current_q_state = "retrying"
                st.session_state.user_typed_answer = ""
                st.session_state.last_transcribed_hash = None
                st.rerun()

        with col_fwd:
            if st.button("➡️ Proceed to Next Question", type="primary", use_container_width=True):
                if ctx.is_time_or_count_reached():
                    st.session_state.app_stage = "EVALUATION"
                    st.rerun()
                else:
                    with st.spinner("🤖 AI Coach is preparing your next adaptive question..."):
                        next_q = generate_adaptive_question(
                            context=ctx,
                            request_new_question=False,
                            api_key=st.session_state.get("api_key"),
                            provider=st.session_state.get("llm_provider", "gemini")
                        )
                        ctx.add_question(next_q)
                        st.session_state.current_q_state = "answering"
                        st.session_state.user_typed_answer = ""
                        st.session_state.last_transcribed_hash = None
                        st.rerun()


# ==============================================================================
# STAGE 4: POST-INTERVIEW COMPREHENSIVE REPORT
# ==============================================================================
elif st.session_state.app_stage == "EVALUATION":
    ctx: SessionContext = st.session_state.session_context

    st.markdown("<div class='main-title'>🏆 Comprehensive Interview Performance Report</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Executive score breakdown, model answers, retry improvements, and personalized next steps.</div>", unsafe_allow_html=True)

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

            # Save in SQLite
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

    top1, top2 = st.columns([1, 2], gap="large")

    with top1:
        with st.container(border=True):
            st.subheader("Interview Readiness")
            st.metric("Readiness Score", f"{overall:.1f} / 10")
            st.markdown(f"**Verdict:** `{verdict}`")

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
            reset_to_setup()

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

    # Most Improved Answer Spotlight
    most_imp = eval_data.get("most_improved_answer")
    if most_imp and isinstance(most_imp, dict) and most_imp.get("question"):
        st.markdown("### 🌟 Most Improved Answer Spotlight")
        with st.container(border=True):
            st.caption(f"🌟 {most_imp.get('topic', 'Key Question')}")
            st.markdown(f"**Question:** \"{most_imp.get('question', '')}\"")
            st.info(f"**Improvement Analysis:** {most_imp.get('improvement_analysis', 'Showed significant progress.')}")

    # Strengths vs Weaknesses
    c_str, c_weak = st.columns(2, gap="medium")
    with c_str:
        st.markdown("### 💪 Key Strengths")
        for s in eval_data.get("top_strengths", []):
            st.success(f"✔ **{s}**")

    with c_weak:
        st.markdown("### ⚠️ Areas for Targeted Polish")
        for w in eval_data.get("weak_areas", []):
            st.warning(f"⚡ **{w}**")

    # Questions Struggled With
    struggled = eval_data.get("questions_struggled_with", [])
    if struggled:
        st.write("")
        st.markdown("### 🧗 Questions Struggled With & How to Recover")
        for item in struggled:
            if isinstance(item, dict):
                st.info(f"**{item.get('topic', 'Question')}:** {item.get('question', '')}\n\n*How to master this:* {item.get('reason', '')}")

    # Concepts to Revise & Action Plan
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

    # Grace Years Coaching
    if ctx and ctx.grace_years > 0:
        st.write("")
        st.markdown("### ⏳ Grace Years Strategy")
        gy = eval_data.get("grace_years_coaching", {})
        if isinstance(gy, dict):
            st.markdown(f"**Coach Analysis:** {gy.get('analysis', '')}")
            with st.container(border=True):
                st.caption("🎯 Recommended Script to Say:")
                st.markdown(f"*\"{gy.get('power_statement', '')}\"*")


# ==============================================================================
# COLLAPSIBLE FOOTER: PAST INTERVIEW ARCHIVE & METRICS
# ==============================================================================
st.write("")
st.divider()

with st.expander("📜 Past Interview Transcripts & Progress Archive", expanded=False):
    past_interviews = get_all_interviews()
    if not past_interviews:
        st.info("No past sessions recorded yet.")
    else:
        for p_it in past_interviews[:5]:
            p_id = p_it["id"]
            p_name = p_it["candidate_name"]
            p_role = p_it["target_role"]
            p_date = p_it["created_at"]
            p_score = p_it["overall_score"]
            p_path = Path(p_it.get("report_path", ""))

            st.markdown(f"**{p_role}** ({p_name}) — Score: **{p_score:.1f}/10** | Date: `{p_date}`")
            col_d1, col_d2 = st.columns([3, 1])
            with col_d1:
                trans = p_it.get("transcript", [])
                st.caption(f"Questions answered: {len(trans)}")
            with col_d2:
                if p_path.exists():
                    st.download_button(
                        label="📥 Download PDF",
                        data=get_pdf_bytes(str(p_path)),
                        file_name=p_path.name,
                        mime="application/pdf",
                        key=f"foot_pdf_{p_id}"
                    )
                if st.button("🗑️ Delete", key=f"foot_del_{p_id}"):
                    delete_interview(p_id)
                    st.rerun()
            st.divider()
