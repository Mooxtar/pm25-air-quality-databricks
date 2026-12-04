```mermaid
graph LR
    classDef bronze fill:#b5651d,stroke:#b5651d,color:#fff
    classDef silver fill:#a9a9a9,stroke:#a9a9a9,color:#000
    classDef gold fill:#ffcc00,stroke:#ffcc00,color:#000

    N0["aqicn"]
    N1["air_quality"]
    N2["openmeteo"]
    N3["weather"]
    N4["structured"]
    N5["costs"]
    N6["unstructured"]
    N7["pdf_insights"]
    N8["daily_city_aqi"]
    N9["city_rankings"]
    N10["air_quality+weather"]
    N11["ml_features"]
    N12["weather_pollution_joined"]
    N13["pdf_insights"]
    N14["historical_emissions"]
    N15["openmeteo_air_quality"]
    N16["air_quality_historical"]
    N17["air_quality_historical+weather"]
    N18["pm25_features"]
    N19["pm25_predictions"]
    N20["historical_emissions"]
    N21["region_profiles"]

    N0 -->|clean_air_quality| N1
    N2 -->|clean_weather| N3
    N4 -->|clean_costs| N5
    N6 -->|clean_pdf_insights| N7
    N1 -->|build_daily_city_aqi| N8
    N1 -->|build_city_rankings| N9
    N10 -->|build_ml_features| N11
    N10 -->|build_weather_pollution_joined| N12
    N7 -->|build_pdf_insights| N13
    N5 -->|build_historical_emissions| N14
    N15 -->|clean_air_quality_historical| N16
    N17 -->|build_pm25_features| N18
    N18 -->|predict_pm25| N19
    N20 -->|cross_reference_pdf| N21

    class N0 bronze
    class N1 silver
    class N2 bronze
    class N3 silver
    class N4 bronze
    class N5 silver
    class N6 bronze
    class N7 silver
    class N8 gold
    class N9 gold
    class N10 silver
    class N11 gold
    class N12 gold
    class N13 gold
    class N14 gold
    class N15 bronze
    class N16 silver
    class N17 silver
    class N18 gold
    class N19 gold
    class N20 silver
    class N21 gold
```
