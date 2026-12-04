from fastapi import FastAPI, Query
from fastapi.responses import Response, HTMLResponse
from pathlib import Path
import pandas as pd
import json
import yaml

app = FastAPI(title="Kazakhstan Air Quality API")

EXPORT = Path(__file__).parent / "export"

STYLE = """
body { font-family: sans-serif; max-width: 950px; margin: 40px auto; padding: 0 20px; color: #222; }
h1 { margin-bottom: 5px; }
h2 { margin-top: 35px; color: #333; border-bottom: 1px solid #ddd; padding-bottom: 5px; }
a { color: #0066cc; text-decoration: none; }
a:hover { text-decoration: underline; }
ul { line-height: 2; }
p { color: #555; }
table { border-collapse: collapse; width: 100%; margin: 10px 0; }
th, td { border: 1px solid #ddd; padding: 8px 12px; text-align: left; }
th { background: #f5f5f5; }
tr:hover { background: #fafafa; }
.chart-row { display: flex; gap: 20px; flex-wrap: wrap; }
.chart-box { flex: 1; min-width: 400px; }
canvas { max-width: 100%; }
.badge { display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 13px; color: white; }
.badge-green { background: #4caf50; }
.badge-red { background: #f44336; }
.badge-blue { background: #2196f3; }
.badge-gray { background: #888; }
.sla-box { background: #f9f9f9; border: 1px solid #e0e0e0; border-radius: 6px; padding: 12px 16px; margin: 10px 0; }
.metric-cards { display: flex; gap: 15px; flex-wrap: wrap; margin: 15px 0; }
.metric-card { background: #f9f9f9; border: 1px solid #e0e0e0; border-radius: 8px; padding: 15px 20px; text-align: center; min-width: 120px; }
.metric-card .value { font-size: 24px; font-weight: bold; color: #333; }
.metric-card .label { font-size: 13px; color: #888; margin-top: 4px; }
"""


def read_parquet(layer, name):
    path = EXPORT / layer / f"{name}.parquet"
    if not path.exists():
        return None
    return pd.read_parquet(path)


def df_to_response(table_name, df, total, offset, limit):
    result = {
        "table": table_name,
        "total_rows": total,
        "offset": offset,
        "limit": limit,
    }
    body = df.to_json(orient="records", date_format="iso")
    result_str = json.dumps(result)[:-1] + f', "data": {body}}}'
    return Response(content=result_str, media_type="application/json")


