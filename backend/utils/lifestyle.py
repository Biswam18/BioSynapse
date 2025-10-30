from typing import List, Dict, Any
from statistics import mean


def summarize_lifestyle(logs: List[Dict[str, Any]]) -> Dict[str, float]:
	if not logs:
		return {}

	sleep_vals = [float(x["sleep_hours"]) for x in logs if x.get("sleep_hours") is not None]
	steps_vals = [float(x["steps"]) for x in logs if x.get("steps") is not None]
	mood_vals = [float(x["mood"]) for x in logs if x.get("mood") is not None]

	summary: Dict[str, float] = {}
	if sleep_vals:
		summary["sleep_hours_mean"] = float(mean(sleep_vals))
	if steps_vals:
		summary["steps_mean"] = float(mean(steps_vals))
	if mood_vals:
		summary["mood_mean"] = float(mean(mood_vals))

	return summary
