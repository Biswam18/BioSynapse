from typing import Dict, Any, List
from backend.utils.audio import extract_basic_audio_features_cached
from backend.utils.typing_behavior import extract_typing_features
from backend.utils.lifestyle import summarize_lifestyle


def combine_features(
	audio_path: str | None,
	typing_events: List[Dict[str, Any]] | None,
	lifestyle_logs: List[Dict[str, Any]] | None,
) -> Dict[str, float]:
	features: Dict[str, float] = {}

	if audio_path:
		features.update({k: float(v) for k, v in extract_basic_audio_features_cached(audio_path).items() if isinstance(v, (int, float))})

	if typing_events:
		features.update(extract_typing_features(typing_events))

	if lifestyle_logs:
		features.update(summarize_lifestyle(lifestyle_logs))

	return features
