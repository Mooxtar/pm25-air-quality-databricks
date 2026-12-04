
# Data Schemas

Schemas of all tables in the pipeline.

## Silver Layer

### silver/air_quality (20 rows, 25 columns)

Real-time AQI readings from 20 Kazakhstan cities.

| Column | Type | Description |
|--------|------|-------------|
| city | string | City name |
| lat | float | Latitude |
| lon | float | Longitude |
| aqi | int | Air quality index value |
| dominant_pollutant | string | Which pollutant is highest |
| station_name | string | Monitoring station |
| measurement_time | datetime | When the reading was taken |
| pm25_value | float | PM2.5 concentration |
| pm10_value | float | PM10 concentration |
| no2_value | float | Nitrogen dioxide |
| so2_value | float | Sulfur dioxide |
| co_value | float | Carbon monoxide |
| o3_value | float | Ozone |
| aqicn_t | float | Temperature from AQICN |
| aqicn_h | float | Humidity from AQICN |
| aqicn_p | float | Pressure from AQICN |
| aqicn_w | float | Wind from AQICN |
| _aqi_invalid | bool | True if AQI was outside 0-500 |
| _pm25_value_outlier | bool | PM2.5 outlier flag |
| _pm10_value_outlier | bool | PM10 outlier flag |
| _no2_value_outlier | bool | NO2 outlier flag |
| _so2_value_outlier | bool | SO2 outlier flag |
| _co_value_outlier | bool | CO outlier flag |
| _o3_value_outlier | bool | O3 outlier flag |
| _cleaned_at | string | Cleaning timestamp |

### silver/weather (337,032 rows, 19 columns)

Hourly weather data for 12 cities from Open-Meteo archive API. Biggest table in the pipeline.

| Column | Type | Description |
|--------|------|-------------|
| timestamp | datetime | Hour of observation |
| temperature_2m | float | Temperature in Celsius |
| relative_humidity_2m | int | Humidity percentage |
| wind_speed_10m | float | Wind speed m/s |
| wind_direction_10m | int | Wind direction degrees |
| surface_pressure | float | Pressure in hPa |
| precipitation | float | Precipitation in mm |
| cloud_cover | int | Cloud cover percentage |
| weather_code | int | WMO weather code |
| city | string | City name |
| latitude | float | Latitude |
| longitude | float | Longitude |
| _temperature_2m_invalid | bool | True if temperature outside valid range |
| _relative_humidity_2m_invalid | bool | True if humidity outside valid range |
| _surface_pressure_invalid | bool | True if pressure outside valid range |
| _wind_speed_10m_invalid | bool | True if wind speed outside valid range |
| _temperature_2m_outlier | bool | Temperature outlier flag |
| _wind_speed_10m_outlier | bool | Wind speed outlier flag |
| _cleaned_at | string | Cleaning timestamp |

### silver/costs (420 rows, 15 columns)

Environmental costs and emissions by region and year from stat.gov.kz Excel files.

| Column | Type | Description |
|--------|------|-------------|
| region | string | Kazakhstan region (in English) |
| year | int | Year |
| emissions_thousand_tons | float | Total emissions in thousand tons |
| total_costs_thousand_tenge | float | Total environmental costs |
| current_costs | float | Current costs |
| material_costs | float | Material costs |
| labor_costs | float | Labor costs |
| outsourced_costs | float | Outsourced costs |
| _emissions_thousand_tons_outlier | bool | Emissions outlier flag |
| _total_costs_thousand_tenge_outlier | bool | Total costs outlier flag |
| _current_costs_outlier | bool | Current costs outlier flag |
| _material_costs_outlier | bool | Material costs outlier flag |
| _labor_costs_outlier | bool | Labor costs outlier flag |
| _outsourced_costs_outlier | bool | Outsourced costs outlier flag |
| _cleaned_at | string | Cleaning timestamp |

### silver/pdf_insights (896 rows across 3 subtables)

Extracted content from the government PDF report.

Split into 3 subtables:

**pdf_insights/text** (178 rows, 5 columns)

