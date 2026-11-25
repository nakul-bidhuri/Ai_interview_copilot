import streamlit as st
from pathlib import Path
from database.database import get_dashboard_metrics, init_db

# Initialize database
init_db()

# Page configuration
st.set_page_config(
    page_title="AI Interview Copilot Pro | Adaptive AI Interview Coach",
    page_icon="🎯",
    layout="wide"
)

# Load CSS
def load_css():
    css_file = Path("assets/style.css")
    if css_file.exists():
        with open(css_file) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# Hero Section
st.markdown(
    """
    <div class="main-title">🎯 AI Interview Copilot Pro</div>
    <div class="subtitle">
      Your <b>Professional Adaptive AI Interview Coach</b> for Students, Graduates & Engineers.<br>
      Dynamic question paths, real-time coaching, <b>Walkie-Talkie voice interaction</b>, answer retries, and gap-year mastery.
    </div>
    """,
    unsafe_allow_html=True
)

# Dynamic Dashboard Cards from SQLite
metrics = get_dashboard_metrics()
tot_interviews = metrics.get("total_interviews", 0)
avg_score = metrics.get("average_score", 0.0)
recent_score = metrics.get("recent_score", 0.0)
trend = metrics.get("readiness_trend", "Ready to start")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(
        f"""
        <div class="card">
          <h3>Completed Interviews</h3>
          <h1>{tot_interviews}</h1>
        </div>
        """,
        unsafe_allow_html=True
    )

with col2:
    st.markdown(
        f"""
        <div class="card">
          <h3>Average Readiness</h3>
          <h1>{f'{avg_score:.1f}' if tot_interviews > 0 else '—'}</h1>
        </div>
        """,
        unsafe_allow_html=True
    )

with col3:
    st.markdown(
        f"""
        <div class="card">
          <h3>Most Recent Score</h3>
          <h1>{f'{recent_score:.1f}' if tot_interviews > 0 else '—'}</h1>
        </div>
        """,
        unsafe_allow_html=True
    )

with col4:
    st.markdown(
        f"""
        <div class="card">
          <h3>Progress Trajectory</h3>
          <h1 style="font-size: 24px; color: #10b981; padding-top: 8px;">{trend}</h1>
        </div>
        """,
        unsafe_allow_html=True
    )

st.write("")
st.write("")

# Call to Action Center
cta_col1, cta_col2, cta_col3 = st.columns([1, 2, 1])
with cta_col2:
    if st.button("🚀 Enter Adaptive Interview Studio Now", type="primary", use_container_width=True):
        st.switch_page("pages/Interview.py")

st.write("")
st.divider()

# Core Platform Capabilities Showcase
st.markdown("<h2 style='text-align: center; color: #f8fafc; margin-bottom: 25px;'>Why Train with an Adaptive Interview Coach?</h2>", unsafe_allow_html=True)

f1, f2, f3 = st.columns(3, gap="medium")

with f1:
    st.markdown(
        """
        <div class="feature-box">
          <div class="feature-icon">🧠</div>
          <div class="feature-title">Dynamic Adaptive Questioning</div>
          <div class="feature-desc">
            No rigid 5-question quizzes. The AI analyzes each answer, dynamically adjusts difficulty from 
            Beginner to Advanced, explores weak areas, and asks intelligent conversational follow-ups.
          </div>
        </div>
        """,
        unsafe_allow_html=True
    )

with f2:
    st.markdown(
        """
        <div class="feature-box">
          <div class="feature-icon">📻</div>
          <div class="feature-title">Walkie-Talkie Conversational Voice</div>
          <div class="feature-desc">
            Simulate real remote phone screenings. The AI interviewer speaks questions aloud (TTS), 
            and you push-to-talk to respond using live speech recognition (STT) with audio chirps!
          </div>
        </div>
        """,
        unsafe_allow_html=True
    )

with f3:
    st.markdown(
        """
        <div class="feature-box">
          <div class="feature-icon">🔁</div>
          <div class="feature-title">Real-Time Coaching & Answer Retries</div>
          <div class="feature-desc">
            Receive instant breakdown after every answer (what was good, what was missing, how to structure). 
            Use <b>Try Again</b> to re-answer and see your measured improvement!
          </div>
        </div>
        """,
        unsafe_allow_html=True
    )

f4, f5, f6 = st.columns(3, gap="medium")

with f4:
    st.markdown(
        """
        <div class="feature-box">
          <div class="feature-icon">🔄</div>
          <div class="feature-title">No-Penalty "New Question" Request</div>
          <div class="feature-desc">
            Stuck or unfamiliar with a specific question? Click <b>New Question</b> to pivot to an alternative 
            scenario testing the same competency without hurting your score.
          </div>
        </div>
        """,
        unsafe_allow_html=True
    )

with f5:
    st.markdown(
        """
        <div class="feature-box">
          <div class="feature-icon">⏳</div>
          <div class="feature-title">Grace Years & Gap Coaching</div>
          <div class="feature-desc">
            Had academic delays or a career gap? The platform coaches you on positive framing, 
            disciplined upskilling narratives, and provides personalized "Power Statements".
          </div>
        </div>
        """,
        unsafe_allow_html=True
    )

with f6:
    st.markdown(
        """
        <div class="feature-box">
          <div class="feature-icon">📊</div>
          <div class="feature-title">Executive PDF Reports & Skill Maps</div>
          <div class="feature-desc">
            Download a professional PDF performance report complete with core competency radar charts, 
            most improved answer spotlights, concepts to revise, and next steps.
          </div>
        </div>
        """,
        unsafe_allow_html=True
    )

st.write("")
st.divider()

# Quick Navigation Footer
st.markdown("### 🧭 Quick Navigation")
nav1, nav2, nav3 = st.columns(3)
with nav1:
    if st.button("📊 View Progress & Skill Tracking", use_container_width=True):
        st.switch_page("pages/Dashboard.py")
with nav2:
    if st.button("📜 Browse Past Transcripts & History", use_container_width=True):
        st.switch_page("pages/History.py")
with nav3:
    if st.button("⚙️ Open Settings & AI Keys", use_container_width=True):
        st.switch_page("pages/Settings.py")
