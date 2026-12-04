# Kazakhstan Air Quality Pipeline on Databricks

End-to-end data pipeline on Databricks and Delta Lake that collects air quality and weather data for 20 cities in Kazakhstan, processes it through a Bronze / Silver / Gold medallion architecture, predicts PM2.5 from weather with XGBoost, and serves the results through a FastAPI REST API.

Built by **Mukhtar Rabayev** as a solo final project for the Data-Driven Cloud Applications course (DDCA 2026), Åbo Akademi University, EDISS programme.

**Stack:** Databricks (Free Edition), PySpark, Delta Lake, MLflow, XGBoost, SHAP, Great Expectations, FastAPI, Plotly, Folium, pdfplumber, structlog.

All notebooks keep their cell outputs, so you can read results, row counts and logs on GitHub without running anything.

## Highlights

- **5 data sources:** stat.gov.kz Excel files (156 sheets), a 178-page government PDF report, the AQICN real-time API, and the Open-Meteo weather and air quality APIs.
- **900K+ rows** from ingestion to Gold: Bronze (909K rows), Silver (903K rows, 8 tables), Gold (675K rows, 12+ tables).
- **PM2.5 model from weather only:** XGBoost with a time-based split, R² = 0.56, RMSE = 7.3 (36% better than a mean baseline). Quantile models give prediction intervals; SHAP shows wind speed, pressure, city, month and hour as the main drivers.
- **Data quality:** 32 Great Expectations rules and 8 integration tests, all passing; 7 YAML data contracts.
- **Lineage and metadata:** 14 tracked transformation steps, automated column profiling and a schema registry.
- **Data product:** FastAPI app serving every Gold and Silver table, contracts, quality report and ML metadata as JSON, with a chart homepage.
- **Finding:** the government PDF report's attention to regions has essentially no correlation with their actual emissions (Spearman r = -0.006).

```
5 Data Sources (Excel, PDF, 3 APIs)
       |
       v
BRONZE (909K rows) — raw data with ingestion metadata
       |
       v
SILVER (903K rows, 8 tables) — cleaned, deduped, standardized
       |
       v
GOLD (675K rows, 12+ tables) — aggregated, feature-engineered, ML-ready
       |
       v
ML MODEL — XGBoost PM2.5 predictor (R²=0.56, RMSE=7.3)
       |
       v
OUTPUTS — dashboards, REST API, data contracts, Parquet exports
```

![Data lineage](code/screenshots/lineage.png)

## Data sources

| Source | Type | What it gives | Notebook |
|---|---|---|---|
| stat.gov.kz Excel files | structured, batch | regional emissions and environmental costs, 2018 to 2024 (7 files, 6,881 rows) | [structured_batch](code/ingestion/structured_batch.ipynb) |
| Government PDF report | unstructured, batch | page text, 192 tables, 19 key statistics | [unstructured_batch](code/ingestion/unstructured_batch.ipynb) |
| AQICN API | real-time | live AQI and pollutants for 20 cities | [aqicn_realtime](code/ingestion/aqicn_realtime.ipynb) |
| Open-Meteo Weather API | automated batch | hourly weather, last 30 days | [openmeteo_realtime](code/ingestion/openmeteo_realtime.ipynb) |
| Open-Meteo Air Quality API | automated batch | 4 years of hourly PM2.5 / PM10 plus weather (~900K rows) | [openmeteo_air_quality](code/ingestion/openmeteo_air_quality.ipynb) |

The raw Excel and PDF files are not included in this repo. See [data/README.md](data/README.md) for where to download them.

## Pipeline

- **Bronze:** raw data with ingestion timestamp, source and batch id. [bronze.ipynb](code/pipeline/bronze.ipynb)
- **Silver:** Russian names translated to English, deduplication on natural keys, type enforcement, outlier flags (flagged, not dropped). [silver.ipynb](code/pipeline/silver.ipynb)
- **Gold:** daily AQI per city, city rankings, ML feature tables, weather and pollution joins, regional profiles. [gold.ipynb](code/pipeline/gold.ipynb)
- Large Delta tables are partitioned by city; summary aggregations are precomputed in Gold.
- [metadata.ipynb](code/pipeline/metadata.ipynb) profiles all 13 Silver and Gold tables; [lineage.ipynb](code/pipeline/lineage.ipynb) records each step with row counts in and out.

![Delta Lake folder structure](code/screenshots/delta_lake.png)

## Machine learning

[train_pm25_model.ipynb](code/ml/train_pm25_model.ipynb) trains on the `pm25_features` Gold table (337K rows, 20 engineered features, 12 cities) and compares a mean baseline, Ridge regression and XGBoost. Only weather features are used, since predicting a pollutant from other pollutants would be circular. The practical idea: given a weather forecast, estimate how polluted the air will be. [predict_pm25.ipynb](code/ml/predict_pm25.ipynb) adds quantile intervals and [explainability_pm25.ipynb](code/ml/explainability_pm25.ipynb) computes SHAP values.

