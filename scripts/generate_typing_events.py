import json
import random
import time
from typing import List, Dict


def generate_typing_events(num_keys: int = 40, base_interval_ms: int = 180, jitter_ms: int = 60) -> List[Dict]:
	"""Generate a plausible sequence of key down/up events with interkey and hold times.
	- base_interval_ms controls average interkey interval (down-to-down)
	- jitter_ms controls randomness
	"""
	events: List[Dict] = []
	keys = list("thequickbrownfoxjumpsoverlazydog")
	if num_keys <= 0:
		return events

	t = int(time.time() * 1000)
	for i in range(num_keys):
		k = random.choice(keys)
		# key down
		down_ts = t
		events.append({"key": k, "timestamp_ms": down_ts, "event": "down"})
		# hold time 80-220ms
		hold = max(40, int(random.gauss(120, 35)))
		# key up
		up_ts = down_ts + hold
		events.append({"key": k, "timestamp_ms": up_ts, "event": "up"})
		# advance to next key down (down-to-down)
		next_gap = max(0, int(random.gauss(base_interval_ms, jitter_ms)))
		t = down_ts + next_gap

	return events


def main():
	import argparse
	parser = argparse.ArgumentParser(description="Generate synthetic typing events JSON")
	parser.add_argument("--num_keys", type=int, default=40)
	parser.add_argument("--base_interval_ms", type=int, default=180)
	parser.add_argument("--jitter_ms", type=int, default=60)
	parser.add_argument("--out", type=str, default="typing_events.json")
	args = parser.parse_args()

	events = generate_typing_events(args.num_keys, args.base_interval_ms, args.jitter_ms)
	with open(args.out, "w", encoding="utf-8") as f:
		json.dump(events, f, ensure_ascii=False, indent=2)
	print(f"Wrote {len(events)} events to {args.out}")


if __name__ == "__main__":
	main()
