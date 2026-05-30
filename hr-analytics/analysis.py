"""
analysis.py
HR Analytics & Employee Attrition Insights
-------------------------------------------
Full EDA, hypothesis testing, SQL analysis, and visualisation
on 1,470 employee records.

Usage:
    python generate_data.py
    python analysis.py
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import sqlite3
import os
import warnings
from scipy import stats
warnings.filterwarnings("ignore")

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({"figure.dpi": 150, "font.family": "DejaVu Sans"})

ATTRITION_YES = "#E74C3C"
ATTRITION_NO  = "#2E86AB"
HIGHLIGHT     = "#F18F01"

os.makedirs("outputs/charts", exist_ok=True)
os.makedirs("outputs/reports", exist_ok=True)

# ── Load & Clean ──────────────────────────────────────────────
print("📂 Loading data...")
df = pd.read_csv("data/hr_data.csv")
print(f"   {len(df):,} employees | Attrition rate: {(df['attrition']=='Yes').mean()*100:.1f}%")

# Data cleaning
print("\n🧹 Data cleaning...")
print(f"   Nulls before: {df.isnull().sum().sum()}")
df = df.drop_duplicates()
print(f"   Duplicates removed: {df.duplicated().sum()}")

# Feature engineering
df["attrition_bin"]  = (df["attrition"] == "Yes").astype(int)
df["overtime_bin"]   = (df["overtime"] == "Yes").astype(int)
df["tenure_bucket"]  = pd.cut(df["years_at_company"],
                               bins=[-1,2,5,10,100],
                               labels=["0-2 yrs","3-5 yrs","6-10 yrs","10+ yrs"])
df["salary_band"]    = pd.cut(df["monthly_income"],
                               bins=[0,3000,6000,10000,25000],
                               labels=["Low (<3K)","Mid (3K-6K)","High (6K-10K)","Very High (>10K)"])
df["age_group"]      = pd.cut(df["age"],
                               bins=[17,25,35,45,55,99],
                               labels=["18-25","26-35","36-45","46-55","55+"])

# ── SQL Analysis ─────────────────────────────────────────────
print("\n🗄️  Loading into SQLite...")
conn = sqlite3.connect("outputs/hr.db")
df.to_sql("employees", conn, if_exists="replace", index=False)

def run_query(sql, label=""):
    result = pd.read_sql_query(sql, conn)
    if label:
        print(f"\n{'─'*50}\n📊 {label}\n{'─'*50}")
        print(result.to_string(index=False))
    return result

overall_attr = run_query("""
    SELECT attrition, COUNT(*) AS employees,
           ROUND(COUNT(*)*100.0/SUM(COUNT(*)) OVER(),1) AS pct
    FROM employees GROUP BY attrition
""", "Overall Attrition")

dept_attr = run_query("""
    SELECT department,
           COUNT(*) AS total,
           SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END) AS attrited,
           ROUND(SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END)*100.0/COUNT(*),1) AS attrition_pct
    FROM employees GROUP BY department ORDER BY attrition_pct DESC
""", "Attrition by Department")

overtime_attr = run_query("""
    SELECT overtime,
           COUNT(*) AS employees,
           ROUND(SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END)*100.0/COUNT(*),1) AS attrition_pct,
           ROUND(AVG(monthly_income),0) AS avg_income
    FROM employees GROUP BY overtime
""", "Overtime Impact")

satisfaction_compare = run_query("""
    SELECT attrition,
           ROUND(AVG(job_satisfaction),2)          AS job_sat,
           ROUND(AVG(environment_satisfaction),2)  AS env_sat,
           ROUND(AVG(work_life_balance),2)          AS wlb,
           ROUND(AVG(relationship_satisfaction),2) AS rel_sat,
           ROUND(AVG(job_involvement),2)            AS job_inv
    FROM employees GROUP BY attrition
