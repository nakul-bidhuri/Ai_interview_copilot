import streamlit as st
import pandas as pd
from pathlib import Path
from database.database import get_dashboard_metrics, get_all_interviews
from utils.pdf_generator import get_pdf_bytes

st.set_page_config(
    page_title="Progress & Analytics | AI Interview Copilot Pro",
    page_icon="📊",
    layout="wide"
)

# Load CSS
css_file = Path("assets/style.css")
if css_file.exists():
    with open(css_file) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

st.markdown("<div class='main-title'>📊 Candidate Performance & Progress Tracking</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Monitor your genuine progress over time, competency development, and weak topic reinforcement.</div>", unsafe_allow_html=True)

# Fetch stats directly from SQLite database
metrics = get_dashboard_metrics()
interviews = get_all_interviews()

if metrics["total_interviews"] == 0:
    st.info("👋 You haven't completed any mock interviews yet. Head over to the Adaptive Interview Studio to take your first session!")
    if st.button("🚀 Start Your First Interview", type="primary"):
        st.switch_page("pages/Interview.py")
else:
    # 4 Primary Metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(
            f"""
            <div class="card">
              <h3>Interviews Completed</h3>
              <h1>{metrics['total_interviews']}</h1>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f"""
            <div class="card">
              <h3>Average Readiness</h3>
              <h1>{metrics['average_score']:.1f}</h1>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            f"""
            <div class="card">
              <h3>Recent Score</h3>
              <h1>{metrics['recent_score']:.1f}</h1>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col4:
        st.markdown(
            f"""
            <div class="card">
              <h3>Growth Trajectory</h3>
              <h1 style="font-size: 26px; color: #10b981; padding-top: 8px;">{metrics['readiness_trend']}</h1>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")
    
    # Secondary Growth Metrics Row
    m1, m2, m3 = st.columns(3)
    with m1:
        tech_diff = metrics.get("technical_improvement", 0.0)
        prefix = "+" if tech_diff > 0 else ""
        st.metric("Technical Knowledge Gain", f"{prefix}{tech_diff:.1f} pts", delta=f"{tech_diff:.1f}")
    with m2:
        comm_diff = metrics.get("communication_improvement", 0.0)
        prefix = "+" if comm_diff > 0 else ""
        st.metric("Communication Growth", f"{prefix}{comm_diff:.1f} pts", delta=f"{comm_diff:.1f}")
    with m3:
        st.metric("Official PDF Reports Landed", f"{metrics.get('total_reports', 0)}")

    st.write("")
    st.divider()

    # Build DataFrame for Charts
    data = []
    for it in interviews:
        sc = it.get("scores", {})
        data.append({
            "Date": it["created_at"],
            "Candidate": it["candidate_name"],
            "Role": it["target_role"],
            "Overall Score": it["overall_score"],
            "Technical": sc.get("technical_knowledge", sc.get("technical_depth", 8.0)),
            "Communication": sc.get("communication", sc.get("communication_clarity", 8.0)),
            "Problem Solving": sc.get("problem_solving", 8.0),
            "Structure": sc.get("answer_structure", sc.get("star_method_alignment", 7.5)),
            "Confidence": sc.get("confidence", sc.get("confidence_delivery", 8.0)),
        })

    df = pd.DataFrame(data)

    chart_col1, chart_col2 = st.columns(2, gap="large")

    with chart_col1:
        st.markdown("### 📈 Score Progression Over Time")
        chart_df = df.sort_values("Date")
        st.line_chart(chart_df.set_index("Date")[["Overall Score"]], color="#0072ff")

    with chart_col2:
        st.markdown("### 🎯 Latest Competency Balance")
        latest = df.iloc[0]
        cat_df = pd.DataFrame({
            "Competency": ["Technical", "Communication", "Problem Solving", "Structure", "Confidence"],
            "Score": [
                latest["Technical"],
                latest["Communication"],
                latest["Problem Solving"],
                latest["Structure"],
                latest["Confidence"]
            ]
        })
        st.bar_chart(cat_df.set_index("Competency"), color="#10b981")

    st.write("")

    # Topic Strengths vs Weaknesses
    c_str, c_weak = st.columns(2, gap="large")
    with c_str:
        st.markdown("### 💪 Consistently Strong Topics")
        strong_topics = metrics.get("strongest_topics", [])
        if strong_topics:
            for s in strong_topics:
                st.success(f"✔ **{s}**")
        else:
            st.info("Complete more sessions to establish strong topic patterns.")

    with c_weak:
        st.markdown("### ⚠️ Topics Needing Revision Across Sessions")
        weak_topics = metrics.get("weakest_topics", [])
        if weak_topics:
            for w in weak_topics:
                st.warning(f"⚡ **{w}**")
        else:
            st.info("No recurring weak topics flagged yet.")

    st.write("")
    st.markdown("### 🕒 Recent Interview History")

    for it in interviews[:5]:
        with st.expander(f"**{it['target_role']}** | {it['candidate_name']} ({it['created_at']}) — Score: **{it['overall_score']} / 10**"):
            c_det1, c_det2 = st.columns([2, 1])
            with c_det1:
                st.write(f"**Company Target:** {it['target_company'] or 'Tech Industry'}")
                st.write(f"**Grace Years Addressed:** {it['grace_years']} year(s)")
                st.write(f"**Interviewer Persona:** {it['interviewer_persona']}")
                strengths = it.get("feedback", {}).get("top_strengths", [])
                if strengths:
                    st.caption("Key Strengths: " + "; ".join(strengths[:2]))
            with c_det2:
                report_file = Path(it.get("report_path", ""))
                if report_file.exists():
                    st.download_button(
                        label="📥 Download PDF",
                        data=get_pdf_bytes(str(report_file)),
                        file_name=report_file.name,
                        mime="application/pdf",
                        key=f"dash_pdf_{it['id']}",
                        use_container_width=True
                    )
