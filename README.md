# HR Employee Engagement Survey Dashboard

A People Analytics project that turns quarterly employee pulse-survey data into
eNPS tracking, engagement KPIs, and actionable recommendations — the type of
analysis a People Data Analyst delivers to HR/People Services leadership.

## What it does

- Loads and validates quarterly pulse-survey data (450 employees × 4 quarters)
- Calculates **eNPS** (Employee Net Promoter Score) and tracks it over time
- Breaks down engagement by **department**, **tenure**, and **driver**
  (manager support, career growth, work-life balance, recognition)
- Tags open-text comments by sentiment (positive / neutral / negative)
- Auto-generates a written insights report with recommendations
- Exports an executive-ready Excel workbook (eNPS trend, department summary, raw data)

## Tech stack

Python · Pandas · Matplotlib · Seaborn · openpyxl

## Project structure

```
hr-engagement-survey-dashboard/
├── data/
│   ├── generate_survey_data.py   # creates the synthetic survey dataset
│   └── survey_responses.csv      # generated dataset (1,800 rows)
├── charts/                       # 6 auto-generated visualizations
├── reports/
│   └── Engagement_Survey_Report.xlsx
├── analysis.py                   # main analysis + chart + report script
├── insights.md                   # auto-generated written findings
├── requirements.txt
└── README.md
```

## How to run

```bash
git clone https://github.com/<kaviyaravi03>/hr-engagement-survey-dashboard.git
cd hr-engagement-survey-dashboard
pip install -r requirements.txt

python data/generate_survey_data.py   # (optional) regenerate the dataset
python analysis.py                    # runs the full analysis
```

Outputs land in `charts/`, `reports/`, and `insights.md`.

## Key findings (from the sample dataset)

- Overall eNPS of **+4**, improving from flat to **+9** over the four quarters tracked
- **Recognition** is the weakest engagement driver company-wide
- **Operations** trails all other departments in average engagement score
- Engagement dips are visible among both very new and long-tenured employees

Full write-up in [`insights.md`](insights.md).

## Sample visualization

![eNPS Trend](charts/01_enps_trend.png)

## Note on the data

This project uses a **synthetically generated dataset** (via `generate_survey_data.py`)
built to reflect realistic HR survey patterns. No real employee data is used — the
scripts and analytical approach are what's meant to be evaluated, and can be pointed
at any real (properly access-controlled) survey export using the same schema.

## Author

Kaviya Ravi — [LinkedIn](https://linkedin.com/in/kaviya) · [GitHub](https://github.com/kaviyaravi03)
