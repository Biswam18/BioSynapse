from typing import List, Dict, Any
from statistics import mean, stdev
from collections import defaultdict


def extract_typing_features(events: List[Dict[str, Any]]) -> Dict[str, float]:
	if not events:
		return {"events_count": 0}

	# Sort by timestamp
	events_sorted = sorted(events, key=lambda e: e.get("timestamp_ms", 0))

	# Interkey intervals (any consecutive events)
	intervals = []
	for i in range(1, len(events_sorted)):
		dt = events_sorted[i]["timestamp_ms"] - events_sorted[i - 1]["timestamp_ms"]
		if 0 <= dt <= 2000:
			intervals.append(dt)

	# Hold times: key down to key up for same key
	down_times: Dict[str, List[int]] = defaultdict(list)
	hold_times: List[float] = []
	for e in events_sorted:
		key = str(e.get("key"))
		etype = str(e.get("event"))
		ts = int(e.get("timestamp_ms", 0))
		if etype == "down":
			down_times[key].append(ts)
		elif etype == "up":
			if down_times[key]:
				dt = ts - down_times[key].pop(0)
				if 0 <= dt <= 2000:
					hold_times.append(float(dt))

	# Flight times: time between release of key A and press of next key B
	releases = [(str(e.get("key")), int(e.get("timestamp_ms", 0))) for e in events_sorted if str(e.get("event")) == "up"]
	presses = [(str(e.get("key")), int(e.get("timestamp_ms", 0))) for e in events_sorted if str(e.get("event")) == "down"]
	flight_times: List[float] = []
	for i in range(min(len(releases), len(presses) - 1)):
		# For simplicity, pair release i with press i+1 (sequential typing proxy)
		dt = presses[i + 1][1] - releases[i][1]
		if -500 <= dt <= 2000:  # allow small overlaps
			flight_times.append(float(dt))

	def _stats(arr: List[float]) -> Dict[str, float]:
		if not arr:
			return {"mean": 0.0, "std": 0.0}
		if len(arr) == 1:
			return {"mean": float(mean(arr)), "std": 0.0}
		return {"mean": float(mean(arr)), "std": float(stdev(arr))}

	# Outlier rate (IQR method) over interkey intervals
	def _outlier_rate(arr: List[float]) -> float:
		if not arr:
			return 0.0
		sorted_arr = sorted(arr)
		q1_idx = int(0.25 * (len(sorted_arr) - 1))
		q3_idx = int(0.75 * (len(sorted_arr) - 1))
		q1 = sorted_arr[q1_idx]
		q3 = sorted_arr[q3_idx]
		iqr = max(1.0, q3 - q1)
		low = q1 - 1.5 * iqr
		high = q3 + 1.5 * iqr
		outliers = [x for x in sorted_arr if x < low or x > high]
		return float(len(outliers) / len(sorted_arr))

	features: Dict[str, float] = {"events_count": float(len(events_sorted))}

	# Interkey stats
	ik = _stats(intervals)
	features["interkey_mean_ms"] = ik["mean"]
	features["interkey_std_ms"] = ik["std"]
	features["interkey_outlier_rate"] = _outlier_rate(intervals)

	# Hold time stats
	ht = _stats(hold_times)
	features["hold_mean_ms"] = ht["mean"]
	features["hold_std_ms"] = ht["std"]

	# Flight time stats
	ft = _stats(flight_times)
	features["flight_mean_ms"] = ft["mean"]
	features["flight_std_ms"] = ft["std"]

	return features
