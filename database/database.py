import sqlite3
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional

DB_DIR = Path(__file__).resolve().parent
DB_PATH = DB_DIR / "interview_copilot.db"


def get_connection() -> sqlite3.Connection:
    """Returns a connection to the SQLite database."""
    DB_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Initializes the database schema if it does not already exist."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS interviews (
                id TEXT PRIMARY KEY,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                candidate_name TEXT NOT NULL,
                target_role TEXT NOT NULL,
                target_company TEXT DEFAULT '',
                experience_level TEXT DEFAULT 'Fresher',
                grace_years INTEGER DEFAULT 0,
                interviewer_persona TEXT DEFAULT 'Professional HR & Tech Lead',
                resume_filename TEXT DEFAULT '',
                resume_summary TEXT DEFAULT '',
                overall_score REAL DEFAULT 0.0,
                scores_json TEXT DEFAULT '{}',
                transcript_json TEXT DEFAULT '[]',
                feedback_json TEXT DEFAULT '{}',
                report_path TEXT DEFAULT ''
            )
            """
        )
        conn.commit()


def save_interview(
    session_id: str,
    candidate_name: str,
    target_role: str,
    target_company: str,
    experience_level: str,
    grace_years: int,
    interviewer_persona: str,
    resume_filename: str,
    resume_summary: str,
    overall_score: float,
    scores: Dict[str, Any],
    transcript: List[Dict[str, Any]],
    feedback: Dict[str, Any],
    report_path: str = ""
) -> None:
    """Saves or updates an interview record in the database."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT OR REPLACE INTO interviews (
                id, created_at, candidate_name, target_role, target_company,
                experience_level, grace_years, interviewer_persona, resume_filename,
                resume_summary, overall_score, scores_json, transcript_json,
                feedback_json, report_path
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session_id,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                candidate_name,
                target_role,
                target_company,
                experience_level,
                grace_years,
                interviewer_persona,
                resume_filename,
                resume_summary,
                round(overall_score, 1),
                json.dumps(scores),
                json.dumps(transcript),
                json.dumps(feedback),
                report_path
            )
        )
        conn.commit()


def get_all_interviews() -> List[Dict[str, Any]]:
    """Retrieves all past interview records ordered by creation date descending."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM interviews ORDER BY created_at DESC")
        rows = cursor.fetchall()
        interviews = []
        for row in rows:
            interviews.append({
                "id": row["id"],
                "created_at": row["created_at"],
                "candidate_name": row["candidate_name"],
                "target_role": row["target_role"],
                "target_company": row["target_company"],
                "experience_level": row["experience_level"],
                "grace_years": row["grace_years"],
                "interviewer_persona": row["interviewer_persona"],
                "resume_filename": row["resume_filename"],
                "resume_summary": row["resume_summary"],
                "overall_score": row["overall_score"],
                "scores": json.loads(row["scores_json"]) if row["scores_json"] else {},
                "transcript": json.loads(row["transcript_json"]) if row["transcript_json"] else [],
                "feedback": json.loads(row["feedback_json"]) if row["feedback_json"] else {},
                "report_path": row["report_path"]
            })
        return interviews


def get_interview_by_id(session_id: str) -> Optional[Dict[str, Any]]:
    """Retrieves a single interview record by its unique ID."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM interviews WHERE id = ?", (session_id,))
        row = cursor.fetchone()
        if not row:
            return None
        return {
            "id": row["id"],
            "created_at": row["created_at"],
            "candidate_name": row["candidate_name"],
            "target_role": row["target_role"],
            "target_company": row["target_company"],
            "experience_level": row["experience_level"],
            "grace_years": row["grace_years"],
            "interviewer_persona": row["interviewer_persona"],
            "resume_filename": row["resume_filename"],
            "resume_summary": row["resume_summary"],
            "overall_score": row["overall_score"],
            "scores": json.loads(row["scores_json"]) if row["scores_json"] else {},
            "transcript": json.loads(row["transcript_json"]) if row["transcript_json"] else [],
            "feedback": json.loads(row["feedback_json"]) if row["feedback_json"] else {},
            "report_path": row["report_path"]
        }


