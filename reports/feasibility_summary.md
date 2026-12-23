# ValueAI M1: empirical feasibility, 23 December 2026

Decision: conditional GO for retrospective population-level expenditure and VR-12 forecasting; NO-GO for clinical use, Saudi deployment or causal value/ROI estimation without further evidence.

## Data
AHRQ MEPS HC-252 (2022–23) and HC-257 (2023–24), official Stata files. See download script for exact SHA-256 fingerprints. The files have 8,292 and 8,872 rows, 2,648 and 2,837 variables, no duplicate person IDs within either file and no common person IDs across files. Raw files not included in this package. Public use is for statistical analysis; no reidentification or identifiable linkage.

## Cohorts
Complete five-round participants aged 18+ at year-one end: 6,353 and 6,901 (both annual spending observations valid). Joint cohort additionally requires both SAQ rounds, positive LSAQWT, and nonnegative VPCS2/VPCS4/VMCS2/VMCS4: 3,270 and 4,148. Negative codes excluded, not treated as scores or zero expenditure. No target imputation by the study; AHRQ supplied some imputed VR-12 scores. Joint cohort covers 51.5% and 60.1% of adult cohorts; included people were older and had higher baseline expenditures than excluded adults. Survivorship/response selection limits generalization. Weighted results use LSAQWT for joint and LONGWT for spending-only cohorts; full survey-design variance analysis not yet done.

## Findings
Adult year-two spending mean $9,589 (Panel 27), $11,059 (Panel 28); median $2,506 and $2,948; zero spending 14.1% and 13.4%; top 10% account for 60.9% and 60.7% of spending. On joint cohort, baseline-to-follow-up rank correlations for spending .677/.658, PCS .696/.729, MCS .587/.629. Same-calendar-2023 KS distances for spending, PCS and MCS across panels .025/.017/.031; questionnaire eligibility/completion differs. Not proof of equivalence, no CIs.
 
## Models
Train on Panel 27 only, retrospective later cohort Panel 28 test. Predict TOTEXPY2, VPCS4 and VMCS4 separately, using baseline-year demographics, conditions, utilization and round-2 scores. Preprocessing fit on train only. Ridge alpha=10 and fixed histogram gradient boosting compared with training mean and persistence. Cost predictions clipped at zero. No target year variables/weights as predictors. Unweighted model fits; unweighted and survey-weighted metrics. Round-2-focused health model sensitivity omits annual utilization and conditions but retains end-year age proxy. Panel 28 is a development holdout now; obtain a fresh future test before model selection/deployment. Data public releases lag observation; this is not a real-time backtest.

Joint Ridge spending MAE $9,784, RMSE $21,567, R2 .263, high cost ranking AUROC .840 / AP .478 (threshold $27,588 derived from training 90th percentile; test prevalence 10.8%). Persistence MAE $9,879, R2 .083. Ridge without VR-12 MAE $9,783 and R2 .262: negligible incremental cost prediction benefit. PCS Ridge MAE 4.68, R2 .637; MCS Ridge MAE 4.95, R2 .449. Persistence PCS 4.90 and MCS 5.30. Exploratory 5-point decline ranking AUROC .652 PCS and .626 MCS; not a validated clinically meaningful cutpoint. Adult cost-only Ridge MAE $9,401, R2 .220, high expenditure ranking AUROC .842. See aggregate JSON for all metrics, weighted sensitivity, age groups and distributions.

## Interpretation
High-cost risk stratification and health score forecasts are promising research targets; individual dollar predictions are too imprecise for budgeting, and predicting absolute health scores is easier than predicting deterioration. MEPS spending is expenditure/payment, not provider resource cost. No causal effects, QALYs, ICERs, treatment comparisons, savings or Saudi inference established. US sample, non-institutionalized population, survey lag, nominal USD, imputed scores, complete-case selection, <2-year follow-up, potential baseline feature availability timing, no full survey design confidence intervals/calibration/fairness audit. Separate forecasting heads are not a trained multi-task network. No trained model artifacts saved.

## Reproduction
From project root: install requirements, run python src/download_meps.py then python src/feasibility.py. Outputs aggregate JSON only. Never upload raw records or identifying data; data use restriction details at https://meps.ahrq.gov/mepsweb/data_stats/download_data/pufs/h252/h252doc.shtml and https://meps.ahrq.gov/data_stats/download_data/pufs/h257/h257doc.shtml.
