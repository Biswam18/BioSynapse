from typing import Dict, Any
import os

try:
	import librosa
	import numpy as np
except Exception:  # pragma: no cover
	librosa = None
	np = None

# Simple in-process cache for audio features keyed by (path, mtime)
_AUDIO_FEATURE_CACHE: Dict[tuple, Dict[str, Any]] = {}


def _safe_mean(x):
	return float(np.mean(x)) if x is not None and len(x) else 0.0


def _pitch_track(y, sr):
	"""Estimate fundamental frequency track using YIN/PYIN fallback to piptrack.
	Returns f0 array in Hz with NaNs for unvoiced frames.
	"""
	try:
		f0 = librosa.yin(y, fmin=50, fmax=500, sr=sr)
		return f0
	except Exception:
		try:
			f0, _, _ = librosa.pyin(y, fmin=50, fmax=500, sr=sr)
			return f0
		except Exception:
			try:
				S = np.abs(librosa.stft(y))
				pitches, mags = librosa.piptrack(S=S, sr=sr)
				f0 = np.zeros(pitches.shape[1])
				for i in range(pitches.shape[1]):
					idx = np.argmax(mags[:, i])
					f0[i] = pitches[idx, i]
				f0[f0 == 0] = np.nan
				return f0
			except Exception:
				return np.array([])


def extract_basic_audio_features(filepath: str, sr: int = 16000) -> Dict[str, Any]:
	if librosa is None:
		return {"error": "librosa_not_available"}

	y, sr_loaded = librosa.load(filepath, sr=sr, mono=True)
	features: Dict[str, Any] = {}

	rms = librosa.feature.rms(y=y).flatten()
	zcr = librosa.feature.zero_crossing_rate(y).flatten()
	centroid = librosa.feature.spectral_centroid(y=y, sr=sr_loaded).flatten()
	bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr_loaded).flatten()
	rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr_loaded, roll_percent=0.85).flatten()
	mfcc = librosa.feature.mfcc(y=y, sr=sr_loaded, n_mfcc=13)

	try:
		onset_env = librosa.onset.onset_strength(y=y, sr=sr_loaded)
		tempo = librosa.beat.tempo(onset_envelope=onset_env, sr=sr_loaded)
		features["tempo_bpm"] = float(tempo[0]) if tempo is not None and len(tempo) else 0.0
	except Exception:
		features["tempo_bpm"] = 0.0

	f0 = _pitch_track(y, sr_loaded)
	if f0 is not None and len(f0):
		f0_clean = f0[~np.isnan(f0)] if np.isnan(f0).any() else f0
		features["f0_mean_hz"] = float(np.mean(f0_clean)) if len(f0_clean) else 0.0
		features["f0_std_hz"] = float(np.std(f0_clean)) if len(f0_clean) else 0.0
		if len(f0_clean) > 1 and np.mean(f0_clean) > 0:
			df0 = np.abs(np.diff(f0_clean))
			features["jitter_local"] = float(np.mean(df0) / np.mean(f0_clean))
		else:
			features["jitter_local"] = 0.0
	else:
		features["f0_mean_hz"] = 0.0
		features["f0_std_hz"] = 0.0
		features["jitter_local"] = 0.0

	if len(rms) > 1 and np.mean(rms) > 0:
		drms = np.abs(np.diff(rms))
		features["shimmer_local"] = float(np.mean(drms) / np.mean(rms))
	else:
		features["shimmer_local"] = 0.0

	features["rms_mean"] = _safe_mean(rms)
	features["zcr_mean"] = _safe_mean(zcr)
	features["spectral_centroid_mean"] = _safe_mean(centroid)
	features["spectral_bandwidth_mean"] = _safe_mean(bandwidth)
	features["spectral_rolloff_mean"] = _safe_mean(rolloff)

	features["mfcc_mean_0"] = float(mfcc[0].mean())
	features["mfcc_mean_1"] = float(mfcc[1].mean())
	features["mfcc_std_0"] = float(mfcc[0].std())
	features["mfcc_std_1"] = float(mfcc[1].std())

	return features


def extract_basic_audio_features_cached(filepath: str, sr: int = 16000) -> Dict[str, Any]:
	try:
		mtime = os.path.getmtime(filepath)
		key = (filepath, mtime, sr)
		if key in _AUDIO_FEATURE_CACHE:
			return _AUDIO_FEATURE_CACHE[key]
		feat = extract_basic_audio_features(filepath, sr=sr)
		_AUDIO_FEATURE_CACHE[key] = feat
		return feat
	except Exception:
		return extract_basic_audio_features(filepath, sr=sr)
