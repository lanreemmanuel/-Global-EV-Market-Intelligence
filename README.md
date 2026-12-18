# Global EV Market Intelligence
DAS7000 companion application. Uses the supplied annual country export and complete monthly World aggregates from the supplied Ember source CSV. The notebook remains unchanged. No fabricated data.

## Run locally (Windows PowerShell)
Extract the ZIP, open a terminal in the extracted EV_Streamlit folder, then run:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Open the local URL shown in the terminal. To deploy, upload all project files (including data and .streamlit) to a GitHub repository and select app.py in Streamlit Community Cloud.

## Methodology
Country totals cover reporting markets only. World aggregate is independent of country filters. Technology filters affect registration and penetration views; growth, mix and strategic scenarios remain EV-wide. Growth uses paired observations. Missing counts are not imputed. Historical coverage varies. Sensitivity scenarios compare largest-market exclusion, weighted/unweighted shares and prior-year thresholds; incomplete-year testing is unavailable in the annual export.

Source: https://ember-energy.org/data/monthly-ev-sales-data/