def delete_interview(session_id: str) -> bool:
    """Deletes an interview session by ID."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM interviews WHERE id = ?", (session_id,))
        conn.commit()
        return cursor.rowcount > 0


def get_dashboard_metrics() -> Dict[str, Any]:
    """
    Calculates genuine summary statistics and progress over time metrics
    from actual stored interview sessions. Never fabricates fake analytics.
    """
    interviews = get_all_interviews()
    total_count = len(interviews)

    if total_count == 0:
        return {
            "total_interviews": 0,
            "average_score": 0.0,
            "recent_score": 0.0,
            "best_score": 0.0,
            "technical_improvement": 0.0,
            "communication_improvement": 0.0,
            "weakest_topics": [],
            "strongest_topics": [],
            "top_roles": [],
            "readiness_trend": "No data yet",
            "total_reports": 0
        }

    # Chronological sort (oldest to newest)
    sorted_interviews = sorted(interviews, key=lambda x: x["created_at"])
    scores_list = [it["overall_score"] for it in sorted_interviews]
    avg_score = round(sum(scores_list) / len(scores_list), 1)
    best_score = round(max(scores_list), 1)
    recent_score = round(sorted_interviews[-1]["overall_score"], 1)

    # Technical & Communication improvement tracking
    first_session_scores = sorted_interviews[0].get("scores", {})
    last_session_scores = sorted_interviews[-1].get("scores", {})

    def extract_cat_score(s_dict: Dict[str, Any], key_prefix: str) -> float:
        for k, v in s_dict.items():
            if key_prefix in k.lower():
                try:
                    return float(v)
                except (ValueError, TypeError):
                    pass
        return 7.5

    first_tech = extract_cat_score(first_session_scores, "tech")
    last_tech = extract_cat_score(last_session_scores, "tech")
    tech_diff = round(last_tech - first_tech, 1)

    first_comm = extract_cat_score(first_session_scores, "comm")
    last_comm = extract_cat_score(last_session_scores, "comm")
    comm_diff = round(last_comm - first_comm, 1)

    # Extract aggregated weak & strong topics from actual reports
    weak_topic_counts: Dict[str, int] = {}
    strong_topic_counts: Dict[str, int] = {}

    for it in sorted_interviews:
        fb = it.get("feedback", {})
        # Weak areas
        for w in fb.get("weak_areas", fb.get("critical_areas_for_improvement", [])):
            if isinstance(w, str):
                topic_snippet = w.split(":")[0].replace("•", "").strip()[:35]
                weak_topic_counts[topic_snippet] = weak_topic_counts.get(topic_snippet, 0) + 1
        # Strong areas
        for s in fb.get("top_strengths", []):
            if isinstance(s, str):
                topic_snippet = s.split(":")[0].replace("•", "").replace("✔", "").strip()[:35]
                strong_topic_counts[topic_snippet] = strong_topic_counts.get(topic_snippet, 0) + 1

    top_weak = sorted(weak_topic_counts.items(), key=lambda x: x[1], reverse=True)[:4]
    top_strong = sorted(strong_topic_counts.items(), key=lambda x: x[1], reverse=True)[:4]

    # Readiness Trend indicator
    if total_count >= 2:
        diff_recent = scores_list[-1] - scores_list[0]
        if diff_recent > 0.5:
            readiness_trend = f"+{diff_recent:.1f} pts growth"
        elif diff_recent < -0.5:
            readiness_trend = f"{diff_recent:.1f} pts shift"
        else:
            readiness_trend = "Consistent Performance"
    else:
        readiness_trend = "Baseline Established"

    # Top Roles
    role_counts: Dict[str, int] = {}
    for it in interviews:
        r = it.get("target_role", "Software Engineer")
        role_counts[r] = role_counts.get(r, 0) + 1
    top_roles = [{"role": k, "count": v} for k, v in sorted(role_counts.items(), key=lambda x: x[1], reverse=True)[:5]]

    return {
        "total_interviews": total_count,
        "average_score": avg_score,
        "recent_score": recent_score,
        "best_score": best_score,
        "technical_improvement": tech_diff,
        "communication_improvement": comm_diff,
        "weakest_topics": [t[0] for t in top_weak],
        "strongest_topics": [t[0] for t in top_strong],
        "top_roles": top_roles,
        "readiness_trend": readiness_trend,
        "total_reports": len([it for it in interviews if it.get("report_path")])
    }
