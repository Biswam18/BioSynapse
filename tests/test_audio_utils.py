import math
import os
import tempfile
import numpy as np
import pytest

try:
	import soundfile as sf
	from backend.utils.audio import extract_basic_audio_features
	HAS_DEPS = True
except Exception:
	HAS_DEPS = False


@pytest.mark.skipif(not HAS_DEPS, reason="audio deps not available")
def test_audio_features_sine_wave():
	sr = 16000
	dur = 1.0
	t = np.linspace(0, dur, int(sr*dur), endpoint=False)
	freq = 220.0
	y = 0.2 * np.sin(2 * math.pi * freq * t).astype(np.float32)
	with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
		sf.write(tmp.name, y, sr)
		path = tmp.name
	try:
		feat = extract_basic_audio_features(path, sr=sr)
		assert "rms_mean" in feat
		assert "zcr_mean" in feat
		assert "spectral_centroid_mean" in feat
	finally:
		os.remove(path)
