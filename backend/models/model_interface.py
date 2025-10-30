from typing import Dict


class RiskModel:
	def predict(self, features: Dict[str, float]) -> Dict[str, float]:
		raise NotImplementedError


class BaselineRiskModel(RiskModel):
	"""Simple heuristic-based baseline using few features.
	This is a placeholder; replace with ML as data accrues.
	"""

	def predict(self, features: Dict[str, float]) -> Dict[str, float]:
		# Inputs with guards
		interkey_mean = float(features.get("interkey_mean_ms", 0.0))
		interkey_outlier = float(features.get("interkey_outlier_rate", 0.0))
		hold_mean = float(features.get("hold_mean_ms", 0.0))
		flight_mean = float(features.get("flight_mean_ms", 0.0))
		rms = float(features.get("rms_mean", 0.0))
		zcr = float(features.get("zcr_mean", 0.0))
		sleep_mean = float(features.get("sleep_hours_mean", 7.0))

		# Typing fatigue proxy: slower holds and flights, irregular interkey cadence
		typing_slow = min(1.0, (interkey_mean / 250.0) * 0.5 + (hold_mean / 200.0) * 0.3 + (flight_mean / 250.0) * 0.2)
		typing_irregular = min(1.0, interkey_outlier * 1.5)

		# Voice stress proxy
		voice_stress = min(1.0, (zcr * 5.0) + max(0.0, 0.1 - rms) * 3.0)

		# Sleep debt proxy
		sleep_debt = max(0.0, (7.0 - sleep_mean) / 7.0)

		# Cognitive fatigue combines typing slowdown + irregularity + sleep
		cognitive_fatigue = min(1.0, 0.55 * typing_slow + 0.25 * typing_irregular + 0.20 * sleep_debt)

		thyroid = min(1.0, 0.35 * voice_stress + 0.15 * typing_irregular)
		diabetes = min(1.0, 0.25 * cognitive_fatigue)
		depression = min(1.0, 0.30 * cognitive_fatigue + 0.20 * voice_stress)

		health_index = float(max(0.0, 1.0 - (0.45 * cognitive_fatigue + 0.20 * voice_stress)))

		return {
			"thyroid": thyroid,
			"diabetes": diabetes,
			"depression": depression,
			"cognitive_fatigue": cognitive_fatigue,
			"health_index": health_index,
		}
