from pydantic import BaseModel, Field
from typing import List, Optional, Dict


class TypingEvent(BaseModel):
	key: str
	timestamp_ms: int
	event: str = Field(description="down|up")


class LifestyleLog(BaseModel):
	date: str
	sleep_hours: Optional[float] = None
	steps: Optional[int] = None
	mood: Optional[int] = Field(default=None, ge=1, le=5)


class IngestPayload(BaseModel):
	typing_events: Optional[List[TypingEvent]] = None
	lifestyle_logs: Optional[List[LifestyleLog]] = None


class RiskScores(BaseModel):
	thyroid: float
	diabetes: float
	depression: float
	cognitive_fatigue: float
	health_index: float


class PredictResponse(BaseModel):
	message: str
	scores: RiskScores
	features: Optional[Dict[str, float]] = None
