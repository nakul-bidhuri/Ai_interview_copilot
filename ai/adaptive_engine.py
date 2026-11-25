import time
from typing import Dict, Any, List, Optional
from datetime import datetime


class SessionContext:
    """
    Manages the live state of an adaptive interview session, including
    turn-by-turn history, skill competency mapping, dynamic difficulty,
    and retry tracking.
    """

    def __init__(
        self,
        session_id: str,
        candidate_name: str,
        target_role: str,
        target_company: str = "",
        experience_level: str = "Fresher / College Student",
        grace_years: int = 0,
        persona: str = "Professional & Encouraging Tech Lead",
        interview_mode: str = "Mixed Interview",
        session_duration_mode: str = "Quick Practice (5 Questions)",
        starting_difficulty: str = "Beginner",
        resume_data: Optional[Dict[str, Any]] = None
    ):
        self.session_id = session_id
        self.candidate_name = candidate_name
        self.target_role = target_role
        self.target_company = target_company
        self.experience_level = experience_level
        self.grace_years = grace_years
        self.persona = persona
        self.interview_mode = interview_mode
        self.session_duration_mode = session_duration_mode
        self.current_difficulty = starting_difficulty  # Beginner, Intermediate, Advanced
        self.resume_data = resume_data or {}

        # Timing
        self.start_timestamp = time.time()
        self.last_interaction_timestamp = time.time()

        # Questions & History
        # Each item in questions is a dict:
        # {
        #   "id": int,
        #   "topic": str,
        #   "question": str,
        #   "type": str, # "Initial", "Follow-up", "Alternative", "Weakness Practice"
        #   "difficulty": str,
        #   "focus": str,
        #   "hint_for_candidate": str,
        #   "follow_up_to": Optional[int],
        #   "attempts": [
        #       {"attempt_number": 1, "answer": str, "timestamp": str, "coaching": dict}
        #   ],
        #   "status": str # "answering", "reviewed", "retrying", "completed"
        # }
        self.questions: List[Dict[str, Any]] = []
        self.current_q_index: int = 0

        # Skill & Competency Map (Topic -> Score 0-100)
        # Seeded with default core competencies + resume skills
        self.skill_map: Dict[str, float] = self._init_skill_map()
        self.topics_covered: List[str] = []
        self.weaknesses: List[str] = []
        self.strengths: List[str] = []

        # Session tracking
        self.new_question_count_for_current: int = 0
        self.max_new_questions_per_topic: int = 2
        self.total_retries: int = 0
        self.score_history: List[float] = []

    def _init_skill_map(self) -> Dict[str, float]:
        """Initializes baseline skill map based on target role and resume."""
        base_skills = {
            "Communication": 70.0,
            "Problem Solving": 70.0,
            "Technical Fundamentals": 70.0,
            "System Architecture": 65.0,
            "Behavioral (STAR)": 65.0
        }
        # Extract skills from resume
        extracted = self.resume_data.get("skills", [])
        for skill in extracted[:8]:
            if skill not in base_skills:
                base_skills[skill] = 70.0
        return base_skills

    def get_elapsed_seconds(self) -> int:
        """Returns elapsed interview duration in seconds."""
        return int(time.time() - self.start_timestamp)

    def get_elapsed_formatted(self) -> str:
        """Returns MM:SS formatted elapsed time."""
        secs = self.get_elapsed_seconds()
        mins = secs // 60
        rem_secs = secs % 60
        return f"{mins:02d}:{rem_secs:02d}"

    def get_target_question_count(self) -> Optional[int]:
        """Returns target question count if based on question count, else None."""
        if "Quick Practice" in self.session_duration_mode:
            return 5
        elif "15-minute" in self.session_duration_mode:
            return 8
        elif "30-minute" in self.session_duration_mode:
            return 14
        elif "45-minute" in self.session_duration_mode:
            return 20
        return None  # Unlimited Practice

    def is_time_or_count_reached(self) -> bool:
        """Determines if the session has reached its configured limit."""
        target_count = self.get_target_question_count()
        if target_count and len([q for q in self.questions if q.get("attempts")]) >= target_count:
            return True

        elapsed = self.get_elapsed_seconds()
        if "15-minute" in self.session_duration_mode and elapsed >= 15 * 60:
            return True
        elif "30-minute" in self.session_duration_mode and elapsed >= 30 * 60:
            return True
        elif "45-minute" in self.session_duration_mode and elapsed >= 45 * 60:
            return True

        return False

    def get_current_question(self) -> Optional[Dict[str, Any]]:
        """Returns the current active question object."""
        if 0 <= self.current_q_index < len(self.questions):
            return self.questions[self.current_q_index]
        return None

    def add_question(self, question_obj: Dict[str, Any]) -> None:
        """Adds a newly generated question to the session."""
        question_obj["attempts"] = []
        question_obj["status"] = "answering"
        self.questions.append(question_obj)
        self.current_q_index = len(self.questions) - 1
        self.new_question_count_for_current = 0
        topic = question_obj.get("topic", "General")
        if topic not in self.topics_covered:
            self.topics_covered.append(topic)

    def record_attempt(self, answer: str, coaching_result: Dict[str, Any]) -> None:
        """Records a candidate answer attempt and updates coaching data."""
        curr = self.get_current_question()
        if not curr:
            return

        attempts = curr.get("attempts", [])
        attempt_number = len(attempts) + 1
        attempt_entry = {
            "attempt_number": attempt_number,
            "answer": answer,
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "coaching": coaching_result
        }
        attempts.append(attempt_entry)
        curr["attempts"] = attempts
        curr["status"] = "reviewed"

        # Update Skill Map & Adaptive Difficulty
        score_10 = coaching_result.get("score", 7.0)
        score_100 = score_10 * 10.0
        self.score_history.append(score_10)

        topic = curr.get("topic", "General")
        self.update_skill_map(topic, score_100)

        # Update general competencies
        comm_score = coaching_result.get("communication_score", score_10) * 10.0
        self.update_skill_map("Communication", comm_score)

        if coaching_result.get("star_detected", False):
            self.update_skill_map("Behavioral (STAR)", min(100.0, self.skill_map.get("Behavioral (STAR)", 70.0) + 5.0))

        # Adjust difficulty based on recent performance
        self.adjust_difficulty(score_10)

        # Update Strengths and Weaknesses lists
        self._refresh_strengths_and_weaknesses()

    def update_skill_map(self, topic: str, score: float) -> None:
        """Smoothly updates skill score using exponential moving average."""
        if topic not in self.skill_map:
            self.skill_map[topic] = score
        else:
            # 60% new score, 40% historical
            self.skill_map[topic] = round(0.6 * score + 0.4 * self.skill_map[topic], 1)

    def adjust_difficulty(self, latest_score: float) -> None:
        """
        Dynamically adapts difficulty:
        - Consecutive strong answers (>= 8.0) increase difficulty.
        - Struggling answers (<= 5.0) temporarily simplify difficulty to coach fundamentals.
        """
        recent = self.score_history[-3:] if len(self.score_history) >= 3 else self.score_history

        if len(recent) >= 2 and all(s >= 8.0 for s in recent[-2:]):
            if self.current_difficulty == "Beginner":
                self.current_difficulty = "Intermediate"
            elif self.current_difficulty == "Intermediate":
                self.current_difficulty = "Advanced"

        elif latest_score <= 5.0:
            if self.current_difficulty == "Advanced":
                self.current_difficulty = "Intermediate"
            elif self.current_difficulty == "Intermediate":
                self.current_difficulty = "Beginner"

    def _refresh_strengths_and_weaknesses(self) -> None:
        """Categorizes skills into strengths and weak areas."""
        sorted_skills = sorted(self.skill_map.items(), key=lambda x: x[1])
        # Weakness: lowest scoring below 70
        self.weaknesses = [k for k, v in sorted_skills if v < 70.0][:3]
        # Strengths: highest scoring above 75
        self.strengths = [k for k, v in reversed(sorted_skills) if v >= 75.0][:3]

    def get_most_improved_attempt(self) -> Optional[Dict[str, Any]]:
        """Identifies any question where Attempt 2 improved significantly over Attempt 1."""
        best_diff = 0.0
        best_case = None

        for q in self.questions:
            attempts = q.get("attempts", [])
            if len(attempts) >= 2:
                score1 = attempts[0].get("coaching", {}).get("score", 0.0)
                score2 = attempts[-1].get("coaching", {}).get("score", 0.0)
                diff = score2 - score1
                if diff > best_diff:
                    best_diff = diff
                    best_case = {
                        "question": q.get("question", ""),
                        "topic": q.get("topic", ""),
                        "attempt_1": attempts[0].get("answer", ""),
                        "attempt_1_score": score1,
                        "attempt_2": attempts[-1].get("answer", ""),
                        "attempt_2_score": score2,
                        "improvement": round(diff, 1),
                        "comment": attempts[-1].get("coaching", {}).get("attempt_comparison", "Great improvement on clarity and structure!")
                    }
        return best_case

    def to_dict(self) -> Dict[str, Any]:
        """Serializes session context for database persistence."""
        return {
            "session_id": self.session_id,
            "candidate_name": self.candidate_name,
            "target_role": self.target_role,
            "target_company": self.target_company,
            "experience_level": self.experience_level,
            "grace_years": self.grace_years,
            "persona": self.persona,
            "interview_mode": self.interview_mode,
            "session_duration_mode": self.session_duration_mode,
            "current_difficulty": self.current_difficulty,
            "elapsed_seconds": self.get_elapsed_seconds(),
            "questions": self.questions,
            "skill_map": self.skill_map,
            "topics_covered": self.topics_covered,
            "weaknesses": self.weaknesses,
            "strengths": self.strengths,
            "total_retries": self.total_retries,
            "total_questions_answered": len([q for q in self.questions if q.get("attempts")])
        }
