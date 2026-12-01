"""
Generate a SYNTHETIC (made-up) tutoring-session dataset.

Why: so the project runs end-to-end even before you have real data.
The numbers are simulated with plausible relationships built in, so the
analysis has something to find. Replace data/sample_sessions.csv with your
own sessions (same column names) to analyse real learning.

Run:  python src/generate_sample_data.py
"""
import numpy as np
import pandas as pd
from pathlib import Path

SEED = 42
N_STUDENTS = 40
SESSIONS_PER_STUDENT = 8

rng = np.random.default_rng(SEED)
subjects = ["Maths", "Science", "English", "Computer Science"]
rows = []

for sid in range(1, N_STUDENTS + 1):
    grade = int(rng.integers(6, 11))                  # Grades 6-10
    base_ability = rng.normal(55, 10)                 # hidden starting ability
    base_confidence = rng.normal(3.0, 0.8)            # hidden confidence level

    for s in range(1, SESSIONS_PER_STUDENT + 1):
        subject = rng.choice(subjects)
        difficulty = int(rng.integers(1, 6))          # 1 easy .. 5 hard
        style = rng.choice(["chunked", "whole"])      # how the concept was explained
        feedback = rng.choice(["immediate", "delayed"])

        confidence = float(np.clip(base_confidence + rng.normal(0, 0.6) + 0.08 * s, 1, 5))
        practice_min = float(np.clip(rng.normal(30, 12), 5, 70))
        practice_problems = int(np.clip(practice_min / 3 + rng.normal(0, 2), 1, 30))

        # Questions asked: more when confident
        q_rate = 0.4 + 1.1 * (confidence - 1) / 4 * 3 + rng.normal(0, 0.5)
        questions = int(np.clip(round(q_rate), 0, 10))

        # Mistakes and how many the student spotted themselves
        mistakes = int(np.clip(round(rng.normal(2 + difficulty * 0.8, 1.2)), 0, 12))
        p_spot = 0.78 if feedback == "immediate" else 0.50
        spotted = int(rng.binomial(mistakes, p_spot)) if mistakes > 0 else 0

        pre = float(np.clip(base_ability - 4 * (difficulty - 3) + rng.normal(0, 6), 5, 95))
        gain = (
            6
            + (5.5 if style == "chunked" else 0)
            + 5 * (1 - np.exp(-practice_min / 25))
            + 0.12 * practice_min
            + 2.0 * (spotted / mistakes if mistakes else 0.5)
            - 2.2 * (difficulty - 3)
            + rng.normal(0, 4)
        )
        post = float(np.clip(pre + gain, 0, 100))

        engagement = float(np.clip(
            4 + 0.9 * (confidence - 3) + (0.9 if style == "chunked" else 0)
            + 0.3 * questions - 0.3 * (difficulty - 3) + rng.normal(0, 0.9), 1, 10))

        rows.append(dict(
            student_id=f"S{sid:03d}", grade=grade, session_no=s,
            subject=subject, topic_difficulty=difficulty,
            explanation_style=style, feedback_type=feedback,
            confidence_before=round(confidence, 2),
            questions_asked=questions,
            practice_minutes=round(practice_min, 1),
            practice_problems=practice_problems,
            mistakes_made=mistakes, mistakes_self_identified=spotted,
            pre_quiz_score=round(pre, 1), post_quiz_score=round(post, 1),
            engagement_score=round(engagement, 1),
        ))

df = pd.DataFrame(rows)
out = Path(__file__).resolve().parent.parent / "data" / "sample_sessions.csv"
df.to_csv(out, index=False)
print(f"Saved {len(df)} synthetic sessions for {N_STUDENTS} students -> {out}")