@app.get("/", response_class=HTMLResponse)
def root():
    # AQI data
    aqi = pd.read_parquet(EXPORT / "gold" / "daily_city_aqi.parquet")
    aqi = aqi.sort_values("aqi_avg", ascending=False)
    cities = aqi["city"].tolist()
    aqi_vals = aqi["aqi_avg"].tolist()
    aqi_colors = []
    for v in aqi_vals:
        if v <= 50:
            aqi_colors.append("#4caf50")
        elif v <= 100:
            aqi_colors.append("#ff9800")
        else:
            aqi_colors.append("#f44336")

    # Quality data
    quality = json.loads((EXPORT / "metadata" / "quality_report.json").read_text())
    q_labels = [f"{r['layer']}/{r['table']}" for r in quality]
    q_passed = [r["passed"] for r in quality]
    q_failed = [r["failed"] for r in quality]
    total_passed = sum(q_passed)
    total_exp = total_passed + sum(q_failed)

    # ML metrics
    training = json.loads((EXPORT / "metadata" / "training_metadata_pm25.json").read_text())
    metrics = training["metrics"]
    model_names = list(metrics.keys())
    rmse_vals = [metrics[m]["rmse"] for m in model_names]
    mae_vals = [metrics[m]["mae"] for m in model_names]
    r2_vals = [metrics[m]["r2"] for m in model_names]

    # SHAP
    shap_data = json.loads((EXPORT / "metadata" / "shap" / "shap_importance_pm25.json").read_text())
    shap_features = [f["feature"] for f in shap_data["features"][:10]]
    shap_values = [f["mean_abs_shap"] for f in shap_data["features"][:10]]

    # Predictions sample
    preds = pd.read_parquet(EXPORT / "gold" / "pm25_predictions.parquet")
    sample_city = "Almaty" if "Almaty" in preds["city"].values else preds["city"].iloc[0]
    city_preds = preds[preds["city"] == sample_city].sort_values("timestamp").tail(200)
    pred_timestamps = city_preds["timestamp"].dt.strftime("%Y-%m-%d %H:%M").tolist()
    pred_actual = city_preds["actual_pm25"].tolist()
    pred_predicted = city_preds["predicted_pm25"].tolist()
    pred_q10 = city_preds["predicted_q10"].tolist()
    pred_q90 = city_preds["predicted_q90"].tolist()

    # Table lists
    gold = sorted(f.stem for f in (EXPORT / "gold").glob("*.parquet"))
    silver = sorted(f.stem for f in (EXPORT / "silver").glob("*.parquet"))
    contracts = sorted(f.stem for f in (EXPORT / "metadata" / "contracts").glob("*.yaml"))

    gold_rows = []
    for t in gold:
        df = pd.read_parquet(EXPORT / "gold" / f"{t}.parquet")
        gold_rows.append(f"<tr><td><a href='/gold/{t}?limit=20'>{t}</a></td><td>{len(df):,}</td></tr>")
    silver_rows = []
    for t in silver:
        df = pd.read_parquet(EXPORT / "silver" / f"{t}.parquet")
        silver_rows.append(f"<tr><td><a href='/silver/{t}?limit=20'>{t}</a></td><td>{len(df):,}</td></tr>")

    contract_links = "\n".join(f'<li><a href="/contracts/{c}">{c}</a></li>' for c in contracts)

    return f"""
    <html>
    <head>
        <title>Kazakhstan Air Quality API</title>
        <style>{STYLE}</style>
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    </head>
    <body>
        <h1>Kazakhstan Air Quality API</h1>
        <p>All pipeline data available here. Click table names for JSON. Add <code>?city=Almaty</code> to filter, <code>?limit=50&offset=100</code> for pagination.</p>

        <h2>AQI by City</h2>
        <canvas id="aqiChart" height="100"></canvas>

        <h2>ML Model Comparison</h2>
        <div class="metric-cards">
            <div class="metric-card">
                <div class="value">{training['n_train']:,}</div>
                <div class="label">Training rows</div>
            </div>
            <div class="metric-card">
                <div class="value">{training['n_test']:,}</div>
                <div class="label">Test rows</div>
            </div>
            <div class="metric-card">
                <div class="value">{training['n_features']}</div>
                <div class="label">Features</div>
            </div>
            <div class="metric-card">
                <div class="value">{training['n_cities']}</div>
                <div class="label">Cities</div>
            </div>
            <div class="metric-card">
                <div class="value">{metrics['xgboost']['r2']}</div>
                <div class="label">Best R²</div>
            </div>
        </div>
        <div class="chart-row">
            <div class="chart-box"><canvas id="rmseChart"></canvas></div>
            <div class="chart-box"><canvas id="r2Chart"></canvas></div>
        </div>

        <h2>SHAP Feature Importance (top 10)</h2>
        <canvas id="shapChart" height="90"></canvas>

        <h2>PM2.5 Predictions: {sample_city} (last 200 hours)</h2>
        <canvas id="predChart" height="80"></canvas>

        <h2>Data Quality ({total_passed}/{total_exp} passed)</h2>
        <canvas id="qualityChart" height="80"></canvas>

        <h2>Gold Tables</h2>
        <table>
            <tr><th>Table</th><th>Rows</th></tr>
            {"".join(gold_rows)}
        </table>

        <h2>Silver Tables</h2>
        <table>
            <tr><th>Table</th><th>Rows</th></tr>
            {"".join(silver_rows)}
        </table>

        <h2>Data Contracts</h2>
        <ul>{contract_links}</ul>

        <h2>Metadata (JSON)</h2>
        <ul>
            <li><a href="/metadata/quality_report">Quality Report</a></li>
            <li><a href="/metadata/lineage">Data Lineage</a></li>
            <li><a href="/metadata/training">ML Training Metadata</a></li>
            <li><a href="/metadata/shap">SHAP Feature Importance</a></li>
        </ul>

        <script>
        new Chart(document.getElementById('aqiChart'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(cities)},
                datasets: [{{ label: 'AQI', data: {json.dumps(aqi_vals)}, backgroundColor: {json.dumps(aqi_colors)} }}]
            }},
            options: {{
                indexAxis: 'y',
                plugins: {{ legend: {{ display: false }} }},
                scales: {{ x: {{ title: {{ display: true, text: 'AQI' }} }} }}
            }}
        }});

        new Chart(document.getElementById('rmseChart'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(model_names)},
                datasets: [
                    {{ label: 'RMSE', data: {json.dumps(rmse_vals)}, backgroundColor: '#ef5350' }},
                    {{ label: 'MAE', data: {json.dumps(mae_vals)}, backgroundColor: '#ff9800' }}
                ]
            }},
            options: {{
                plugins: {{ title: {{ display: true, text: 'RMSE & MAE (lower is better)' }} }},
                scales: {{ y: {{ beginAtZero: true }} }}
            }}
        }});

        new Chart(document.getElementById('r2Chart'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(model_names)},
                datasets: [{{ label: 'R²', data: {json.dumps(r2_vals)}, backgroundColor: ['#999','#42a5f5','#4caf50'] }}]
            }},
            options: {{
                plugins: {{ title: {{ display: true, text: 'R² Score (higher is better)' }} }},
                scales: {{ y: {{ min: -0.2, max: 0.7 }} }}
            }}
        }});

        new Chart(document.getElementById('shapChart'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(shap_features)},
                datasets: [{{ label: 'Mean |SHAP|', data: {json.dumps(shap_values)}, backgroundColor: '#7e57c2' }}]
            }},
            options: {{
                indexAxis: 'y',
                plugins: {{ legend: {{ display: false }} }},
                scales: {{ x: {{ title: {{ display: true, text: 'Mean |SHAP value|' }} }} }}
            }}
        }});

        new Chart(document.getElementById('predChart'), {{
            type: 'line',
            data: {{
                labels: {json.dumps(pred_timestamps)},
                datasets: [
                    {{
                        label: 'Actual PM2.5',
                        data: {json.dumps(pred_actual)},
                        borderColor: '#333',
                        borderWidth: 1.5,
                        pointRadius: 0,
                        fill: false
                    }},
                    {{
                        label: 'Predicted PM2.5',
                        data: {json.dumps(pred_predicted)},
                        borderColor: '#2196f3',
                        borderWidth: 1.5,
                        pointRadius: 0,
                        fill: false
                    }},
                    {{
                        label: '90th percentile',
                        data: {json.dumps(pred_q90)},
                        borderColor: 'rgba(33,150,243,0.15)',
                        backgroundColor: 'rgba(33,150,243,0.1)',
                        borderWidth: 0,
                        pointRadius: 0,
                        fill: false
                    }},
                    {{
                        label: '10th percentile',
                        data: {json.dumps(pred_q10)},
                        borderColor: 'rgba(33,150,243,0.15)',
                        backgroundColor: 'rgba(33,150,243,0.1)',
                        borderWidth: 0,
                        pointRadius: 0,
                        fill: '-1'
                    }}
                ]
            }},
            options: {{
                plugins: {{ legend: {{ position: 'top' }} }},
                scales: {{
                    x: {{ display: true, ticks: {{ maxTicksLimit: 10 }} }},
                    y: {{ title: {{ display: true, text: 'PM2.5 (ug/m³)' }} }}
                }}
            }}
        }});

        new Chart(document.getElementById('qualityChart'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(q_labels)},
                datasets: [
                    {{ label: 'Passed', data: {json.dumps(q_passed)}, backgroundColor: '#4caf50' }},
                    {{ label: 'Failed', data: {json.dumps(q_failed)}, backgroundColor: '#f44336' }}
                ]
            }},
            options: {{
                plugins: {{ legend: {{ position: 'top' }} }},
                scales: {{ x: {{ stacked: true }}, y: {{ stacked: true }} }}
            }}
        }});
        </script>
    </body>
    </html>
    """