| Column | Type | Description |
|--------|------|-------------|
| page_number | int | Page number in the PDF |
| text | string | Full text content of the page |
| char_count | int | Number of characters |
| word_count | int | Number of words |
| chapter | string | Which chapter the page belongs to |

**pdf_insights/tables** (710 rows, 5 columns)

| Column | Type | Description |
|--------|------|-------------|
| topic | string | Topic category of the table |
| indicator | string | What the row measures |
| year | float | Year of the data point |
| value | float | Numeric value |
| page_number | int | Which page the table was on |

**pdf_insights/statistics** (8 rows, 4 columns)

| Column | Type | Description |
|--------|------|-------------|
| type | string | Type of statistic (percentage, amount, etc) |
| match | string | The matched text from the PDF |
| value | float | Extracted numeric value |
| context | string | Surrounding text for context |

### silver/air_quality_historical (564,960 rows, 11 columns)

Historical hourly PM2.5 and PM10 data for 20 cities from the Open-Meteo Air Quality API. Covers 2023 to 2026. This is the main dataset for the ML model, it gets joined with weather in Gold to create pm25_features.

| Column | Type | Description |
|--------|------|-------------|
| city | string | City name |
| timestamp | datetime | Hour of measurement |
| pm25 | float | PM2.5 concentration |
| pm10 | float | PM10 concentration |
| _pm25_invalid | bool | True if PM2.5 outside 0-1000 |
| _pm10_invalid | bool | True if PM10 outside 0-2000 |
| _pm25_outlier | bool | Outlier flag |
| _pm10_outlier | bool | Outlier flag |
| _cleaned_at | string | Cleaning timestamp |

## Gold Layer

### gold/daily_city_aqi (20 rows, 10 columns)

Daily AQI summary per city.

| Column | Type | Description |
|--------|------|-------------|
| city | string | City name |
| date | datetime | Date |
| aqi_min | int | Minimum AQI that day |
| aqi_max | int | Maximum AQI that day |
| aqi_avg | float | Average AQI |
| aqi_median | float | Median AQI |
| pm25_avg | float | Average PM2.5 |
| readings_count | int | Number of readings |
| dominant_pollutant_mode | string | Most common dominant pollutant |
| _processed_at | string | Processing timestamp |

### gold/city_rankings (40 rows, 7 columns)

City rankings by AQI, weekly and monthly.

| Column | Type | Description |
|--------|------|-------------|
| city | string | City name |
| rank | int | Rank (1 = cleanest) |
| avg_aqi | float | Average AQI for the period |
| period_type | string | "weekly" or "monthly" |
| period_start | datetime | Start of the period |
| readings | int | Number of readings |
| _processed_at | string | Processing timestamp |

### gold/pm25_features (337,032 rows, 23 columns)

Feature table for the PM2.5 prediction model. Each row is one hour for one city.

| Column | Type | Description |
|--------|------|-------------|
| city | string | City name |
| timestamp | datetime | Hour |
| pm25 | float | Actual PM2.5 (target variable) |
| temperature_c | float | Temperature |
| humidity_pct | int | Humidity |
| wind_speed_ms | float | Wind speed |
| wind_direction_deg | int | Wind direction |
| pressure_hpa | float | Pressure |
| precipitation_mm | float | Precipitation |
| cloud_cover_pct | int | Cloud cover |
| wind_dir_sin | float | Sine of wind direction |
| wind_dir_cos | float | Cosine of wind direction |
| temp_humidity_interaction | float | Temperature * humidity |
| is_calm_wind | int | 1 if wind < 1 m/s |
| pressure_deviation | float | Distance from city mean pressure |
| hour_of_day | int | Hour (0-23) |
| day_of_week | int | Day of week (0-6) |
| month | int | Month (1-12) |
| is_winter | int | 1 if winter months |
| is_heating_season | int | 1 if heating season |
| hour_sin | float | Sine of hour |
| hour_cos | float | Cosine of hour |
| _processed_at | string | Processing timestamp |

### gold/pm25_predictions (337,032 rows, 11 columns)

XGBoost model predictions with confidence intervals.

