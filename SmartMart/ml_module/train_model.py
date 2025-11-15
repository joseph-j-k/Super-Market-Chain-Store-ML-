# ml_module/train_model.py

import os
import sys
from xgboost import XGBRegressor
import joblib
import json

# Add project root to path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
if project_root not in sys.path:
    sys.path.append(project_root)

from ml_module.preprocess import load_and_preprocess_data


def train_and_save_model():
    """
    Trains XGBoost model using SmartMart dataset and saves:
    - model.pkl (trained model)
    - encoders.pkl (categorical label encoders)
    - features.json (feature names)
    """

    # ---------------- Load & preprocess data ----------------
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, "datasets", "smartmart_ecommerce_sales_2024_2025.csv")

    if not os.path.exists(data_path):
        raise FileNotFoundError(f"❌ Dataset not found at: {data_path}")

    print(f"[train] Dataset path confirmed: {data_path}")

    # Updated preprocess.py returns → X_train, X_test, y_train, y_test, feature_columns
    X_train, X_test, y_train, y_test, feature_columns = load_and_preprocess_data(data_path)

    print("[train] Training XGBRegressor model...")
    model = XGBRegressor(
        n_estimators=300,
        learning_rate=0.1,
        max_depth=8,
        random_state=42,
        verbosity=0,
    )

    model.fit(X_train, y_train)
    print("[train] ✅ Training complete")

    # ---------------- Save model & metadata ----------------
    model_path = os.path.join("ml_module", "model.pkl")
    joblib.dump(model, model_path)
    print(f"[train] ✅ Saved model → {model_path}")

    encoders_path = os.path.join("ml_module", "encoders.pkl")
    if not os.path.exists(encoders_path):
        print("[train] ⚠️ encoders.pkl already saved by preprocess")

    features_path = os.path.join("ml_module", "features.json")
    with open(features_path, "w", encoding="utf-8") as f:
        json.dump(feature_columns, f)
    print(f"[train] ✅ Saved feature list → {features_path}")

    # ---------------- Quick Evaluation ----------------
    r2_score = model.score(X_test, y_test)
    print(f"[train] 📊 R² on test data: {r2_score:.4f}")

    print("\n✅ Training pipeline completed successfully!")


if __name__ == "__main__":
    train_and_save_model()
