import argparse
import json
import os
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor
from joblib import dump

"""
Training stub: expects a CSV with columns feat_* and target columns (e.g., target_health_index).
This is a placeholder to illustrate training flow. Replace with real labels and data.
"""


def load_data(csv_path: str):
	df = pd.read_csv(csv_path)
	feature_cols = [c for c in df.columns if c.startswith("feat_") or c.startswith("score_")]
	target_col = "target_health_index"
	if target_col not in df.columns:
		raise ValueError(f"CSV must include '{target_col}' as target column.")
	X = df[feature_cols].fillna(0.0)
	y = df[target_col]
	return X, y, feature_cols


def build_model():
	model = Pipeline([
		("scaler", StandardScaler(with_mean=False)),
		("rf", RandomForestRegressor(n_estimators=200, random_state=42)),
	])
	return model


def main():
	parser = argparse.ArgumentParser(description="Train baseline model stub")
	parser.add_argument("--data", type=str, required=True, help="Path to training CSV")
	parser.add_argument("--out", type=str, default="models/baseline_model.joblib")
	args = parser.parse_args()

	X, y, feature_cols = load_data(args.data)
	model = build_model()
	model.fit(X, y)
	os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
	dump(model, args.out)
	print(f"Saved model to {args.out}")
	# Save ordered feature schema next to model
	schema_path = args.out + ".features.json"
	with open(schema_path, "w", encoding="utf-8") as f:
		json.dump({"feature_names": feature_cols}, f, ensure_ascii=False, indent=2)
	print(f"Saved feature schema to {schema_path}")


if __name__ == "__main__":
	main()
