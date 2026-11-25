import tempfile
from io import BytesIO
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)

REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"


def generate_interview_pdf(
    session_id: str,
    candidate_name: str,
    target_role: str,
    target_company: str,
    experience_level: str,
    grace_years: int,
    overall_score: float,
    scores: Dict[str, Any],
    feedback: Dict[str, Any],
    transcript: List[Dict[str, Any]]
) -> str:
    """
    Generates a comprehensive executive candidate coaching report using ReportLab.
    Includes overall readiness score, core competencies, most improved answer,
    questions struggled with, concepts to revise, and next steps plan.
    Resilient to file permission constraints with seamless tempfile fallback.
    """
    clean_name = candidate_name.replace(' ', '_').replace('/', '_')
    pdf_filename = f"Interview_Report_{clean_name}_{session_id[:8]}.pdf"

    try:
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        pdf_path = REPORTS_DIR / pdf_filename
        # Test write capability
        with open(pdf_path, "wb") as test_f:
            pass
    except (PermissionError, OSError):
        temp_dir = Path(tempfile.gettempdir()) / "ai_interview_copilot_reports"
        temp_dir.mkdir(parents=True, exist_ok=True)
        pdf_path = temp_dir / pdf_filename

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    # Custom typography
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Heading1"],
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#0072ff"),
        spaceAfter=3
    )
    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        leading=13,
        textColor=colors.HexColor("#64748b"),
        spaceAfter=10
    )
    heading2_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=16,
        textColor=colors.HexColor("#0f172a"),
        spaceBefore=10,
        spaceAfter=4
    )
    body_style = ParagraphStyle(
        "BodyDark",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#1e293b")
    )
    bullet_style = ParagraphStyle(
        "BulletText",
        parent=styles["Normal"],
        fontSize=9,
        leading=12.5,
        textColor=colors.HexColor("#334155"),
        leftIndent=10
    )
    callout_style = ParagraphStyle(
        "CalloutText",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#0f172a"),
        backColor=colors.HexColor("#f8fafc"),
        borderPadding=6,
        spaceBefore=3,
        spaceAfter=5
    )

    story = []

    # 1. Header
    story.append(Paragraph("🎯 AI Interview Copilot Pro • Adaptive Coaching Report", title_style))
    story.append(Paragraph(f"Candidate Readiness & Competency Assessment | Generated {datetime.now().strftime('%B %d, %Y')}", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#0072ff"), spaceAfter=10))

    # 2. Metadata Box
    meta_data = [
        [
            Paragraph(f"<b>Candidate:</b> {candidate_name}", body_style),
            Paragraph(f"<b>Target Role:</b> {target_role}", body_style)
        ],
        [
            Paragraph(f"<b>Target Company:</b> {target_company or 'Tech Industry'}", body_style),
            Paragraph(f"<b>Experience:</b> {experience_level}", body_style)
        ],
        [
            Paragraph(f"<b>Grace / Gap Years:</b> {grace_years} year(s)", body_style),
            Paragraph(f"<b>Overall Readiness Score:</b> <b><font color='#0072ff' size='11'>{overall_score:.1f} / 10</font></b>", body_style)
        ]
    ]
    meta_table = Table(meta_data, colWidths=[270, 270])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ('BOX', (0, 0), (-1, -1), 0.75, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 10))

    # 3. Core Competency Breakdown Table
    story.append(Paragraph("📊 Core Competencies Evaluated", heading2_style))
    score_rows = [["Competency Category", "Score (/10)", "Assessment Focus"]]

    categories = [
        ("technical_knowledge", "Technical Knowledge", "Concepts, architecture, tradeoffs, syntax"),
        ("communication", "Communication Quality", "Articulation, conciseness, pacing"),
        ("answer_structure", "Answer Structure", "Top-down hierarchy, STAR alignment"),
        ("problem_solving", "Problem Solving & Logic", "Analytical deduction, handling edge cases"),
        ("confidence", "Confidence & Poise", "Calm delivery, ownership of answers"),
        ("resume_knowledge", "Resume & Project Mastery", "Deep explanation of projects and decisions"),
        ("behavioral_performance", "Behavioral Performance", "Teamwork, resilience, growth mindset")
    ]

    for key, label, desc in categories:
        val = scores.get(key, scores.get(f"{key}_depth", scores.get(f"{key}_clarity", 8.0)))
        score_rows.append([label, f"{float(val):.1f} / 10", desc])

    score_table = Table(score_rows, colWidths=[150, 90, 300])
    score_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0072ff")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ('ALIGN', (1, 0), (1, -1), 'CENTER'),
    ]))
    story.append(score_table)
    story.append(Spacer(1, 10))

    # 4. Most Improved Answer Spotlight
    most_imp = feedback.get("most_improved_answer")
    if most_imp and isinstance(most_imp, dict) and most_imp.get("question"):
        story.append(Paragraph("🌟 Most Improved Answer (Retry Growth)", heading2_style))
        story.append(Paragraph(f"<b>Topic:</b> {most_imp.get('topic', 'Key Question')}", body_style))
        story.append(Paragraph(f"<b>Question:</b> \"{most_imp.get('question', '')}\"", callout_style))
        story.append(Paragraph(f"<b>Improvement Analysis:</b> {most_imp.get('improvement_analysis', 'Showed significant progress.')}", body_style))
        story.append(Spacer(1, 8))

    # 5. Top Strengths & Weak Areas
    story.append(Paragraph("💪 Candidate Strengths", heading2_style))
    for s in feedback.get("top_strengths", ["Demonstrated foundational domain knowledge."]):
        story.append(Paragraph(f"• {s}", bullet_style))
    story.append(Spacer(1, 6))

    story.append(Paragraph("⚠️ Targeted Areas for Polish", heading2_style))
    for w in feedback.get("weak_areas", feedback.get("critical_areas_for_improvement", ["Practice quantifying results."])):
        story.append(Paragraph(f"• {w}", bullet_style))
    story.append(Spacer(1, 8))

    # 6. Questions Struggled With & How to Recover
    struggled = feedback.get("questions_struggled_with", [])
    if struggled:
        story.append(Paragraph("🧗 Questions Struggled With & Recovery Strategy", heading2_style))
        for item in struggled:
            if isinstance(item, dict):
                story.append(Paragraph(f"<b>{item.get('topic', 'Question')}:</b> {item.get('question', '')}", body_style))
                story.append(Paragraph(f"<i>Recovery Advice:</i> {item.get('reason', '')}", bullet_style))
        story.append(Spacer(1, 8))

    # 7. Grace Years / Gap Years Strategy
    if grace_years > 0 or "grace_years_coaching" in feedback:
        story.append(Paragraph("⏳ Grace & Gap Years Strategy Masterclass", heading2_style))
        gy_info = feedback.get("grace_years_coaching", {})
        if isinstance(gy_info, dict):
            power_stmt = gy_info.get("power_statement", "Frame this period around deliberate upskilling.")
            story.append(Paragraph(f"<b>Recommended Interview Script / Power Statement:</b>", body_style))
            story.append(Paragraph(f"<i>\"{power_stmt}\"</i>", callout_style))
        story.append(Spacer(1, 8))

    # 8. Concepts to Revise & Next Steps Plan
    revs = feedback.get("concepts_to_revise", [])
    if revs:
        story.append(Paragraph("📚 Key Concepts to Revise", heading2_style))
        for c in revs:
            story.append(Paragraph(f"• {c}", bullet_style))
        story.append(Spacer(1, 6))

    next_steps = feedback.get("personalized_next_interview_plan", feedback.get("actionable_next_steps", []))
    if next_steps:
        story.append(Paragraph("🚀 Personalized Action Plan for Next Interview", heading2_style))
        for step in next_steps:
            story.append(Paragraph(f"✔ {step}", bullet_style))

    doc.build(story)
    return str(pdf_path)


def get_pdf_bytes(pdf_path_str: str) -> bytes:
    """Reads PDF file into bytes for Streamlit download button."""
    with open(pdf_path_str, "rb") as f:
        return f.read()