![Actual vs Predicted PM2.5](code/screenshots/ml_scatter.png)

![SHAP feature importance](code/screenshots/shap.png)

## Dashboard and analysis

[dashboard.ipynb](code/dashboard/dashboard.ipynb) uses Plotly and Folium (GitHub can't render them, so screenshots below). [pollution_insights.ipynb](code/analysis/pollution_insights.ipynb) covers seasonal patterns and weather correlations, and [pdf_cross_reference.ipynb](code/analysis/pdf_cross_reference.ipynb) compares the PDF report with measured emissions.

![AQI map of Kazakhstan](code/screenshots/dashboard_map.png)

![Predicted vs Actual PM2.5 with intervals](code/screenshots/dashboard_mean_predicted_actual_predicted.png)

![Pollution insights](code/screenshots/pollution_insights.png)

## REST API

[app.py](code/api/app.py) serves the exported Parquet files in [code/api/export/](code/api/export/), so it runs locally without Databricks:

```bash
pip install fastapi uvicorn pandas pyarrow pyyaml
cd code/api && python app.py
```

Then open http://localhost:8000. Tables support `?city=Almaty` and `?limit=50&offset=100`. Details in [docs/api_usage.md](docs/api_usage.md).

![API homepage](code/screenshots/api1.png)

## Quality, contracts and tests

- [expectations.ipynb](code/quality/expectations.ipynb): 32 Great Expectations rules across Silver and Gold.
- [contracts.ipynb](contracts/contracts.ipynb): generates 7 YAML data contracts from real table schemas ([output](code/api/export/metadata/contracts/)).
- [test/](test/): integration, contract, ingestion and data quality tests.
- structlog JSON logging with ISO timestamps everywhere; API calls have retries.

## Running it yourself

Step-by-step order is in [docs/pipeline_setup.md](docs/pipeline_setup.md). You need a Databricks workspace (Free Edition works), the source files uploaded to a Volume, and your own free AQICN token set as the `AQICN_TOKEN` environment variable.

## Project Structure

```
README.md                         this file
code/
  README.md                       overview of all code folders
  ingestion/                      data ingestion from 5 sources
    structured_batch.ipynb          Excel files from stat.gov.kz
    unstructured_batch.ipynb        PDF report extraction
    aqicn_realtime.ipynb            live AQI from AQICN API
    openmeteo_realtime.ipynb        weather from Open-Meteo API
    openmeteo_air_quality.ipynb     historical PM2.5/PM10 + weather
  pipeline/                       medallion architecture
    bronze.ipynb                    verify Bronze layer
    silver.ipynb                    clean and transform to Silver
    gold.ipynb                      aggregate to Gold
    metadata.ipynb                  automated profiling and schema registry
    lineage.ipynb                   data lineage tracking
  ml/                             machine learning
    train_pm25_model.ipynb          XGBoost + Ridge + quantile models
    predict_pm25.ipynb              generate predictions with intervals
    explainability_pm25.ipynb       SHAP feature importance
  analysis/                       data analysis
    pollution_insights.ipynb        seasonal and city-level patterns
    pdf_cross_reference.ipynb       PDF mentions vs actual emissions
  quality/                        data quality
    expectations.ipynb              Great Expectations checks
    data_quality_report.ipynb       column completeness and distributions
  dashboard/                      visualization
    dashboard.ipynb                 interactive Plotly/Folium dashboards
  api/                            data export and REST API
    app.py                          FastAPI server with visual homepage
    export_data.ipynb               export Delta tables to Parquet
    export/                         exported data
  screenshots/                    screenshots of outputs and dashboards
contracts/                        data contracts
  contracts.ipynb                   generates YAML contracts from schemas
data/
  README.md                       description of data sources
  sample/                         (not included, see data/README.md)
  screenshots/                    screenshots of source data
docs/
  README.md                       documentation index
  pipeline_setup.md                 step-by-step running instructions
  data_schemas.md                   all table schemas with column types
  api_usage.md                      REST API setup and endpoint reference
test/
  README.md                       test documentation
  test_pipeline.ipynb               integration tests
  test_contracts.ipynb              contract validation
  test_ingestion.ipynb              source validation
  test_data_quality.ipynb           quality checks
example/
  README.md                       example folder documentation
  01_quick_start.ipynb              Bronze to Gold walkthrough
  02_explore_data.ipynb             data exploration
misc/
  README.md                       explanation of older approaches
  train_model.ipynb                 old AQI model (replaced)
  feature_engineering.ipynb         old feature table
  predict.ipynb                     old predictions
  explainability.ipynb              old SHAP analysis
.databricks/                      Databricks config (commit_outputs keeps notebook outputs in git)
```
