import argparse
import sounddevice as sd
import soundfile as sf
import numpy as np
import requests


def record_wav(output: str, duration: float = 5.0, samplerate: int = 16000):
	print(f"Recording {duration}s at {samplerate} Hz ...")
	audio = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=1, dtype="float32")
	sd.wait()
	# Normalize to int16 range for WAV
	data = np.clip(audio, -1.0, 1.0)
	sf.write(output, data, samplerate)
	print(f"Saved to {output}")


def post_to_api(filepath: str, backend_url: str):
	url = backend_url.rstrip("/") + "/predict/risk"
	with open(filepath, "rb") as f:
		files = {"audio": (filepath, f.read())}
		resp = requests.post(url, files=files)
		print(f"Status: {resp.status_code}")
		try:
			print(resp.json())
		except Exception:
			print(resp.text)


def main():
	parser = argparse.ArgumentParser(description="Record a short WAV and optionally call the API")
	parser.add_argument("--out", type=str, default="sample.wav")
	parser.add_argument("--duration", type=float, default=5.0)
	parser.add_argument("--samplerate", type=int, default=16000)
	parser.add_argument("--post", action="store_true", help="POST to backend /predict/risk")
	parser.add_argument("--backend", type=str, default="http://localhost:8000")
	args = parser.parse_args()

	record_wav(args.out, args.duration, args.samplerate)
	if args.post:
		post_to_api(args.out, args.backend)


if __name__ == "__main__":
	main()
