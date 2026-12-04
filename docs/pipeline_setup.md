
# Pipeline Setup

In this doc I am explaining how to run the full pipeline on Databricks. The notebooks from this repo are needed to run in a specific order because each step depends on the previous one. So let's go.

## What you need

- A Databricks workspace, free edition is sufficient, you just need to register.
- You need to download the source Excel and PDF files (see [data/README.md](../data/README.md)) and upload them to a Databricks Volume, which you can find from Catalog section in Databricks.
- An AQICN API token (free at aqicn.org) for the real-time air quality ingestion, set as the `AQICN_TOKEN` environment variable

## Running order

**Step 1: Ingestion (Bronze layer)**

To obtain our raw data you need to run first these notebooks:

1. [code/ingestion/structured_batch.ipynb](../code/ingestion/structured_batch.ipynb) reads the Excel files downloaded from stat.gov.kz
2. [code/ingestion/unstructured_batch.ipynb](../code/ingestion/unstructured_batch.ipynb) extracts text and tables from the PDF report
3. [code/ingestion/aqicn_realtime.ipynb](../code/ingestion/aqicn_realtime.ipynb) fetches live Air Quality Index for 20 cities
4. [code/ingestion/openmeteo_realtime.ipynb](../code/ingestion/openmeteo_realtime.ipynb) fetches weather data from Open-Meteo for the last 30 days
5. [code/ingestion/openmeteo_air_quality.ipynb](../code/ingestion/openmeteo_air_quality.ipynb) fetches historical PM2.5/PM10 and weather from 2023 to 2026 (4 years)

After ingestion complete inside of the Volume you will be able to see delta_lake, inside of which all of our data will be saved as Delta tables. Run [code/pipeline/bronze.ipynb](../code/pipeline/bronze.ipynb) to verify everything landed correctly.

**Step 2: Silver layer**

Run [code/pipeline/silver.ipynb](../code/pipeline/silver.ipynb). This cleans the Bronze data, deduplicates, translates column names, and writes Silver Delta tables.

**Step 3: Gold layer**

After that you need to run this notebook [code/pipeline/gold.ipynb](../code/pipeline/gold.ipynb), which builds the aggregated tables from Silver: daily AQI per city, city rankings, feature tables for ML, joined datasets.

**Step 4: ML model**

For Machine Learning model training run these notebooks:
1. [code/ml/train_pm25_model.ipynb](../code/ml/train_pm25_model.ipynb) trains the XGBoost model
2. [code/ml/predict_pm25.ipynb](../code/ml/predict_pm25.ipynb) generates predictions for all rows
3. [code/ml/explainability_pm25.ipynb](../code/ml/explainability_pm25.ipynb) computes SHAP values

**Step 5: Metadata and quality**

These can run in any order after Gold and ML are done:
- [code/pipeline/metadata.ipynb](../code/pipeline/metadata.ipynb) profiles all tables and builds the schema registry
- [code/pipeline/lineage.ipynb](../code/pipeline/lineage.ipynb) records all transformation steps
- [code/quality/expectations.ipynb](../code/quality/expectations.ipynb) runs the 32 Great Expectations checks
- [contracts/contracts.ipynb](../contracts/contracts.ipynb) generates the YAML data contracts

**Step 6: Export and dashboard**

- [code/api/export_data.ipynb](../code/api/export_data.ipynb) exports everything to Parquet for the API usage
- [code/dashboard/dashboard.ipynb](../code/dashboard/dashboard.ipynb) creates the interactive visualizations
- [code/analysis/pollution_insights.ipynb](../code/analysis/pollution_insights.ipynb) runs the analysis plots
- [code/analysis/pdf_cross_reference.ipynb](../code/analysis/pdf_cross_reference.ipynb) cross-references PDF report mentions with actual emissions data per region

## Tests

After the pipeline is done you can run the test notebooks from [test/](../test/):
- [test/test_pipeline.ipynb](../test/test_pipeline.ipynb) checks table existence, schemas, duplicates
- [test/test_contracts.ipynb](../test/test_contracts.ipynb) validates contracts against data
- [test/test_ingestion.ipynb](../test/test_ingestion.ipynb) tests each ingestion source
- [test/test_data_quality.ipynb](../test/test_data_quality.ipynb) runs quality expectations

## Examples

Also if you want, you can run the example notebooks:
- [example/01_quick_start.ipynb](../example/01_quick_start.ipynb) walks through the full Bronze to Gold flow
- [example/02_explore_data.ipynb](../example/02_explore_data.ipynb) shows how our data basically looks like