@app.get("/tables")
def list_tables():
    gold = [f.stem for f in (EXPORT / "gold").glob("*.parquet")]
    silver = [f.stem for f in (EXPORT / "silver").glob("*.parquet")]
    return {"gold": sorted(gold), "silver": sorted(silver)}


@app.get("/gold/{table_name}")
@app.get("/silver/{table_name}")
def get_table(
    table_name: str,
    limit: int = Query(default=100, le=10000),
    offset: int = Query(default=0, ge=0),
    city: str = Query(default=None),
):
    df = read_parquet("gold", table_name)
    if df is None:
        df = read_parquet("silver", table_name)
    if df is None:
        return {"error": f"table '{table_name}' not found"}

    if city and "city" in df.columns:
        df = df[df["city"] == city]

    total = len(df)
    page = df.iloc[offset : offset + limit]
    return df_to_response(table_name, page, total, offset, limit)


@app.get("/contracts/{name}", response_class=HTMLResponse)
def get_contract(name: str):
    path = EXPORT / "metadata" / "contracts" / f"{name}.yaml"
    if not path.exists():
        return HTMLResponse(content="<h1>Contract not found</h1>", status_code=404)

    c = yaml.safe_load(path.read_text())
    schema = c.get("schema", {})
    sla = c.get("sla", {})

    rows = []
    for col_name, col_info in schema.items():
        col_type = col_info.get("type", "")
        nullable = "yes" if col_info.get("nullable") else "no"
        constraints = []
        if "min" in col_info:
            constraints.append(f"min: {col_info['min']}")
        if "max" in col_info:
            constraints.append(f"max: {col_info['max']}")
        if "allowed_values" in col_info:
            vals = ", ".join(str(v) for v in col_info["allowed_values"][:8])
            if len(col_info["allowed_values"]) > 8:
                vals += ", ..."
            constraints.append(f"values: {vals}")
        desc = col_info.get("description", "")
        rows.append(
            f"<tr><td><b>{col_name}</b></td><td><span class='badge badge-blue'>{col_type}</span></td>"
            f"<td>{nullable}</td><td>{'; '.join(constraints)}</td><td>{desc}</td></tr>"
        )

    sla_html = ""
    if sla:
        sla_items = "".join(f"<b>{k}:</b> {v}<br>" for k, v in sla.items())
        sla_html = f'<div class="sla-box">{sla_items}</div>'

    return f"""
    <html>
    <head>
        <title>Contract: {name}</title>
        <style>{STYLE}</style>
    </head>
    <body>
        <p><a href="/">&larr; Back</a></p>
        <h1>Contract: {c.get('name', name)}</h1>
        <p>{c.get('description', '')}</p>
        <p><b>Table:</b> {c.get('table', '')} &nbsp; <b>Version:</b> {c.get('version', '')} &nbsp; <b>Owner:</b> {c.get('owner', '')}</p>

        <h2>SLA</h2>
        {sla_html}

        <h2>Schema ({len(schema)} columns)</h2>
        <table>
            <tr><th>Column</th><th>Type</th><th>Nullable</th><th>Constraints</th><th>Description</th></tr>
            {"".join(rows)}
        </table>

        <p style="margin-top: 20px;"><a href="/contracts/{name}/raw">View as JSON</a></p>
    </body>
    </html>
    """


@app.get("/contracts/{name}/raw")
def get_contract_raw(name: str):
    path = EXPORT / "metadata" / "contracts" / f"{name}.yaml"
    if not path.exists():
        return {"error": f"contract '{name}' not found"}
    return yaml.safe_load(path.read_text())


METADATA_FILES = {
    "quality_report": "quality_report.json",
    "lineage": "lineage.json",
    "training": "training_metadata_pm25.json",
    "shap": "shap/shap_importance_pm25.json",
}


@app.get("/metadata/{name}")
def get_metadata(name: str):
    if name not in METADATA_FILES:
        return {"error": f"unknown metadata: {name}"}
    path = EXPORT / "metadata" / METADATA_FILES[name]
    if not path.exists():
        return {"error": "not found"}
    return json.loads(path.read_text())


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