| Column | Type | Description |
|--------|------|-------------|
| city | string | City name |
| timestamp | datetime | Hour |
| actual_pm25 | float | Real PM2.5 value |
| predicted_pm25 | float | Model prediction |
| predicted_q10 | float | 10th percentile prediction |
| predicted_q50 | float | 50th percentile (median) prediction |
| predicted_q90 | float | 90th percentile prediction |
| prediction_interval_width | float | q90 - q10, shows model confidence |
| residual | float | actual - predicted |
| _predicted_at | string | When prediction was made |
| _model_version | string | Model version ID |

### gold/ml_features (11 rows, 13 columns)

Joined real-time AQI and weather features. Small because only 11 rows matched on the exact same hour.

| Column | Type | Description |
|--------|------|-------------|
| city | string | City name |
| timestamp | datetime | Hour |
| aqi | int | Air quality index |
| pm25 | float | PM2.5 value |
| temperature_c | float | Temperature |
| humidity_pct | float | Humidity |
| wind_speed_ms | float | Wind speed |
| hour_of_day | int | Hour (0-23) |
| day_of_week | int | Day of week (0-6) |
| month | int | Month (1-12) |
| is_winter | bool | True if winter months |
| is_heating_season | bool | True if heating season |
| _processed_at | string | Processing timestamp |

### gold/weather_pollution_joined (11 rows, 18 columns)

Direct join of real-time AQI with weather. 

| Column | Type | Description |
|--------|------|-------------|
| city | string | City name |
| timestamp | datetime | Hour |
| aqi | int | AQI value |
| dominant_pollutant | string | Dominant pollutant |
| pm25_value | float | PM2.5 concentration |
| pm10_value | float | PM10 concentration |
| no2_value | float | Nitrogen dioxide |
| so2_value | float | Sulfur dioxide |
| co_value | float | Carbon monoxide |
| o3_value | float | Ozone |
| temperature_c | float | Temperature |
| humidity_pct | int | Humidity |
| wind_speed_ms | float | Wind speed |
| wind_direction_deg | int | Wind direction |
| pressure_hpa | float | Pressure |
| precipitation_mm | float | Precipitation |
| cloud_cover_pct | int | Cloud cover |
| _processed_at | string | Processing timestamp |

### gold/historical_emissions (420 rows, 9 columns)

Regional emissions and costs data from Excel files without outliers.

| Column | Type | Description |
|--------|------|-------------|
| region | string | Kazakhstan region |
| year | int | Year |
| emissions_thousand_tons | float | Emissions in thousand tons |
| total_costs_thousand_tenge | float | Total environmental costs |
| current_costs | float | Current costs |
| material_costs | float | Material costs |
| labor_costs | float | Labor costs |
| outsourced_costs | float | Outsourced costs |
| _processed_at | string | Processing timestamp |

### gold/region_profiles (21 rows, 8 columns)

Cross-reference of how often the PDF report mentions each region vs their actual emission levels.

| Column | Type | Description |
|--------|------|-------------|
| region | string | Region name |
| mention_count | int | How many times mentioned in the PDF |
| mention_rank | int | Rank by mention count |
| emissions_thousand_tons | float | Actual emissions |
| emission_rank | int | Rank by emissions |
| rank_difference | int | mention_rank - emission_rank |
| top_chapter | string | Which PDF chapter mentions this region most |
| _processed_at | string | Processing timestamp |

### gold/predictions (20 rows, 11 columns)

AQI predictions for the 20 cities from the real-time data.

| Column | Type | Description |
|--------|------|-------------|
| city | string | City name |
| timestamp | datetime | Time |
| current_aqi | int | Current AQI value |
| predicted_aqi | float | Predicted AQI |
| predicted_q10 | float | 10th percentile prediction |
| predicted_q50 | float | 50th percentile prediction |
| predicted_q90 | float | 90th percentile prediction |
| prediction_interval_width | float | q90 - q10 |
| residual | float | actual - predicted |
| _predicted_at | string | When predicted |
| _model_version | string | Model version |

### gold/pdf_insights (896 rows across 3 subtables)

Same as Silver pdf_insights but with a _processed_at timestamp added. 
