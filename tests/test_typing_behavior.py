import pytest
from backend.utils.typing_behavior import extract_typing_features


def test_empty_events():
	features = extract_typing_features([])
	assert features["events_count"] == 0
	assert features["interkey_mean_ms"] == 0.0


def test_simple_sequence_interkey():
	events = [
		{"key": "a", "timestamp_ms": 1000, "event": "down"},
		{"key": "a", "timestamp_ms": 1100, "event": "up"},
		{"key": "b", "timestamp_ms": 1200, "event": "down"},
		{"key": "b", "timestamp_ms": 1300, "event": "up"},
	]
	features = extract_typing_features(events)
	assert features["events_count"] == 4
	assert features["interkey_mean_ms"] >= 0
	# Hold time around 100ms
	assert 80 <= features["hold_mean_ms"] <= 200


def test_flight_time_positive():
	events = [
		{"key": "a", "timestamp_ms": 1000, "event": "down"},
		{"key": "a", "timestamp_ms": 1100, "event": "up"},
		{"key": "b", "timestamp_ms": 1200, "event": "down"},
		{"key": "b", "timestamp_ms": 1300, "event": "up"},
		{"key": "c", "timestamp_ms": 1500, "event": "down"},
	]
	features = extract_typing_features(events)
	assert features["flight_mean_ms"] >= 0
