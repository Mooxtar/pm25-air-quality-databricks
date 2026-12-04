
## How to run local API

I created local API, which you can run by cloning the repo first because the API reads data from the export folder inside the project.

Then, install the dependencies:

```
pip install fastapi uvicorn pandas pyarrow pyyaml
```

Start the server:

```
cd code/api
python app.py
```

Open `http://localhost:8000` in your browser and you will see the homepage with charts and links to all the data.

## Endpoints

**Tables**

`/gold/{table_name}` and `/silver/{table_name}` return table data as JSON.

You can add these parameters:
- `limit` (default 100, max 10000) to control how many rows you get back
- `offset` (default 0) to skip rows, useful for going through large tables
- `city` to filter by city name

Examples:
- `http://localhost:8000/gold/daily_city_aqi` returns the first 100 rows
- `http://localhost:8000/gold/pm25_predictions?city=Almaty&limit=50` returns 50 predictions for Almaty
- `http://localhost:8000/silver/weather?limit=10&offset=500` skips first 500 rows and returns next 10

`/tables` returns a list of all available gold and silver tables.

**Data Contracts**

`/contracts/{name}` shows the contract as a styled HTML page with the schema table and Service Level Agreement info.

`/contracts/{name}/raw` returns the same contract as raw JSON.

Available contracts: air_quality, weather, ml_features, rankings, predictions, pm25_features, pm25_predictions.

**Metadata**

- `/metadata/quality_report` returns the data quality report 
- `/metadata/lineage` returns the 14 transformation steps with row counts
- `/metadata/training` returns ML model training metadata (metrics, params, data splits)
- `/metadata/shap` returns SHAP feature importance values for the PM2.5 model

## Available tables

Gold (12 tables):
- city_rankings, daily_city_aqi, historical_emissions, ml_features
- pdf_insights_statistics, pdf_insights_tables, pdf_insights_text
- pm25_features, pm25_predictions, predictions, region_profiles, weather_pollution_joined

Silver (3 tables):
- air_quality, costs, weather