""", "Satisfaction Scores: Attrited vs Retained")

# ── Hypothesis Testing ────────────────────────────────────────
print("\n\n🔬 HYPOTHESIS TESTING")
print("="*50)

# T-test: Income difference between attrited and retained
yes_income = df[df["attrition"]=="Yes"]["monthly_income"]
no_income  = df[df["attrition"]=="No"]["monthly_income"]
t_stat, p_val = stats.ttest_ind(yes_income, no_income)
print(f"\n📌 T-Test: Monthly Income vs Attrition")
print(f"   Avg income (Attrited)  : ₹{yes_income.mean():,.0f}")
print(f"   Avg income (Retained)  : ₹{no_income.mean():,.0f}")
print(f"   t-statistic: {t_stat:.3f} | p-value: {p_val:.4f}")
print(f"   Result: {'SIGNIFICANT ✅' if p_val < 0.05 else 'NOT SIGNIFICANT ❌'} (α=0.05)")

# Chi-square: Overtime vs Attrition
ct = pd.crosstab(df["overtime"], df["attrition"])
chi2, p_chi, dof, _ = stats.chi2_contingency(ct)
print(f"\n📌 Chi-Square Test: Overtime vs Attrition")
print(f"   χ² = {chi2:.3f} | p-value = {p_chi:.6f} | df = {dof}")
print(f"   Result: {'SIGNIFICANT ✅' if p_chi < 0.05 else 'NOT SIGNIFICANT ❌'} (α=0.05)")

# T-test: Job satisfaction
yes_sat = df[df["attrition"]=="Yes"]["job_satisfaction"]
no_sat  = df[df["attrition"]=="No"]["job_satisfaction"]
t2, p2  = stats.ttest_ind(yes_sat, no_sat)
print(f"\n📌 T-Test: Job Satisfaction vs Attrition")
print(f"   Avg satisfaction (Attrited) : {yes_sat.mean():.2f}")
print(f"   Avg satisfaction (Retained) : {no_sat.mean():.2f}")
print(f"   t-statistic: {t2:.3f} | p-value: {p2:.4f}")
print(f"   Result: {'SIGNIFICANT ✅' if p2 < 0.05 else 'NOT SIGNIFICANT ❌'} (α=0.05)")

# Chi-square: Work-life balance vs Attrition
ct2 = pd.crosstab(df["work_life_balance"], df["attrition"])
chi2b, p_chi2, dof2, _ = stats.chi2_contingency(ct2)
print(f"\n📌 Chi-Square Test: Work-Life Balance vs Attrition")
print(f"   χ² = {chi2b:.3f} | p-value = {p_chi2:.6f} | df = {dof2}")
print(f"   Result: {'SIGNIFICANT ✅' if p_chi2 < 0.05 else 'NOT SIGNIFICANT ❌'} (α=0.05)")

# ── CHART 1: Attrition Overview ───────────────────────────────
print("\n📈 Generating charts...")
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
colors = [ATTRITION_YES, ATTRITION_NO]
axes[0].pie(overall_attr["employees"], labels=overall_attr["attrition"],
            autopct="%1.1f%%", colors=colors, startangle=90,
            wedgeprops={"edgecolor":"white","linewidth":2})
axes[0].set_title("Overall Attrition Rate", fontweight="bold")

dept_sorted = dept_attr.sort_values("attrition_pct", ascending=True)
bars = axes[1].barh(dept_sorted["department"], dept_sorted["attrition_pct"], color=ATTRITION_YES)
axes[1].bar_label(bars, fmt="%.1f%%", padding=3)
axes[1].set_xlabel("Attrition %")
axes[1].set_title("Attrition Rate by Department", fontweight="bold")
axes[1].axvline(dept_attr["attrition_pct"].mean(), color="gray", linestyle="--", label="Average")
axes[1].legend()

plt.suptitle("HR Attrition Overview — 1,470 Employees", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig("outputs/charts/01_attrition_overview.png"); plt.close()

# ── CHART 2: Overtime Impact ──────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
ot_grp = df.groupby(["overtime","attrition"]).size().unstack().fillna(0)
ot_grp.plot(kind="bar", ax=axes[0], color=[ATTRITION_NO, ATTRITION_YES], width=0.5)
axes[0].set_title("Employee Count: Overtime vs Attrition", fontweight="bold")
axes[0].tick_params(axis="x", rotation=0); axes[0].set_xlabel("")

axes[1].bar(overtime_attr["overtime"], overtime_attr["attrition_pct"], color=[ATTRITION_NO, ATTRITION_YES])
axes[1].set_ylabel("Attrition %")
axes[1].set_title(f"Attrition % by Overtime\n(χ²={chi2:.1f}, p={p_chi:.4f})", fontweight="bold")
for i, (_, row) in enumerate(overtime_attr.iterrows()):
    axes[1].text(i, row["attrition_pct"]+0.5, f"{row['attrition_pct']}%", ha="center", fontweight="bold")

plt.suptitle("Overtime as Attrition Driver (Statistically Significant)", fontsize=12, fontweight="bold")
plt.tight_layout()
plt.savefig("outputs/charts/02_overtime_attrition.png"); plt.close()

# ── CHART 3: Satisfaction Heatmap ────────────────────────────
sat_cols = ["job_satisfaction","environment_satisfaction","work_life_balance",
            "relationship_satisfaction","job_involvement"]
sat_compare = df.groupby("attrition")[sat_cols].mean()
fig, ax = plt.subplots(figsize=(10, 4))
sns.heatmap(sat_compare, annot=True, fmt=".2f", cmap="RdYlGn", ax=ax,
            linewidths=0.5, vmin=1, vmax=4,
            xticklabels=["Job Sat.", "Env. Sat.", "WLB", "Rel. Sat.", "Job Inv."])
ax.set_title("Satisfaction Scores: Attrited vs Retained Employees", fontsize=13, fontweight="bold")
ax.set_ylabel("")
plt.tight_layout()
plt.savefig("outputs/charts/03_satisfaction_heatmap.png"); plt.close()

# ── CHART 4: Income Distribution ─────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
for label, color in [("Yes", ATTRITION_YES), ("No", ATTRITION_NO)]:
    axes[0].hist(df[df["attrition"]==label]["monthly_income"],
                 bins=30, alpha=0.6, label=f"Attrition={label}", color=color)
axes[0].set_xlabel("Monthly Income (₹)")
axes[0].set_ylabel("Count")
axes[0].set_title(f"Income Distribution\n(t={t_stat:.2f}, p={p_val:.4f})", fontweight="bold")
axes[0].legend()

salary_attr = df.groupby(["salary_band","attrition"]).size().unstack().fillna(0)
salary_attr_pct = salary_attr.div(salary_attr.sum(axis=1), axis=0) * 100
salary_attr_pct.plot(kind="bar", ax=axes[1], color=[ATTRITION_NO, ATTRITION_YES], stacked=True, width=0.6)
axes[1].set_title("Attrition % by Salary Band", fontweight="bold")
axes[1].set_ylabel("%"); axes[1].tick_params(axis="x", rotation=20)
axes[1].legend(["Retained","Attrited"])

plt.suptitle("Income & Salary Band Impact on Attrition", fontsize=12, fontweight="bold")
plt.tight_layout()
plt.savefig("outputs/charts/04_income_attrition.png"); plt.close()

# ── CHART 5: Age Group Analysis ──────────────────────────────
age_attr = df.groupby(["age_group","attrition"]).size().unstack().fillna(0)
age_attr["rate"] = age_attr["Yes"] / (age_attr["Yes"]+age_attr["No"]) * 100
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
age_attr[["Yes","No"]].plot(kind="bar", ax=axes[0],
                             color=[ATTRITION_YES, ATTRITION_NO], width=0.6)
axes[0].set_title("Employee Count by Age Group", fontweight="bold")
axes[0].tick_params(axis="x", rotation=0); axes[0].set_xlabel("")

axes[1].bar(age_attr.index, age_attr["rate"], color=HIGHLIGHT)
axes[1].set_ylabel("Attrition %")
axes[1].set_title("Attrition Rate by Age Group", fontweight="bold")
for i, (idx, row) in enumerate(age_attr.iterrows()):
    axes[1].text(i, row["rate"]+0.5, f"{row['rate']:.1f}%", ha="center")
plt.suptitle("Age Group & Attrition Patterns", fontsize=12, fontweight="bold")
plt.tight_layout()
plt.savefig("outputs/charts/05_age_attrition.png"); plt.close()

# ── CHART 6: Tenure vs Attrition ─────────────────────────────
tenure_attr = df.groupby(["tenure_bucket","attrition"]).size().unstack().fillna(0)
tenure_attr["rate"] = tenure_attr["Yes"]/(tenure_attr["Yes"]+tenure_attr["No"])*100
fig, ax = plt.subplots(figsize=(10, 5))
x = np.arange(len(tenure_attr))
width = 0.4
ax.bar(x - width/2, tenure_attr["No"], width, label="Retained", color=ATTRITION_NO)
ax.bar(x + width/2, tenure_attr["Yes"], width, label="Attrited", color=ATTRITION_YES)
ax2 = ax.twinx()
ax2.plot(x, tenure_attr["rate"], "o--", color="darkorange", linewidth=2, label="Attrition %")
ax2.set_ylabel("Attrition %", color="darkorange")
ax.set_xticks(x); ax.set_xticklabels(tenure_attr.index)
ax.set_xlabel("Tenure Bucket"); ax.set_ylabel("Employee Count")
ax.set_title("Attrition by Tenure (Early vs Experienced Employees)", fontsize=12, fontweight="bold")
ax.legend(loc="upper left"); ax2.legend(loc="upper right")
plt.tight_layout()
plt.savefig("outputs/charts/06_tenure_attrition.png"); plt.close()

# ── CHART 7: Correlation Heatmap ─────────────────────────────
num_cols = ["age","monthly_income","job_satisfaction","environment_satisfaction",
            "work_life_balance","years_at_company","overtime_bin","attrition_bin",
            "distance_from_home","job_involvement"]
fig, ax = plt.subplots(figsize=(11, 9))
corr = df[num_cols].corr()
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="coolwarm",
            ax=ax, linewidths=0.4, square=True,
            xticklabels=["Age","Income","Job Sat.","Env Sat.","WLB",
                         "Tenure","Overtime","Attrition","Distance","Job Inv."],
            yticklabels=["Age","Income","Job Sat.","Env Sat.","WLB",
                         "Tenure","Overtime","Attrition","Distance","Job Inv."])
ax.set_title("Correlation Heatmap — Attrition Predictors", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig("outputs/charts/07_correlation_heatmap.png"); plt.close()

# ── CHART 8: Multi-factor Risk (Scatter) ─────────────────────
fig, ax = plt.subplots(figsize=(10, 6))
colors_scatter = [ATTRITION_YES if a=="Yes" else ATTRITION_NO for a in df["attrition"]]
ax.scatter(df["years_at_company"], df["monthly_income"],
           c=colors_scatter, alpha=0.4, s=20)
ax.set_xlabel("Years at Company"); ax.set_ylabel("Monthly Income (₹)")
ax.set_title("Income vs Tenure — Attrition Risk Scatter\n(Red = Attrited, Blue = Retained)",
             fontsize=12, fontweight="bold")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))
from matplotlib.patches import Patch
legend_elements = [Patch(facecolor=ATTRITION_YES, label="Attrited"),
                   Patch(facecolor=ATTRITION_NO,  label="Retained")]
ax.legend(handles=legend_elements)
plt.tight_layout()
plt.savefig("outputs/charts/08_income_tenure_scatter.png"); plt.close()

# ── CHART 9: Business Travel Impact ──────────────────────────
travel_attr = df.groupby(["business_travel","attrition"]).size().unstack().fillna(0)
travel_attr["rate"] = travel_attr["Yes"]/(travel_attr["Yes"]+travel_attr["No"])*100
fig, ax = plt.subplots(figsize=(9, 4))
bars = ax.bar(travel_attr.index, travel_attr["rate"], color=[ATTRITION_NO, ATTRITION_YES, HIGHLIGHT])
ax.bar_label(bars, fmt="%.1f%%", padding=3)
ax.set_ylabel("Attrition %")
ax.set_title("Attrition Rate by Business Travel Frequency", fontsize=12, fontweight="bold")
plt.tight_layout()
plt.savefig("outputs/charts/09_travel_attrition.png"); plt.close()

# ── Excel Report ──────────────────────────────────────────────
print("\n📄 Generating Excel report...")
high_risk = df[
    (df["overtime"]=="Yes") &
    (df["job_satisfaction"]<=2) &
    (df["years_at_company"]<=3) &
    (df["monthly_income"]<4000)
][["employee_id","department","job_role","age","monthly_income",
   "overtime","years_at_company","job_satisfaction","work_life_balance","attrition"]]

with pd.ExcelWriter("outputs/reports/hr_analytics_report.xlsx", engine="openpyxl") as writer:
    df.to_excel(writer, sheet_name="Raw Data", index=False)
    dept_attr.to_excel(writer, sheet_name="Dept Attrition", index=False)
    overtime_attr.to_excel(writer, sheet_name="Overtime Impact", index=False)
    satisfaction_compare.to_excel(writer, sheet_name="Satisfaction Scores", index=False)
    high_risk.to_excel(writer, sheet_name="High Risk Employees", index=False)
    pd.DataFrame({
        "Test": ["T-Test: Income vs Attrition", "Chi-Square: Overtime vs Attrition",
                 "T-Test: Job Satisfaction vs Attrition", "Chi-Square: WLB vs Attrition"],
        "Statistic": [round(t_stat,3), round(chi2,3), round(t2,3), round(chi2b,3)],
        "P-Value": [round(p_val,4), round(p_chi,6), round(p2,4), round(p_chi2,4)],
        "Significant (α=0.05)": [p_val<0.05, p_chi<0.05, p2<0.05, p_chi2<0.05]
    }).to_excel(writer, sheet_name="Hypothesis Tests", index=False)

conn.close()
print("\n✅ Analysis complete!")
print("   📊 Charts  → outputs/charts/  (9 charts)")
print("   📄 Report  → outputs/reports/hr_analytics_report.xlsx")
print("   🗄️  DB      → outputs/hr.db")
print(f"\n   High-risk employees identified: {len(high_risk)}")
print("\n💡 Connect outputs/hr.db to Power BI for the multi-page attrition dashboard.")
