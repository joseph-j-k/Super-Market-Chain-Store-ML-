# ml_module/predictor.py
import os
import joblib
import json
import pandas as pd
import numpy as np

# Paths to saved ML artifacts
MODEL_PATH = os.path.join("ml_module", "model.pkl")
ENCODERS_PATH = os.path.join("ml_module", "encoders.pkl")
FEATURES_PATH = os.path.join("ml_module", "features.json")

def _load_artifacts():
    """Loads trained model, label encoders, and feature column metadata."""
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError("❌ Model file not found. Please run train_model.py first.")
    model = joblib.load(MODEL_PATH)

    if not os.path.exists(ENCODERS_PATH):
        raise FileNotFoundError("❌ Encoders file missing. Please rerun train_model.py.")
    encoders = joblib.load(ENCODERS_PATH)

    if not os.path.exists(FEATURES_PATH):
        raise FileNotFoundError("❌ Feature list missing. Please rerun train_model.py.")
    with open(FEATURES_PATH, "r", encoding="utf-8") as f:
        feature_columns = json.load(f)

    return model, encoders, feature_columns


def _prepare_input(input_dict, feature_columns, encoders):
    """
    Convert a booking/product dict into a properly formatted single-row DataFrame
    matching training-time preprocessing.
    """
    row = {col: 0 for col in feature_columns}

    # Aliases (map user input fields → dataset feature names)
    alias_map = {
        "category": "Category",
        "sub_category": "Sub-Category",
        "product_name": "Product Name",
        "unit_price": "Unit Price",
        "price": "Unit Price",
        "quantity": "Quantity",
        "discount": "Discount",
        "payment_mode": "Payment Mode",
    }

    # Apply mapping
    for key, val in input_dict.items():
        key_clean = alias_map.get(key.lower(), key)
        if key_clean in row:
            row[key_clean] = val

    # Convert to DataFrame
    df = pd.DataFrame([row], columns=feature_columns)

    # Apply label encoders to categorical columns
    for col, le in encoders.items():
        if col in df.columns:
            val = df.at[0, col]
            if isinstance(val, str):
                try:
                    df.at[0, col] = le.transform([val])[0]
                except ValueError:
                    # Unseen label — assign average or new label
                    df.at[0, col] = np.median(range(len(le.classes_)))
            else:
                # Numeric already
                df.at[0, col] = val

    # Ensure numeric
    df = df.apply(pd.to_numeric, errors="ignore")
    return df


def predict_sales(input_data):
    """
    Predicts sales for a single product/customer booking using trained model.
    """
    model, encoders, feature_columns = _load_artifacts()
    input_df = _prepare_input(input_data, feature_columns, encoders)

    # Align feature order
    input_df = input_df[feature_columns]

    try:
        prediction = model.predict(input_df)[0]
    except Exception as e:
        raise RuntimeError(f"Prediction failed: {e}")

    return float(prediction)


# Standalone test
if __name__ == "__main__":
    # Example product (simulate newly added product)
    new_product = {
        "category": "Electronics",
        "sub_category": "Headphones",
        "product_name": "Sony WH-1000XM4",
        "unit_price": 18990,
        "quantity": 5,
        "discount": 10,
        "payment_mode": "Card",
    }

    try:
        predicted_sales = predict_sales(new_product)
        print(f"✅ Predicted Sales: ₹{predicted_sales:.2f}")
    except Exception as e:
        print("❌ Prediction Error:", e)
