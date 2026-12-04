
# Data

Sample source files used by the pipeline. These are the raw files that get ingested into the Bronze layer.

The raw source files are **not included** in this public repo. Download them from the official sources below and upload them to a Databricks Volume (`/Volumes/workspace/default/sample_data`) before running the ingestion notebooks:

- Excel files: Bureau of National Statistics of Kazakhstan, https://stat.gov.kz (Environment section)
- PDF report: national report on environmental protection in Kazakhstan, 2018 to 2022 (English edition)

## Structured data (Excel files from stat.gov.kz)

I downloaded these from Kazakhstan's official statistics portal (stat.gov.kz). They have regional emissions data and environmental protection costs by year. In the pipeline this becomes `gold/historical_emissions` and I use the emission numbers per region to cross-reference with the PDF report. The Excel files are in Russian so the ingestion notebook translates everything to English.

![Example of the structured data (Excel)](screenshots/structured_example.png)

- `atmospheric_air_2023.xls` (72 sheets, atmospheric air data for 2023)
- `atmospheric_air_2024.xls` (51 sheets, atmospheric air data for 2024)
- `emissions_dynamic.xls` (1 sheet, historical emissions trends)
- `env_costs_2023.xlsx` (16 sheets, environmental protection costs 2023)
- `env_costs_2024.xlsx` (16 sheets, environmental protection costs 2024)
- `env_costs_by_region_2021_2023.xlsx` (3 sheets, regional cost breakdown)
- `env_current_costs_by_region_2023.xlsx` (3 sheets, current costs snapshot)

Total: 156 sheets, 6,881 rows after ingestion.

## Unstructured data (PDF report)

This is a 178-page government report on environmental protection in Kazakhstan (2018-2022). I wanted to extract what the government says about pollution in different regions and compare that with actual data. The ingestion notebook uses pdfplumber to pull out page text, tables, and key statistics like emission percentages and financial amounts. In the pipeline this data gets used in [pdf_cross_reference.ipynb](../code/analysis/pdf_cross_reference.ipynb) where I count how often each region is mentioned in the report and compare that ranking with actual emission rankings. Turns out there is almost no correlation (Spearman r = -0.006), meaning the report does not really focus on the most polluting regions.

![The PDF report cover page](screenshots/unstructured_example.png)

- `env_protection_2018_2022_en.pdf` (178 pages, 61K words, 192 tables extracted)

## API data (not stored here)

The three API sources pull fresh data each time the ingestion notebooks run, so there are no sample files for those. You can see how the API data looks like from the notebook outputs in [code/ingestion/](../code/ingestion/).

**AQICN API** gives real-time air quality index for 20 Kazakhstan cities with all pollutant values (PM2.5, PM10, NO2, SO2, CO, O3). I used this to build the city AQI rankings and the interactive map dashboard showing which cities have the worst air right now. This data goes into `gold/daily_city_aqi` and `gold/city_rankings`.

**Open-Meteo Air Quality API** gives 4 years of historical hourly PM2.5 and PM10 data for 20 cities (564,960 rows). This is the target variable for the ML model, the thing I tried to predict.

**Open-Meteo Archive API** (pulled in the same notebook as air quality) gives historical hourly weather data (temperature, humidity, wind speed, pressure, etc) for the same cities and time period (337,032 rows). This is what the ML model uses as features. The idea is that weather conditions drive pollution levels, so given the weather you can predict how polluted the air will be.
