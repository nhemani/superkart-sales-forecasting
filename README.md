# SuperKart Sales Forecasting

End-to-end machine learning project that forecasts quarterly product-store sales revenue for SuperKart, a retail chain of supermarkets and food marts. Covers the full lifecycle: EDA, feature engineering, model training and tuning, serialization, and deployment as a containerized Flask API with a Streamlit frontend on Google Cloud Run.

## Architecture

```
┌──────────────┐     HTTP/JSON      ┌──────────────┐     joblib      ┌──────────────────┐
│  Streamlit    │ ─────────────────▶ │  Flask REST   │ ──────────────▶ │  Tuned Random     │
│  frontend     │  /v1/predict       │  API backend  │                 │  Forest pipeline  │
│  (Cloud Run)  │  /v1/batchpredict  │  (Cloud Run)  │                 │  (preproc + model)│
└──────────────┘                    └──────────────┘                 └──────────────────┘
```

Both services are Docker containers deployed to Google Cloud Run (scale-to-zero, free-tier friendly). The serialized artifact is a complete scikit-learn `Pipeline` — preprocessing (imputation, scaling, one-hot encoding) travels with the model, so the API accepts raw feature values.

## Model Performance

| Model | Test RMSE | Test R² | Test MAPE |
|---|---|---|---|
| Random Forest (default) | ~287 | 0.928 | ~3.8% |
| XGBoost (default) | ~296 | 0.923 | ~4.6% |
| **Tuned Random Forest (final)** | **~281** | **0.932** | **~3.7%** |
| Tuned XGBoost | ~288 | 0.927 | ~4.0% |

The tuned Random Forest explains ~93% of revenue variance with an average relative error of ~3.7%, against a mean product-store revenue of ~3,464.

## Repository Structure

```
├── notebooks/
│   └── superkart_sales_forecasting.ipynb   # EDA → training → tuning → deployment walkthrough
├── data/
│   └── SuperKart.csv                       # 8,763 product-store records, 12 columns
├── backend/
│   ├── app.py                              # Flask API (single + batch prediction endpoints)
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── app.py                              # Streamlit UI (form + CSV batch upload)
│   ├── Dockerfile
│   └── requirements.txt
├── examples/
│   └── sample_request.json                 # Example payload for /v1/predict
└── scripts/
    ├── deploy_backend.sh                   # gcloud Cloud Run deployment
    └── deploy_frontend.sh
```

> **Note:** the trained model file (`superkart_sales_prediction_model_v1_0.joblib`, ~83 MB) is intentionally not committed. Run the notebook end-to-end to regenerate it, then place it in `backend/` before building the backend image.

## Dataset

8,763 rows, one per product-store combination. Features include product attributes (weight, sugar content, allocated display area, type, MRP) and store attributes (ID, establishment year, size, city tier, type). Target: `Product_Store_Sales_Total`.

Key engineered features: `Product_Id_char` (two-letter product category prefix: FD/DR/NC) and `Store_Age_Years` (derived from establishment year). The `reg`/`Regular` data-entry inconsistency in sugar content is standardized in both training and the API's preprocessing.

## Getting Started

### 1. Train the model

Run `notebooks/superkart_sales_forecasting.ipynb` (Colab or Jupyter). It produces `superkart_sales_prediction_model_v1_0.joblib`. Copy it into `backend/`.

### 2. Run the API locally

```bash
cd backend
pip install -r requirements.txt
python app.py                      # serves on http://localhost:7860
```

Test it:

```bash
curl -X POST http://localhost:7860/v1/predict \
  -H "Content-Type: application/json" \
  -d @examples/sample_request.json
# → {"Sales": 2364.55}
```

### 3. Run the frontend locally

```bash
cd frontend
pip install -r requirements.txt
BACKEND_URL=http://localhost:7860 streamlit run app.py
```

### 4. Deploy to Google Cloud Run

Requires the `gcloud` CLI authenticated against a project with Cloud Run and Cloud Build enabled.

```bash
export GCP_PROJECT_ID=<your-project-id>
export GCP_REGION=us-central1

./scripts/deploy_backend.sh        # builds + deploys the Flask API
./scripts/deploy_frontend.sh       # deploys Streamlit, wired to the backend URL
```

## API Reference

| Endpoint | Method | Body | Response |
|---|---|---|---|
| `/` | GET | — | Welcome message |
| `/v1/predict` | POST | JSON object with the 11 raw feature fields | `{"Sales": <float>}` |
| `/v1/batchpredict` | POST | multipart CSV upload (`file`) | `{"Sales": [<float>, ...]}` |

See `examples/sample_request.json` for the expected schema.

## Tech Stack

Python 3.11 · pandas · scikit-learn · XGBoost · Flask + gunicorn · Streamlit · Docker · Google Cloud Run

## License

MIT — see [LICENSE](LICENSE).
