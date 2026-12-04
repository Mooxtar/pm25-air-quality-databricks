# Contracts

In [contracts.ipynb](contracts.ipynb) I read the actual Delta table schemas from Databricks, detect types, compute column stats, and write the YAML contract files. The generated contracts are exported to [code/api/export/metadata/contracts/](../code/api/export/metadata/contracts/) and also served through the API at `/contracts/{name}`.

I created 7 data contracts:

- **air_quality** - daily city AQI table (9 columns, SLA: 24h freshness)
- **weather** - Silver weather table (12 columns, SLA: 2h freshness)
- **ml_features** - Gold ML feature table (13 columns, SLA: 24h freshness), old model
- **rankings** - city rankings by AQI (7 columns, SLA: 24h freshness)
- **predictions** - AQI predictions (11 columns, SLA: 6h freshness), previous model predictions
- **pm25_features** - PM2.5 feature table with 23 engineered columns (SLA: 24h freshness)
- **pm25_predictions** - PM2.5 predictions with quantile intervals (11 columns, SLA: 12h freshness)

![Contract page in the API](../code/screenshots/api_data_contract.png)
