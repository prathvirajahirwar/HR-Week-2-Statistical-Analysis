"""
Week 2 Task: Statistical Analysis & Trend Identification — HR Dataset (HRDataset_v14.csv)
========================================================================================
Reproducible Python analytical script computing:
1. Data Quality Audit & Schema Cleaning
2. Descriptive Statistics (Central Tendency, Dispersion, Skewness, Kurtosis, Tukey Outliers)
3. Visual Trend Identification (Histograms, Box Plots, Scatter Plots, Correlation Heatmap)
4. Inferential Statistics (Pearson/Spearman Correlations, Welch's t-Tests, One-Way ANOVA, Chi-Square)
5. Export of multi-sheet Excel summary workbook

Requirements:
    pip install pandas numpy scipy matplotlib seaborn openpyxl
"""

import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns

# ------------------------------------------------------------------------------
# 1. Load & Audit Dataset
# ------------------------------------------------------------------------------
DATA_PATH = "HRDataset_v14.csv"
df_raw = pd.read_csv(DATA_PATH)
print(f"Loaded {len(df_raw)} records across {df_raw.shape[1]} columns.")

df = df_raw.copy()

# Audit & clean trailing whitespace on categorical columns
for col in ["Department", "Sex", "Position", "EmploymentStatus", "PerformanceScore", "RecruitmentSource"]:
    df[col] = df[col].astype(str).str.strip()

# Standardize casing inconsistency in HispanicLatino ('no'/'yes' -> 'No'/'Yes')
df["HispanicLatino"] = df["HispanicLatino"].astype(str).str.strip().str.title()

# Parse dates and engineer Age & Tenure features (reference date: 2019-03-01)
ref_date = pd.Timestamp("2019-03-01")
df["DOB_dt"] = pd.to_datetime(df["DOB"], errors="coerce")
df["Hire_dt"] = pd.to_datetime(df["DateofHire"], errors="coerce")
df["Term_dt"] = pd.to_datetime(df["DateofTermination"], errors="coerce")
df["AgeAt2019"] = ((ref_date - df["DOB_dt"]).dt.days / 365.25).round(1)
df["TenureYears"] = (((df["Term_dt"].fillna(ref_date)) - df["Hire_dt"]).dt.days / 365.25).clip(lower=0).round(2)

# Flag structural anomalies
missing_mgr = df["ManagerID"].isna().sum()
print(f"Audit: {missing_mgr} missing ManagerID rows (Webster Butler).")
print(f"Audit: Cross-field EmpStatusID=1 & Termd=1 rows: {len(df[(df['EmpStatusID']==1) & (df['Termd']==1)])}")

# ------------------------------------------------------------------------------
# 2. Descriptive Statistics (Central Tendency, Variability & Shape)
# ------------------------------------------------------------------------------
numeric_cols = [
    "Salary", "EngagementSurvey", "EmpSatisfaction", "SpecialProjectsCount",
    "DaysLateLast30", "Absences", "PerfScoreID", "AgeAt2019", "TenureYears"
]

desc_rows = []
for col in numeric_cols:
    s = df[col].dropna()
    q1, med, q3 = s.quantile([0.25, 0.50, 0.75])
    iqr = q3 - q1
    lower_fence, upper_fence = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    outliers = ((s < lower_fence) | (s > upper_fence)).sum()
    desc_rows.append({
        "Metric": col,
        "Count": len(s),
        "Mean": round(s.mean(), 3),
        "Median": round(med, 3),
        "Mode": round(s.mode().iloc[0], 3),
        "StdDev": round(s.std(ddof=1), 3),
        "Variance": round(s.var(ddof=1), 3),
        "IQR": round(iqr, 3),
        "Min": round(s.min(), 3),
        "Max": round(s.max(), 3),
        "Skewness": round(stats.skew(s, bias=False), 3),
        "ExcessKurtosis": round(stats.kurtosis(s, bias=False), 3),
        "TukeyOutliers": int(outliers),
    })

desc_df = pd.DataFrame(desc_rows)
print("\n--- Descriptive Statistics ---")
print(desc_df.to_string(index=False))

# ------------------------------------------------------------------------------
# 3. Inferential Statistics & Hypothesis Testing (alpha = 0.05)
# ------------------------------------------------------------------------------
print("\n--- Correlation with Performance Score (PerfScoreID) ---")
corr_targets = ["DaysLateLast30", "EngagementSurvey", "EmpSatisfaction", "Salary", "Termd", "SpecialProjectsCount", "Absences"]
for col in corr_targets:
    r, p_r = stats.pearsonr(df["PerfScoreID"], df[col])
    rho, p_rho = stats.spearmanr(df["PerfScoreID"], df[col])
    print(f"{col:22s} | Pearson r = {r:+.4f} (p={p_r:.4g}) | Spearman rho = {rho:+.4f} (p={p_rho:.4g})")

# H1: Gender Pay Equity (Welch's Two-Sample t-Test)
male_sal = df.loc[df["Sex"] == "M", "Salary"]
female_sal = df.loc[df["Sex"] == "F", "Salary"]
t_gender, p_gender = stats.ttest_ind(male_sal, female_sal, equal_var=False)
print(f"\n[H1] Gender Pay Equity (Welch t): t = {t_gender:.3f}, p = {p_gender:.4f}")

# H2: Salary across Departments (One-Way ANOVA)
dept_groups = [grp["Salary"].values for _, grp in df.groupby("Department")]
f_dept, p_dept = stats.f_oneway(*dept_groups)
print(f"[H2] Salary by Department (ANOVA): F = {f_dept:.3f}, p = {p_dept:.4e}")

