These are my earlier attempts before I got to the final pipeline. I kept them here to show how my approach changed.

At first I was trying to predict AQI (the air quality index) using pollutant values as features. The problem was that AQI is literally calculated from those pollutant values, so the model was basically just reverse-engineering the formula. That's circular logic and not useful.

After realizing that, I switched to predicting PM2.5 (a specific pollutant) using only weather features like temperature, wind speed, pressure, humidity. This makes more sense because weather actually causes pollution levels to change, not the other way around.

Here is what each notebook was doing:

[train_model.ipynb](train_model.ipynb) was the first version of model training. It predicted AQI from 26 features including all 6 pollutants (PM2.5, PM10, NO2, SO2, CO, O3) plus weather and temporal features. 

[feature_engineering.ipynb](feature_engineering.ipynb) At first I was building the feature table for the AQI model with this notebook. It joined silver/air_quality with silver/weather and created 26 features total. The main difference from the final version is that it included all pollutant columns as features. 

[predict.ipynb](predict.ipynb) ran predictions using the AQI model. Same structure as the final [code/ml/predict_pm25.ipynb](../code/ml/predict_pm25.ipynb) but on AQI instead of PM2.5, and with quantile intervals (q10, q50, q90).

[explainability.ipynb](explainability.ipynb) ran SHAP on the AQI model. Since the model used pollutant inputs, the SHAP values were dominated by those pollutant features, which again was not very insightful. 

These notebooks are not part of the final pipeline. The actual ML code is in [code/ml/](../code/ml/).
