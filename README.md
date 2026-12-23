# ValueAI

Reproducible MLOps for joint forecasting of healthcare expenditure and patient-reported health-related quality of life using longitudinal Medical Expenditure Panel Survey (MEPS) data.

**Status:** M1 empirical feasibility completed — conditional GO for a research prototype. Baseline models were evaluated on a later cohort; no clinical or production validation yet.

## Research questions
- Can baseline-year demographics, health status, and healthcare utilization predict next-year expenditure?
- Can the same baseline variables predict next-year physical and mental health outcomes (VR-12), subject to verified variable availability and cohort eligibility?
- How reliable and calibrated are the forecasts across time and population subgroups?

## Data and limitations
- Source: [AHRQ MEPS](https://meps.ahrq.gov/mepsweb/), public-use longitudinal files and documentation.
- M1 cohorts: Panels 27 (2022–2023) and 28 (2023–2024). 17,164 records inspected; 7,418 eligible adults with paired VR-12 scores and expenditure data.
- Use baseline-year features only; prevent leakage across individuals and time.
- Expenditure represents payments, not provider economic cost. Observational predictions do not establish causality, intervention effectiveness or cost-effectiveness.
- US survey findings require local validation before applying them in Saudi Arabia. Research prototype, not a clinical decision tool.
- Keep raw data, credentials, and internal healthcare records out of Git repositories; retain download instructions, release versions and checksums.

## M1 results and reproduction

- [Feasibility report](reports/feasibility_summary.md)
- [Aggregate empirical metrics](reports/feasibility_metrics.json)
- [Dataset acquisition](src/download_meps.py) and [analysis pipeline](src/feasibility.py)

Run from the repository root:

```bash
python -m pip install -r requirements.txt
python src/download_meps.py
python src/feasibility.py
```

Raw MEPS records remain local. Review the data-use conditions in the report before downloading. Preliminary results are not clinical validation.

## Proposed milestones
1. Data acquisition, data quality audit and feasibility decision — M1 complete.
2. Reproducible cohort construction and leakage-safe temporal validation.
3. Baseline models and comparison with tree-based approaches.
4. Model evaluation, uncertainty, subgroup performance, experiment tracking.
5. Versioned pipeline, CI tests, model registry, dashboard and monitoring demonstration.

## Repository plan
- docs/ — feasibility, methodology and decisions
- data/ — source manifest and instructions only
- notebooks/ — exploratory analyses
- src/ — reusable pipelines and modeling
- tests/ — validation and unit tests
- configs/ — experiment settings
- reports/ — aggregate evaluation results

Model artifacts: [ValueAI models on Hugging Face](https://huggingface.co/Abdulmajeed1411/valueai-models) (private; currently no trained artifacts).

The linked M1 report contains empirical baseline findings; subsequent milestones remain proposed.
