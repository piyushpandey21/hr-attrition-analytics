"""
generate_data.py
Generates a realistic synthetic HR dataset (1,400+ employee records).
Includes attrition patterns correlated with department, overtime, salary, and satisfaction.
Run this first.
"""

import pandas as pd
import numpy as np
import os

np.random.seed(42)
os.makedirs("data", exist_ok=True)
os.makedirs("outputs/charts", exist_ok=True)
os.makedirs("outputs/reports", exist_ok=True)
os.makedirs("sql", exist_ok=True)

N = 1470

DEPARTMENTS   = ["Sales", "Research & Development", "Human Resources", "Engineering", "Finance", "Marketing"]
JOB_ROLES = {
    "Sales":                  ["Sales Executive", "Sales Representative", "Manager"],
    "Research & Development": ["Research Scientist", "Lab Technician", "Manager"],
    "Human Resources":        ["HR Executive", "HR Manager", "Recruiter"],
    "Engineering":            ["Software Engineer", "Data Engineer", "Tech Lead"],
    "Finance":                ["Financial Analyst", "Accountant", "Finance Manager"],
    "Marketing":              ["Marketing Analyst", "Brand Manager", "Campaign Executive"],
}
EDUCATION_FIELDS = ["Life Sciences", "Medical", "Marketing", "Technical Degree", "Human Resources", "Other"]
BUSINESS_TRAVEL  = ["Non-Travel", "Travel_Rarely", "Travel_Frequently"]

dept       = np.random.choice(DEPARTMENTS, N, p=[0.30, 0.25, 0.10, 0.20, 0.08, 0.07])
job_role   = [np.random.choice(JOB_ROLES[d]) for d in dept]
age        = np.random.randint(22, 60, N)
gender     = np.random.choice(["Male", "Female"], N, p=[0.60, 0.40])
education  = np.random.randint(1, 6, N)
edu_field  = np.random.choice(EDUCATION_FIELDS, N)
marital    = np.random.choice(["Single", "Married", "Divorced"], N, p=[0.32, 0.46, 0.22])
travel     = np.random.choice(BUSINESS_TRAVEL, N, p=[0.19, 0.71, 0.10])

years_at_company    = np.random.randint(0, 35, N)
years_in_role       = np.minimum(np.random.randint(0, 20, N), years_at_company)
years_with_manager  = np.minimum(np.random.randint(0, 15, N), years_at_company)
total_working_years = years_at_company + np.random.randint(0, 10, N)
num_companies_worked = np.random.randint(0, 10, N)

monthly_income = np.array([
    int(np.random.normal(
        {"Sales": 5000, "Research & Development": 6500, "Human Resources": 4500,
         "Engineering": 7500, "Finance": 6000, "Marketing": 5500}[d], 1500
    )) for d in dept
]).clip(2000, 20000)

percent_salary_hike = np.random.randint(10, 26, N)
stock_option        = np.random.choice([0, 1, 2, 3], N, p=[0.48, 0.30, 0.14, 0.08])
overtime            = np.random.choice(["Yes", "No"], N, p=[0.28, 0.72])
performance_rating  = np.random.choice([3, 4], N, p=[0.84, 0.16])
training_times      = np.random.randint(0, 7, N)

job_satisfaction    = np.random.randint(1, 5, N)
env_satisfaction    = np.random.randint(1, 5, N)
relationship_sat    = np.random.randint(1, 5, N)
work_life_balance   = np.random.randint(1, 5, N)
job_involvement     = np.random.randint(1, 5, N)

distance_from_home  = np.random.randint(1, 30, N)

# Attrition probability — influenced by key factors
def compute_attrition_prob(i):
    p = 0.12  # base
    if overtime[i] == "Yes":           p += 0.15
    if dept[i] == "Sales":             p += 0.08
    if dept[i] == "Human Resources":   p += 0.06
    if job_satisfaction[i] <= 2:       p += 0.10
    if work_life_balance[i] == 1:      p += 0.08
    if monthly_income[i] < 3500:       p += 0.10
    if years_at_company[i] <= 2:       p += 0.07
    if travel[i] == "Travel_Frequently": p += 0.06
    if marital[i] == "Single":         p += 0.04
    if distance_from_home[i] > 20:     p += 0.04
    return min(p, 0.85)

attrition_prob = [compute_attrition_prob(i) for i in range(N)]
attrition = ["Yes" if np.random.random() < p else "No" for p in attrition_prob]

df = pd.DataFrame({
    "employee_id":           [f"EMP-{i:04d}" for i in range(1, N+1)],
    "age":                    age,
    "gender":                 gender,
    "marital_status":         marital,
    "department":             dept,
    "job_role":               job_role,
    "education":              education,
    "education_field":        edu_field,
    "business_travel":        travel,
    "distance_from_home":     distance_from_home,
    "monthly_income":         monthly_income,
    "percent_salary_hike":    percent_salary_hike,
    "stock_option_level":     stock_option,
    "overtime":               overtime,
    "performance_rating":     performance_rating,
    "training_times_last_year": training_times,
    "years_at_company":       years_at_company,
    "years_in_current_role":  years_in_role,
    "years_with_curr_manager": years_with_manager,
    "total_working_years":    total_working_years,
    "num_companies_worked":   num_companies_worked,
    "job_satisfaction":       job_satisfaction,
    "environment_satisfaction": env_satisfaction,
    "relationship_satisfaction": relationship_sat,
    "work_life_balance":      work_life_balance,
    "job_involvement":        job_involvement,
    "attrition":              attrition,
})

df.to_csv("data/hr_data.csv", index=False)
print(f"✅ Generated {len(df)} employee records → data/hr_data.csv")
print(f"   Attrition rate: {df['attrition'].value_counts(normalize=True)['Yes']*100:.1f}%")
print(f"   Departments: {df['department'].nunique()}")
