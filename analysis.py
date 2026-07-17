"""
analysis.py
-----------
HR Employee Engagement Survey Dashboard

Loads quarterly pulse-survey data, computes eNPS and engagement KPIs,
tracks trends over time, generates visualizations, runs a light-touch
sentiment tally on open-text comments, and writes an insights report —
mirroring an end-to-end People Analytics engagement-survey workflow.

Run:  python analysis.py
Outputs:
  charts/*.png                          → visualizations
  insights.md                           → written summary of findings
  reports/Engagement_Survey_Report.xlsx → exec-ready Excel summary
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

BASE = os.path.dirname(os.path.abspath(__file__))
CHARTS = os.path.join(BASE, "charts")
REPORTS = os.path.join(BASE, "reports")
os.makedirs(CHARTS, exist_ok=True)
os.makedirs(REPORTS, exist_ok=True)

sns.set_theme(style="whitegrid")

# ---------------------------------------------------------------- load ----
df = pd.read_csv(os.path.join(BASE, "data", "survey_responses.csv"))
QUARTER_ORDER = sorted(df["Quarter"].unique())
df["Quarter"] = pd.Categorical(df["Quarter"], categories=QUARTER_ORDER, ordered=True)

assert df.isnull().sum().sum() == 0, "Unexpected nulls in dataset"
print(f"Loaded {len(df)} survey responses | {df['EmployeeID'].nunique()} employees | {len(QUARTER_ORDER)} quarters")

# ---------------------------------------------------------------- eNPS ----
def compute_enps(sub):
    promoters = (sub["eNPS_Category"] == "Promoter").mean() * 100
    detractors = (sub["eNPS_Category"] == "Detractor").mean() * 100
    return promoters - detractors

overall_enps = compute_enps(df)
enps_by_quarter = df.groupby("Quarter", observed=True).apply(compute_enps, include_groups=False)

# --------------------------------------------------- 1. eNPS trend line ---
plt.figure(figsize=(7.5, 4.5))
plt.plot(enps_by_quarter.index.astype(str), enps_by_quarter.values, marker="o",
         color="#2f6690", linewidth=2.5)
for i, v in enumerate(enps_by_quarter.values):
    plt.text(i, v + 1.5, f"{v:.0f}", ha="center", fontsize=9)
plt.axhline(0, color="grey", linestyle="--", linewidth=1)
plt.ylabel("eNPS")
plt.title("Employee Net Promoter Score (eNPS) Trend", fontsize=13, weight="bold")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS, "01_enps_trend.png"), dpi=150)
plt.close()

# ------------------------------------------------ 2. engagement by dept ---
dept_eng = df.groupby("Department", observed=True)["EngagementScore"].mean().sort_values(ascending=False)
plt.figure(figsize=(8, 5))
bars = plt.bar(dept_eng.index, dept_eng.values, color="#2f6690")
for b in bars:
    plt.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.05, f"{b.get_height():.2f}", ha="center", fontsize=9)
plt.axhline(df["EngagementScore"].mean(), color="#d64550", linestyle="--",
            label=f"Company avg ({df['EngagementScore'].mean():.2f})")
plt.ylabel("Avg. Engagement Score (1-10)")
plt.title("Average Engagement Score by Department", fontsize=13, weight="bold")
plt.xticks(rotation=20, ha="right")
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(CHARTS, "02_engagement_by_department.png"), dpi=150)
plt.close()

# ------------------------------------------------- 3. driver comparison ---
drivers = ["ManagerSupport", "CareerGrowth", "WorkLifeBalance", "Recognition"]
driver_means = df[drivers].mean().sort_values()
plt.figure(figsize=(7, 4.5))
bars = plt.barh(driver_means.index, driver_means.values, color="#2f6690")
for b in bars:
    plt.text(b.get_width() + 0.05, b.get_y() + b.get_height() / 2, f"{b.get_width():.2f}", va="center", fontsize=9)
plt.xlabel("Average Score (1-10)")
plt.title("Engagement Drivers — Company Averages", fontsize=13, weight="bold")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS, "03_engagement_drivers.png"), dpi=150)
plt.close()

# --------------------------------------------- 4. eNPS category mix ------
mix = df["eNPS_Category"].value_counts(normalize=True).reindex(["Promoter", "Passive", "Detractor"]) * 100
plt.figure(figsize=(6, 5))
colors = ["#2f9e44", "#f2b705", "#d64550"]
plt.bar(mix.index, mix.values, color=colors)
for i, v in enumerate(mix.values):
    plt.text(i, v + 1, f"{v:.1f}%", ha="center")
plt.ylabel("% of Responses")
plt.title("Promoter / Passive / Detractor Mix (all quarters)", fontsize=13, weight="bold")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS, "04_enps_category_mix.png"), dpi=150)
plt.close()

# ---------------------------------------- 5. engagement vs tenure --------
tenure_bins = pd.cut(df["TenureYears"], bins=[-1, 1, 3, 5, 10, 25],
                      labels=["0-1", "2-3", "4-5", "6-10", "10+"])
tenure_eng = df.groupby(tenure_bins, observed=True)["EngagementScore"].mean()
plt.figure(figsize=(7, 4.5))
plt.plot(tenure_eng.index.astype(str), tenure_eng.values, marker="o", color="#2f6690", linewidth=2)
plt.fill_between(range(len(tenure_eng)), tenure_eng.values, alpha=0.15, color="#2f6690")
plt.ylabel("Avg. Engagement Score")
plt.xlabel("Tenure (Years)")
plt.title("Engagement Score by Tenure Band", fontsize=13, weight="bold")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS, "05_engagement_by_tenure.png"), dpi=150)
plt.close()

# ------------------------------------------ 6. comment sentiment split ---
sent_counts = df["CommentSentiment"].value_counts(normalize=True).reindex(["positive", "neutral", "negative"]) * 100
plt.figure(figsize=(6, 5))
plt.bar(sent_counts.index, sent_counts.values, color=["#2f9e44", "#868e96", "#d64550"])
for i, v in enumerate(sent_counts.values):
    plt.text(i, v + 1, f"{v:.1f}%", ha="center")
plt.ylabel("% of Open-Text Comments")
plt.title("Open-Text Comment Sentiment Breakdown", fontsize=13, weight="bold")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS, "06_comment_sentiment.png"), dpi=150)
plt.close()

print("Saved 6 charts to /charts")

# ------------------------------------------------------- insights.md ------
latest_q = QUARTER_ORDER[-1]
first_q = QUARTER_ORDER[0]
enps_change = enps_by_quarter.iloc[-1] - enps_by_quarter.iloc[0]
weakest_driver = driver_means.index[0]
strongest_dept = dept_eng.index[0]
weakest_dept = dept_eng.index[-1]

insights = f"""# HR Engagement Survey — Key Insights
*Auto-generated from `analysis.py` on {len(df)} survey responses ({df['EmployeeID'].nunique()} employees, {first_q} → {latest_q})*

