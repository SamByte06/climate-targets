# Corporate Climate Targets - Streamlit app

## Run locally

1. Create and activate a Python virtual environment.
2. Install compatible dependencies: `pip install -r requirements.txt`.
3. Run `streamlit run app.py` from this directory.

The archive includes precomputed data in `data/`. Rebuilding those files requires the raw input CSVs expected by `prepare_data.py`; those raw inputs are not included in this app archive. Model results shown in the dashboard are precomputed notebook results; the app does not train models at launch.

## Pages

Overview, Company explorer, Model comparison, Do targets work?, Promise vs progress, and Data quality & limits.

## Data and interpretation

The full project target dataset contains 19,052 unique targets. The packaged app includes 191 due targets and 1,051 future targets with checkable Scope 1/2 outcomes. Emissions data include both company-reported values and Trucost estimates. The project analysis reports that about 29% of non-missing firm-year observations are company-reported. Differences in reporting coverage and source changes can affect observed emissions trends. Results are associations/predictions, not causal proof.

Target records retain their `target_id` and source URL fields. Consult those URLs for the original commitment records.

## Licence and attribution

The supplied project materials state **CC BY-NC, academic use only**. This note reflects the supplied README and is not a substitute for the underlying data providers' terms. Confirm provider-specific redistribution rights before sharing raw data. Cite the original project notebook and the relevant underlying dataset/provider documentation. Complete bibliographic metadata for all underlying sources was not present in the supplied archive.
