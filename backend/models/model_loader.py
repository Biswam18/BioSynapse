from typing import Dict, Any, Optional, List
from joblib import load
import numpy as np
import json
import os


class LearnedRiskModel:
	def __init__(self, model_path: str, features_path: Optional[str] = None):
		self.model = load(model_path)
		self.features_path = features_path or (model_path + ".features.json")
		self.feature_names: Optional[List[str]] = None
		if os.path.exists(self.features_path):
			try:
				with open(self.features_path, "r", encoding="utf-8") as f:
					meta = json.load(f)
				self.feature_names = list(meta.get("feature_names", []) or [])
			except Exception:
				self.feature_names = None

	def _vectorize(self, features: Dict[str, float]) -> np.ndarray:
		# Build feat_ namespace (flatten)
		inputs = {f"feat_{k}": float(v) for k, v in features.items()}
		if self.feature_names:
			ordered = [inputs.get(name, 0.0) for name in self.feature_names]
			return np.array([ordered], dtype=float)
		# Fallback: stable sorted order
		ordered_keys = sorted(inputs.keys())
		return np.array([[inputs[k] for k in ordered_keys]], dtype=float)

	def predict(self, features: Dict[str, float]) -> Dict[str, float]:
		X = self._vectorize(features)
		pred = self.model.predict(X)
		val = float(pred[0]) if hasattr(pred, "__len__") else float(pred)
		val = min(1.0, max(0.0, val))
		return {
			"thyroid": 0.0,
			"diabetes": 0.0,
			"depression": 0.0,
			"cognitive_fatigue": val,
			"health_index": float(max(0.0, 1.0 - val)),
		}
