from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from tempfile import NamedTemporaryFile
from typing import Optional
from backend.schemas import PredictResponse, RiskScores
from backend.services.feature_service import combine_features
from backend.models.model_interface import BaselineRiskModel
from backend.models.model_loader import LearnedRiskModel
import json
import os

router = APIRouter(prefix="/predict", tags=["predict"])

_MODEL_PATH = os.getenv("MODEL_PATH")
_MODEL_FEATURES_PATH = os.getenv("MODEL_FEATURES_PATH")
_LEARNED_MODEL = None
if _MODEL_PATH and os.path.exists(_MODEL_PATH):
	try:
		_LEARNED_MODEL = LearnedRiskModel(_MODEL_PATH, features_path=_MODEL_FEATURES_PATH)
	except Exception:
		_LEARNED_MODEL = None

_MAX_AUDIO_BYTES = 15 * 1024 * 1024  # 15MB cap
_ALLOWED_AUDIO_TYPES = {
	"audio/wav", "audio/x-wav",
	"audio/mpeg", "audio/mp3",
	"audio/m4a", "audio/x-m4a", "audio/mp4",
}


def _parse_json_field(name: str, raw: Optional[str]):
	if not raw:
		return None
	try:
		val = json.loads(raw)
		if not isinstance(val, (list, dict)):
			raise ValueError("must be list or dict")
		return val
	except Exception as e:
		raise HTTPException(status_code=400, detail={"field": name, "error": f"invalid JSON: {e}"})


@router.post("/risk", response_model=PredictResponse)
async def predict_risk(
	audio: Optional[UploadFile] = File(default=None),
	typing_events_json: Optional[str] = Form(default=None),
	lifestyle_logs_json: Optional[str] = Form(default=None),
):
	# Validate and save audio if provided
	audio_path = None
	if audio is not None:
		ctype = (audio.content_type or "").lower()
		if ctype and ctype not in _ALLOWED_AUDIO_TYPES:
			raise HTTPException(status_code=400, detail={"field": "audio", "error": f"unsupported content-type {ctype}"})
		content = await audio.read()
		if len(content) > _MAX_AUDIO_BYTES:
			raise HTTPException(status_code=400, detail={"field": "audio", "error": "file too large (max 15MB)"})
		with NamedTemporaryFile(delete=False, suffix=f"_{audio.filename}") as tmp:
			tmp.write(content)
			audio_path = tmp.name

	# Parse JSON fields safely
	typing_events = _parse_json_field("typing_events_json", typing_events_json)
	lifestyle_logs = _parse_json_field("lifestyle_logs_json", lifestyle_logs_json)

	# Optional lightweight caps
	if isinstance(typing_events, list) and len(typing_events) > 5000:
		raise HTTPException(status_code=400, detail={"field": "typing_events_json", "error": "too many events (max 5000)"})
	if isinstance(lifestyle_logs, list) and len(lifestyle_logs) > 3650:
		raise HTTPException(status_code=400, detail={"field": "lifestyle_logs_json", "error": "too many logs (max ~10y daily)"})

	features = combine_features(audio_path, typing_events, lifestyle_logs)

	if _LEARNED_MODEL is not None:
		scores = _LEARNED_MODEL.predict(features)
	else:
		model = BaselineRiskModel()
		scores = model.predict(features)

	message = ""
	if scores["cognitive_fatigue"] > 0.5:
		message = "Indicators suggest mild cognitive fatigue."
	else:
		message = "No early anomaly detected based on current signals."

	return PredictResponse(
		message=message,
		scores=RiskScores(**scores),
		features={k: float(v) for k, v in features.items() if isinstance(v, (int, float))},
	)
