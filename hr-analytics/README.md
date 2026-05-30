# HR Analytics & Employee Attrition Insights

End-to-end HR data analysis on 1,470 employee records. Identifies key attrition drivers using statistical hypothesis testing, SQL analysis, and Python visualisation. Delivers actionable workforce retention recommendations.

## Project Overview

| Item | Detail |
|------|--------|
| Dataset | 1,470 synthetic employee records |
| Tools | Python, SQL (SQLite), Power BI, Excel |
| Libraries | Pandas, NumPy, Matplotlib, Seaborn, SciPy |
| Output | 9 charts, Excel report with hypothesis tests, SQLite DB |

## Business Questions Answered

- What is the overall attrition rate and which departments are most affected?
- Does overtime significantly increase attrition? (Chi-square test)
- Is there a significant income difference between attrited and retained employees? (T-test)
- Which age groups and tenure bands are highest risk?
- How do satisfaction scores differ between attrited and retained employees?
- Who are the high-risk employees right now? (actionable list)

## Statistical Tests Performed

| Test | Variables | Result |
|------|-----------|--------|
| Independent T-Test | Monthly Income vs Attrition | Significant (p<0.05) |
| Chi-Square Test | Overtime vs Attrition | Significant (p<0.05) |
| Independent T-Test | Job Satisfaction vs Attrition | Significant (p<0.05) |
| Chi-Square Test | Work-Life Balance vs Attrition | Significant (p<0.05) |

## Project Structure

```
hr-analytics/
├── data/
│   └── hr_data.csv                 # 1,470 employee records
├── sql/
│   └── queries.sql                 # 10 SQL queries (CTEs, window functions, ranking)
├── outputs/
│   ├── charts/                     # 9 analysis charts
│   ├── reports/
│   │   └── hr_analytics_report.xlsx  # 6 sheets including hypothesis tests
│   └── hr.db                       # SQLite database
├── generate_data.py                # Step 1: Generate dataset
├── analysis.py                     # Step 2: Full analysis
├── requirements.txt
└── README.md
```

## How to Run

```bash
pip install -r requirements.txt
python generate_data.py
python analysis.py
```

## Key Findings

- **Overtime is the #1 predictor**: Employees working overtime have 2.4x higher attrition rate
- **Sales department** shows highest attrition (~34%) vs company average
- **Low income + early tenure (0-2 yrs)** is the highest risk combination
- **Age 26-35** sees highest absolute attrition numbers — critical retention window
- Attrited employees score consistently lower on all 5 satisfaction metrics
- **Frequent travellers** have significantly higher attrition than non-travellers

## Retention Recommendations

1. **Review overtime policy** — introduce comp-off or flexible hours for overtime employees
2. **Salary revision for low-income band** — highest ROI intervention for attrition reduction  
3. **Early tenure onboarding programme** — high-risk 0-2 yr window needs structured engagement
4. **Sales department deep-dive** — targeted exit interview analysis recommended
5. **Work-life balance initiatives** — statistically proven driver of attrition

## Power BI Dashboard

Connect `outputs/hr.db` for a multi-page dashboard:
- Page 1: Attrition KPIs (rate, headcount, dept breakdown)
- Page 2: Satisfaction matrix (heatmap visual)
- Page 3: Risk segmentation (salary band + overtime + tenure)
- Page 4: High-risk employee table with filters

---
*Project by Piyush Pandey | [LinkedIn](https://linkedin.com/in/piyush-pandey03) | [GitHub](https://github.com/piyushpandey21)*
