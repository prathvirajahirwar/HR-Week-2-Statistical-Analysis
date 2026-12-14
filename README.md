# HR Workforce Statistical Analysis & Trend Identification (Week 2)

## Overview
Comprehensive descriptive and inferential statistical analysis of `HRDataset_v14.csv` (**N = 311** employees, **36** attributes) conducted to identify workforce compensation patterns, performance drivers, recruitment channel retention disparities, and data quality anomalies.

## Repository Contents
- `HR_Week2_Statistical_Analysis_Report.docx` — Full formatted analytical report with embedded visualizations, statistical rationales, and HR recommendations.
- `HR_Week2_Statistical_Analysis_Outputs.xlsx` — Multi-sheet Excel workbook with cleaned data and raw statistical summary tables.
- `HR_Week2_Statistical_Analysis.ipynb` — Reproducible Jupyter Notebook with code, commentary, and outputs.
- `hr_statistical_analysis.py` — Standalone Python script for automated reproduction.
- `HRDataset_v14.csv` — Source HR dataset.

## Key Statistical Findings
- **Right-Skewed Salary Structure Driven by Technical & Executive Roles** (Mean $69,021 vs. Median $62,810): Salary exhibits strong positive skewness (3.31) and high kurtosis (15.45), with 29 upper Tukey outliers above $96,838. Department explains 49.3% of total salary variance (ANOVA F = 59.35, p < 0.0001).
- **Tardiness & Engagement Strongly Predict Performance Ratings** (Days Late r = -0.735 · Engagement r = +0.545): Performance scores show a strong negative correlation with DaysLateLast30 (r = -0.735, p < 0.0001) and a strong positive correlation with EngagementSurvey (r = +0.545, p < 0.0001) and EmpSatisfaction (r = +0.304, p < 0.0001). Annual Salary (r = +0.131) shows only a weak link to performance.
- **Extreme Turnover Disparity Across Recruitment Channels** (χ² = 40.15, p < 0.0001): Overall attrition is 33.4% (104/311), with 88 voluntary departures (84.6%). Diversity Job Fair (55.2% attrition) and Google Search (61.2%) experience severe attrition compared to Employee Referrals (16.1%).
- **No Aggregate Gender Pay Gap, Yet Voluntary Exits Dominate Production** (Gender Pay p = 0.3203 · Production Attrition 39.7%): Welch's t-test confirms no significant aggregate gender pay gap (Male $70,629 vs. Female $67,787, p = 0.3203). Meanwhile, 83 of 104 total exits come from Production, driven by "Another position" (20), "unhappy" (14), and "more money" (11).

## Hypothesis Test Summary (α = 0.05)
| Test | Method | Statistic | p-value | Effect Size | Decision |
| :--- | :--- | ---: | ---: | ---: | :--- |
| Gender Pay Equity (Male vs. Female Salary) | Welch t-Test | t = 1.00 | 0.3203 | Cohen's d = 0.113 | Fail to Reject H0 (p ≥ 0.05) |
| Compensation Variance Across Departments | One-Way ANOVA | F = 59.35 | < 0.0001 | Eta-Squared (η²) = 0.493 | Reject H0 (p < 0.05) |
| Engagement Survey Scores Across Performance Tiers | One-Way ANOVA | F = 69.16 | < 0.0001 | Eta-Squared (η²) = 0.403 | Reject H0 (p < 0.05) |
| Tardiness (Days Late Last 30) Across Performance Tiers | One-Way ANOVA | F = 608.59 | < 0.0001 | Eta-Squared (η²) = 0.856 | Reject H0 (p < 0.05) |
| Attrition Independence Across Major Recruitment Sources | Chi-Square Independence | χ² = 40.15 | < 0.0001 | Cramér's V = 0.361 | Reject H0 (p < 0.05) |
| Absenteeism Comparison: Active vs. Terminated Employees | Welch t-Test | t = -1.74 | 0.0834 | Cohen's d = -0.209 | Fail to Reject H0 (p ≥ 0.05) |
| Engagement Survey: Active vs. Terminated Employees | Welch t-Test | t = 0.30 | 0.7609 | Cohen's d = 0.037 | Fail to Reject H0 (p ≥ 0.05) |
| Attrition Independence Across Marital Status | Chi-Square Independence | χ² = 13.99 | 0.0073 | Cramér's V = 0.212 | Reject H0 (p < 0.05) |

## How to Run Locally
```bash
pip install pandas numpy scipy matplotlib seaborn openpyxl
python hr_statistical_analysis.py
```
