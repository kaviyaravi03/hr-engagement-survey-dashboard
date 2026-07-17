"""
generate_survey_data.py
------------------------
Generates a realistic, synthetic employee engagement survey dataset
(quarterly pulse survey style) for the HR Employee Engagement Survey
Dashboard project. No real employee data — for portfolio/demo use only.
"""

import numpy as np
import pandas as pd

np.random.seed(7)

N_EMPLOYEES = 450
QUARTERS = ["2025-Q3", "2025-Q4", "2026-Q1", "2026-Q2"]

departments = ["Sales", "R&D", "Human Resources", "Finance", "IT", "Operations"]
dept_weights = [0.26, 0.24, 0.09, 0.13, 0.16, 0.12]

comment_bank = {
    "positive": [
        "I feel supported by my manager.",
        "Great team culture and collaboration.",
        "Happy with the growth opportunities here.",
        "Leadership communicates clearly and often.",
        "Proud to work on meaningful projects.",
    ],
    "neutral": [
        "Things are okay, nothing stands out.",
        "Workload is manageable most weeks.",
        "No strong opinion either way this quarter.",
    ],
    "negative": [
        "Workload has been overwhelming lately.",
        "Not enough recognition for extra effort.",
        "Unclear career growth path in my role.",
        "Communication from leadership could improve.",
        "Feeling burnt out and under-supported.",
    ],
}

rows = []
survey_id = 1
for emp_id in range(1, N_EMPLOYEES + 1):
    dept = np.random.choice(departments, p=dept_weights)
    tenure_years = round(np.clip(np.random.exponential(3.5), 0, 20), 1)
    base_engagement = np.random.normal(7.0, 1.3)

    for q_index, quarter in enumerate(QUARTERS):
        # engagement drifts slightly over time per employee (simulate real trends)
        drift = np.random.normal(0, 0.4)
        engagement_score = float(np.clip(base_engagement + drift + q_index * 0.05, 1, 10))

        manager_support = int(np.clip(round(engagement_score + np.random.normal(0, 1)), 1, 10))
        career_growth = int(np.clip(round(engagement_score + np.random.normal(-0.5, 1.2)), 1, 10))
        work_life_balance = int(np.clip(round(engagement_score + np.random.normal(-0.3, 1.3)), 1, 10))
        recognition = int(np.clip(round(engagement_score + np.random.normal(-0.6, 1.2)), 1, 10))

        enps_bucket = (
            "Promoter" if engagement_score >= 8
            else "Passive" if engagement_score >= 6
            else "Detractor"
        )

        sentiment = (
            "positive" if engagement_score >= 7.5
            else "negative" if engagement_score <= 4.5
            else "neutral"
        )
        comment = np.random.choice(comment_bank[sentiment])

        rows.append({
            "SurveyID": survey_id,
            "EmployeeID": emp_id,
            "Quarter": quarter,
            "Department": dept,
            "TenureYears": tenure_years,
            "EngagementScore": round(engagement_score, 1),
            "ManagerSupport": manager_support,
            "CareerGrowth": career_growth,
            "WorkLifeBalance": work_life_balance,
            "Recognition": recognition,
            "eNPS_Category": enps_bucket,
            "OpenComment": comment,
            "CommentSentiment": sentiment,
        })
        survey_id += 1

df = pd.DataFrame(rows)
df.to_csv("/home/claude/projects/hr-engagement-survey-dashboard/data/survey_responses.csv", index=False)
print(f"Generated {len(df)} survey responses across {N_EMPLOYEES} employees x {len(QUARTERS)} quarters")
print(df["eNPS_Category"].value_counts(normalize=True).round(3))
