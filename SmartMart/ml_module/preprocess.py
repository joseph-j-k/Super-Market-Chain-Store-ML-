# ml_module/preprocess.py
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import joblib
import os

def load_and_preprocess_data(data_path):
    """
    Loads SmartMart dataset, automatically detects target column (Sales),
    encodes categorical columns, and saves encoders for reuse.
    Returns: X_train, X_test, y_train, y_test, feature_columns
    """

    # ---------------- Load dataset ----------------
    df = pd.read_csv(data_path)
    print(f"[preprocess] Loaded dataset: {data_path}  → {df.shape[0]} rows, {df.shape[1]} columns")

    # ---------------- Clean missing values ----------------
    df = df.copy()
    df.fillna(0, inplace=True)

    # ---------------- Auto-detect target column ----------------
    possible_targets = ['Sales', 'sales', 'Item_Outlet_Sales', 'Total_Sales']
    target_col = next((col for col in df.columns if col.strip() in possible_targets), None)
    if not target_col:
        raise ValueError(f"No recognized target column found. Expected one of {possible_targets}. Found: {list(df.columns)}")

    print(f"[preprocess] Target column detected: {target_col}")

    # ---------------- Encode categorical columns ----------------
    label_encoders = {}
    object_cols = df.select_dtypes(include=['object']).columns.tolist()

    for col in object_cols:
        if col == target_col:
            continue
        le = LabelEncoder()
        try:
            df[col] = le.fit_transform(df[col].astype(str))
            label_encoders[col] = le
            print(f"[preprocess] Encoded: {col} ({len(le.classes_)} unique values)")
        except Exception as e:
            print(f"[preprocess] Warning: Failed to encode {col} → {e}")

    # ---------------- Split features & target ----------------
    feature_columns = [c for c in df.columns if c != target_col]
    X = df[feature_columns]
    y = df[target_col]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    print(f"[preprocess] Split → Train: {X_train.shape[0]} rows, Test: {X_test.shape[0]} rows")

    # ---------------- Save encoders & metadata ----------------
    os.makedirs("ml_module", exist_ok=True)
    joblib.dump(label_encoders, os.path.join("ml_module", "encoders.pkl"))
    joblib.dump(feature_columns, os.path.join("ml_module", "feature_columns.pkl"))
    print("[preprocess] Saved encoders and feature columns for prediction")

    return X_train, X_test, y_train, y_test, feature_columns
