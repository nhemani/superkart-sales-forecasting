import joblib
import numpy as np
import pandas as pd
from flask import Flask, request, jsonify

# Initialize the Flask application
app = Flask("SuperKart Sales Prediction")

# Load the serialized pipeline (preprocessing + tuned Random Forest)
model = joblib.load("superkart_sales_prediction_model_v1_0.joblib")

# Columns expected from the client (raw schema)
RAW_COLUMNS = [
    "Product_Id", "Product_Weight", "Product_Sugar_Content", "Product_Allocated_Area",
    "Product_Type", "Product_MRP", "Store_Id", "Store_Establishment_Year",
    "Store_Size", "Store_Location_City_Type", "Store_Type",
]


def engineer_features(df):
    """Apply the same feature engineering used during model training."""
    df = df.copy()
    # standardize the known data-entry inconsistency
    df["Product_Sugar_Content"] = df["Product_Sugar_Content"].replace({"reg": "Regular"})
    # extract the two-letter product category code from the product id
    df["Product_Id_char"] = df["Product_Id"].astype(str).str[:2]
    # convert establishment year into store age
    df["Store_Age_Years"] = 2026 - pd.to_numeric(df["Store_Establishment_Year"], errors="coerce")
    return df.drop(columns=["Product_Id", "Store_Establishment_Year"])


@app.get("/")
def home():
    return (
        "Welcome to the SuperKart Sales Prediction API. "
        "Use POST /v1/predict for a single prediction or POST /v1/batchpredict with a CSV file."
    )


@app.post("/v1/predict")
def predict():
    """Predict the sales of a single product-store combination sent as JSON."""
    try:
        record = request.get_json()
        input_df = pd.DataFrame([record])
        missing = [c for c in RAW_COLUMNS if c not in input_df.columns]
        if missing:
            return jsonify({"error": f"Missing fields: {missing}"}), 400
        features = engineer_features(input_df[RAW_COLUMNS])
        prediction = float(model.predict(features)[0])
        return jsonify({"Sales": round(prediction, 2)})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.post("/v1/batchpredict")
def batch_predict():
    """Predict sales for every row of an uploaded CSV file."""
    try:
        file = request.files["file"]
        input_df = pd.read_csv(file)
        missing = [c for c in RAW_COLUMNS if c not in input_df.columns]
        if missing:
            return jsonify({"error": f"Missing columns in CSV: {missing}"}), 400
        features = engineer_features(input_df[RAW_COLUMNS])
        predictions = model.predict(features).round(2).tolist()
        return jsonify({"Sales": predictions})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


if __name__ == "__main__":
    # Cloud Run provides the port via the PORT environment variable (7860 as local fallback)
    import os as _os
    app.run(host="0.0.0.0", port=int(_os.environ.get("PORT", 7860)))
