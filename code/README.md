# Code

I wrote all the main pipeline notebooks into this folder. Run all of the codes except api running code in Databricks, so you can see the results (tables, charts, logs) in the notebook outputs, github does not show some visualizations because of rendering, that is why I am putting here corresponding screenshots. Also I wrote brief markdowns inside the notebooks to explain what each cell does, so it will be easier to catch what I am doing.

The data is stored in Databricks Volumes as Delta Lake tables. Here is how the delta_lake volume looks after running the pipeline:

![Delta Lake structure](screenshots/delta_lake.png)

Each layer (bronze, silver, gold) has its own folder. Inside each table folder there are parquet part files and a _delta_log folder that tracks all changes:

![Gold tables](screenshots/gold.png)

![Inside a Gold table (city_rankings)](screenshots/gold_inside.png)

![Delta log files](screenshots/delta_log.png)

## Folders

**[ingestion/](ingestion/)** is where I pull all my data into Bronze.

- [structured_batch.ipynb](ingestion/structured_batch.ipynb) here I read 7 Excel files that I downloaded from stat.gov.kz. They are all in Russian so I had to translate column names and region names to English. Ended up with 156 sheets and 6,881 rows.
- [unstructured_batch.ipynb](ingestion/unstructured_batch.ipynb) here I take a 178-page government PDF report and extract text, tables, and key statistics from it using pdfplumber. I wanted to see what the government writes about pollution and compare it with actual data later.
- [aqicn_realtime.ipynb](ingestion/aqicn_realtime.ipynb) this one goes to the AQICN API and gets live AQI readings for 20 Kazakhstan cities with all pollutant values.
- [openmeteo_realtime.ipynb](ingestion/openmeteo_realtime.ipynb) fetches hourly weather data from Open-Meteo for the last 30 days (temperature, humidity, wind, pressure). 337K rows.
- [openmeteo_air_quality.ipynb](ingestion/openmeteo_air_quality.ipynb) this is the big one. It pulls 4 years of historical PM2.5/PM10 data (565K rows) and matching weather data from Open-Meteo. This is the main data that the ML model trains on.

**[pipeline/](pipeline/)** is where the medallion architecture lives.

- [bronze.ipynb](pipeline/bronze.ipynb) after running all ingestion notebooks, I run this to verify everything landed in Bronze correctly. It checks row counts and makes sure all 5 sources are there. 909K total rows.
- [silver.ipynb](pipeline/silver.ipynb) this is where the real cleaning happens. I take all the raw Bronze data and clean it up, deduplicate, validate ranges, flag outliers, and standardize column names.
- [gold.ipynb](pipeline/gold.ipynb) here I build the tables that are actually useful. Daily AQI per city, city rankings, the feature table for ML, joined weather and pollution data, and regional profiles.
- [metadata.ipynb](pipeline/metadata.ipynb) I go through all 13 tables in Silver and Gold and compute profiles for every column (nulls, unique values, min/max/mean). Saves everything as JSON and also builds a schema registry.
- [lineage.ipynb](pipeline/lineage.ipynb) here I track how every table connects to every other table. 14 transformation steps with input/output row counts.

Here is the lineage diagram showing how the data flows:

![Data lineage](screenshots/lineage.png)

**[ml/](ml/)** is the machine learning part.

- [train_pm25_model.ipynb](ml/train_pm25_model.ipynb) this is where I train the XGBoost model to predict PM2.5 from weather features. I used Optuna for hyperparameter tuning (50 trials) and TimeSeriesSplit for cross-validation so the model never sees future data during training. I also trained 3 quantile models to get prediction intervals. Got R²=0.56 and RMSE=7.3, which is better than the baseline of 11.5.
- [predict_pm25.ipynb](ml/predict_pm25.ipynb) after training I run predictions on all 337K rows and save them with the confidence intervals.
- [explainability_pm25.ipynb](ml/explainability_pm25.ipynb) here I use SHAP to understand which features actually matter. Wind speed, pressure, and city turned out to be the top ones.

![Actual vs Predicted scatter](screenshots/ml_scatter.png)

![Actual vs Predicted by city](screenshots/ml_bar.png)

![SHAP feature importance](screenshots/shap.png)

**[analysis/](analysis/)** is where I explore the data.

- [pollution_insights.ipynb](analysis/pollution_insights.ipynb) I looked at how PM2.5 changes by season, compared cities, and checked how weather correlates with pollution.
- [pdf_cross_reference.ipynb](analysis/pdf_cross_reference.ipynb) 
counts how often each region is mentioned in the PDF report and compares that with actual emission data. Turns out there is almost no correlation between what the government writes about and which regions actually pollute the most.

![Hourly PM2.5 by season](screenshots/pollution_insights.png)

![PDF cross-reference: mention rank vs emission rank](screenshots/unstructured_usage_pdf_cross_ref.png)

**[quality/](quality/)** is where I check that my data is actually correct.

- [expectations.ipynb](quality/expectations.ipynb) I set up 32 Great Expectations rules to check value ranges, null counts, and column existence across Silver and Gold tables. All 32 pass.
- [data_quality_report.ipynb](quality/data_quality_report.ipynb) here I check column completeness, how fresh the data is from Delta history, what the outlier flags look like, and the distributions of AQI, PM2.5, and temperature.

![Column completeness by table](screenshots/column_completeness.png)

**[dashboard/](dashboard/)** has the visualizations.

- [dashboard.ipynb](dashboard/dashboard.ipynb) I built interactive dashboards with Plotly and Folium. There is a map showing all 20 cities with AQI markers, bar charts for rankings, prediction plots, and more. They are interactive in Databricks but here are screenshots:

![AQI map of Kazakhstan](screenshots/dashboard_map.png)

![City rankings by AQI](screenshots/dashboard_city_by_aqi.png)

![Predicted vs Actual PM2.5 with intervals](screenshots/dashboard_mean_predicted_actual_predicted.png)

![Row counts by table](screenshots/dashboard_row_counts.png)

**[api/](api/)** is where I set up data export and the local API.

- [export_data.ipynb](api/export_data.ipynb) I export all Gold and Silver tables to Parquet files on the Databricks Volume.
- [app.py](api/app.py) I wrote a FastAPI app that serves all the data as JSON with a visual homepage. You can browse tables, see charts, and view data contracts right in the browser.
- [export/](api/export/) this is the exported data that I downloaded from Databricks after running export_data.ipynb. If you do not want to run the full pipeline on Databricks, you can just use this folder and run the API directly with `python api/app.py`. All the Gold tables, Silver tables, metadata, and contracts are already there.

![API homepage](screenshots/api1.png)

![API charts and predictions](screenshots/api2.png)

![API tables and contracts](screenshots/api3.png)

![Contract page](screenshots/api_data_contract.png)
