import os

import pandas as pd
import requests
import streamlit as st

# URL of the Flask backend (set via the BACKEND_URL environment variable at deploy time,
# e.g. gcloud run deploy ... --set-env-vars BACKEND_URL=https://<backend-service>.run.app)
BACKEND_URL = os.environ.get("BACKEND_URL", "http://localhost:7860")

st.set_page_config(page_title="SuperKart Sales Forecast", page_icon="🛒", layout="centered")

st.title("🛒 SuperKart Sales Forecasting")
st.write(
    "This application predicts the total sales revenue of a product in a particular SuperKart "
    "outlet, powered by a tuned Random Forest model served through a Flask API."
)

st.header("Single Prediction")

col1, col2 = st.columns(2)
with col1:
    product_id = st.text_input("Product Id (e.g., FD6114)", value="FD6114")
    product_weight = st.number_input("Product Weight", min_value=1.0, max_value=30.0, value=12.66)
    product_sugar_content = st.selectbox("Product Sugar Content", ["Low Sugar", "Regular", "No Sugar"])
    product_allocated_area = st.number_input(
        "Product Allocated Area (ratio)", min_value=0.001, max_value=0.5, value=0.027, format="%.3f"
    )
    product_type = st.selectbox(
        "Product Type",
        ["Fruits and Vegetables", "Snack Foods", "Frozen Foods", "Dairy", "Household",
         "Baking Goods", "Canned", "Health and Hygiene", "Meat", "Soft Drinks", "Breads",
         "Hard Drinks", "Others", "Starchy Foods", "Breakfast", "Seafood"],
    )
    product_mrp = st.number_input("Product MRP", min_value=1.0, max_value=500.0, value=117.08)
with col2:
    store_id = st.selectbox("Store Id", ["OUT001", "OUT002", "OUT003", "OUT004"])
    store_establishment_year = st.selectbox("Store Establishment Year", [1987, 1998, 1999, 2009])
    store_size = st.selectbox("Store Size", ["Small", "Medium", "High"])
    store_location_city_type = st.selectbox("Store Location City Type", ["Tier 1", "Tier 2", "Tier 3"])
    store_type = st.selectbox(
        "Store Type", ["Supermarket Type1", "Supermarket Type2", "Departmental Store", "Food Mart"]
    )

input_record = {
    "Product_Id": product_id,
    "Product_Weight": product_weight,
    "Product_Sugar_Content": product_sugar_content,
    "Product_Allocated_Area": product_allocated_area,
    "Product_Type": product_type,
    "Product_MRP": product_mrp,
    "Store_Id": store_id,
    "Store_Establishment_Year": store_establishment_year,
    "Store_Size": store_size,
    "Store_Location_City_Type": store_location_city_type,
    "Store_Type": store_type,
}

if st.button("Predict Sales"):
    with st.spinner("Contacting the prediction API..."):
        try:
            response = requests.post(f"{BACKEND_URL}/v1/predict", json=input_record, timeout=60)
            if response.status_code == 200:
                prediction = response.json()["Sales"]
                st.success(f"Predicted Product-Store Sales Total: **{prediction:,.2f}**")
            else:
                st.error(f"API error {response.status_code}: {response.text}")
        except Exception as exc:
            st.error(f"Could not reach the backend: {exc}")

st.header("Batch Prediction")
st.write("Upload a CSV file with the same columns as the training data (the target column is not required).")
uploaded_file = st.file_uploader("Choose a CSV file", type="csv")

if uploaded_file is not None and st.button("Predict for Batch"):
    with st.spinner("Scoring the uploaded file..."):
        try:
            response = requests.post(
                f"{BACKEND_URL}/v1/batchpredict",
                files={"file": (uploaded_file.name, uploaded_file.getvalue(), "text/csv")},
                timeout=120,
            )
            if response.status_code == 200:
                batch_df = pd.read_csv(uploaded_file)
                batch_df["Predicted_Sales"] = response.json()["Sales"]
                st.dataframe(batch_df.head(20))
                st.download_button(
                    "Download Predictions as CSV",
                    batch_df.to_csv(index=False).encode("utf-8"),
                    "superkart_sales_predictions.csv",
                    "text/csv",
                )
            else:
                st.error(f"API error {response.status_code}: {response.text}")
        except Exception as exc:
            st.error(f"Could not reach the backend: {exc}")