## Headline metrics
- **Overall eNPS:** {overall_enps:.0f}  (Promoters − Detractors)
- **eNPS trend:** {enps_by_quarter.iloc[0]:.0f} in {first_q} → {enps_by_quarter.iloc[-1]:.0f} in {latest_q}
  ({'+' if enps_change >= 0 else ''}{enps_change:.0f} pts)
- **Company avg. engagement score:** {df['EngagementScore'].mean():.2f} / 10
- **Highest-engagement department:** {strongest_dept} ({dept_eng.iloc[0]:.2f})
- **Lowest-engagement department:** {weakest_dept} ({dept_eng.iloc[-1]:.2f})
- **Weakest driver company-wide:** {weakest_driver} ({driver_means.iloc[0]:.2f} / 10)
- **Promoter / Passive / Detractor mix:** {mix['Promoter']:.1f}% / {mix['Passive']:.1f}% / {mix['Detractor']:.1f}%
- **Negative open-text comments:** {sent_counts['negative']:.1f}% of all responses

## Recommendations for People Services
1. **Address {weakest_driver}** first — it's the lowest-scoring driver company-wide
   and a common root cause behind detractor responses.
2. **Run a focused listening session in {weakest_dept}** — its engagement score
   trails the company average and merits a manager/skip-level check-in.
3. **Watch the eNPS trend line** — {'improving' if enps_change > 0 else 'declining' if enps_change < 0 else 'flat'}
   momentum since {first_q} should inform whether current People initiatives are working.
4. **Triage negative open-text comments quarterly** — a lightweight sentiment tag
   on free-text responses surfaces themes (workload, recognition, growth) faster
   than waiting for the next full survey cycle.
"""

with open("reports/insights.md", "w", encoding="utf-8") as f:
    f.write(insights)
print("Wrote insights.md")

# --------------------------------------------------- Excel exec summary ---
summary_dept = df.groupby("Department", observed=True).agg(
    Responses=("SurveyID", "count"),
    AvgEngagementScore=("EngagementScore", lambda x: round(x.mean(), 2)),
    AvgManagerSupport=("ManagerSupport", lambda x: round(x.mean(), 2)),
    AvgCareerGrowth=("CareerGrowth", lambda x: round(x.mean(), 2)),
    AvgWorkLifeBalance=("WorkLifeBalance", lambda x: round(x.mean(), 2)),
    AvgRecognition=("Recognition", lambda x: round(x.mean(), 2)),
).reset_index().sort_values("AvgEngagementScore", ascending=False)

enps_trend_table = enps_by_quarter.reset_index()
enps_trend_table.columns = ["Quarter", "eNPS"]

with pd.ExcelWriter(os.path.join(REPORTS, "Engagement_Survey_Report.xlsx"), engine="openpyxl") as writer:
    enps_trend_table.to_excel(writer, sheet_name="eNPS Trend", index=False)
    summary_dept.to_excel(writer, sheet_name="Department Summary", index=False)
    df.to_excel(writer, sheet_name="Raw Survey Data", index=False)

print("Saved reports/Engagement_Survey_Report.xlsx")
print("\nDone. Open insights.md and the charts/ folder to review results.")