# H3: Engagement across Performance Tiers (One-Way ANOVA)
perf_eng_groups = [grp["EngagementSurvey"].values for _, grp in df.groupby("PerformanceScore")]
f_eng, p_eng = stats.f_oneway(*perf_eng_groups)
print(f"[H3] Engagement by Performance (ANOVA): F = {f_eng:.3f}, p = {p_eng:.4e}")

# H4: Days Late across Performance Tiers (One-Way ANOVA)
perf_late_groups = [grp["DaysLateLast30"].values for _, grp in df.groupby("PerformanceScore")]
f_late, p_late = stats.f_oneway(*perf_late_groups)
print(f"[H4] Days Late by Performance (ANOVA): F = {f_late:.3f}, p = {p_late:.4e}")

# H5: Attrition vs Major Recruitment Sources (Chi-Square Test of Independence)
source_counts = df["RecruitmentSource"].value_counts()
major_sources = source_counts[source_counts >= 10].index
ct_source = pd.crosstab(df.loc[df["RecruitmentSource"].isin(major_sources), "RecruitmentSource"], df["Termd"])
chi2_src, p_src, dof_src, _ = stats.chi2_contingency(ct_source)
print(f"[H5] Attrition vs Recruitment Source (Chi2): chi2 = {chi2_src:.3f}, df = {dof_src}, p = {p_src:.4e}")

# H6 & H7: Active vs Terminated Absences & Engagement (Welch t-Test)
t_abs, p_abs = stats.ttest_ind(df.loc[df["Termd"] == 0, "Absences"], df.loc[df["Termd"] == 1, "Absences"], equal_var=False)
t_eng, p_eng_t = stats.ttest_ind(df.loc[df["Termd"] == 0, "EngagementSurvey"], df.loc[df["Termd"] == 1, "EngagementSurvey"], equal_var=False)
print(f"[H6] Absences Active vs Terminated (Welch t): t = {t_abs:.3f}, p = {p_abs:.4f}")
print(f"[H7] Engagement Active vs Terminated (Welch t): t = {t_eng:.3f}, p = {p_eng_t:.4f}")

# ------------------------------------------------------------------------------
# 4. Visualizations (Saved as High-DPI Figures)
# ------------------------------------------------------------------------------
sns.set_theme(style="whitegrid")

# Fig 1: Salary Histogram
plt.figure(figsize=(9, 4.5))
sns.histplot(df["Salary"], bins=16, kde=True, color="#1D4ED8")
plt.axvline(df["Salary"].mean(), color="#DC2626", linestyle="--", label=f"Mean: ${df['Salary'].mean():,.0f}")
plt.axvline(df["Salary"].median(), color="#0F766E", linestyle="--", label=f"Median: ${df['Salary'].median():,.0f}")
plt.title("Annual Salary Distribution (N = 311)")
plt.xlabel("Annual Salary (USD)")
plt.ylabel("Employee Count")
plt.legend()
plt.tight_layout()
plt.savefig("fig1_salary_histogram.png", dpi=200)
plt.close()

# Fig 2: Salary by Department Box Plot
plt.figure(figsize=(10, 5))
order = df.groupby("Department")["Salary"].median().sort_values(ascending=False).index
sns.boxplot(data=df, x="Salary", y="Department", order=order, color="#DBEAFE")
plt.title("Annual Salary Distribution by Department")
plt.xlabel("Annual Salary (USD)")
plt.tight_layout()
plt.savefig("fig2_salary_by_dept_boxplot.png", dpi=200)
plt.close()

# Fig 3: Correlation Heatmap
corr_cols = ["Salary", "PerfScoreID", "EngagementSurvey", "EmpSatisfaction", "SpecialProjectsCount", "DaysLateLast30", "Absences", "Termd"]
plt.figure(figsize=(9, 7))
sns.heatmap(df[corr_cols].corr(), annot=True, fmt=".2f", cmap="RdBu_r", center=0, linewidths=0.5)
plt.title("Pearson Correlation Matrix Across Key HR Metrics")
plt.tight_layout()
plt.savefig("fig3_correlation_heatmap.png", dpi=200)
plt.close()

# Fig 4: Special Projects vs Salary Scatter Plot
plt.figure(figsize=(9, 5))
sns.regplot(data=df, x="SpecialProjectsCount", y="Salary", x_jitter=0.15, scatter_kws={"alpha": 0.65}, line_kws={"color": "#0F172A"})
plt.title("Special Projects Count vs. Annual Salary (OLS Regression)")
plt.tight_layout()
plt.savefig("fig4_projects_vs_salary_scatter.png", dpi=200)
plt.close()

# ------------------------------------------------------------------------------
# 5. Export Analyzed Summaries to Excel
# ------------------------------------------------------------------------------
with pd.ExcelWriter("HR_Week2_Statistical_Analysis_Outputs.xlsx", engine="openpyxl") as writer:
    desc_df.to_excel(writer, sheet_name="Descriptive_Stats", index=False)
    df[corr_cols].corr().to_excel(writer, sheet_name="Correlation_Matrix")
    df.groupby("Department").agg(
        Headcount=("EmpID", "count"),
        AttritionRate=("Termd", "mean"),
        MeanSalary=("Salary", "mean"),
        MedianSalary=("Salary", "median"),
        AvgEngagement=("EngagementSurvey", "mean"),
    ).to_excel(writer, sheet_name="Department_Summary")
    df.to_excel(writer, sheet_name="Cleaned_HR_Data", index=False)

print("\nAnalysis complete. Charts and Excel summary outputs saved successfully.")
