from fastapi import APIRouter
from backend.schemas import IngestPayload

router = APIRouter(prefix="/ingest", tags=["ingest"])


@router.post("")
async def ingest(payload: IngestPayload):
	# Placeholder: in future, persist to DB and return IDs
	return {"received": True, "typing_events": len(payload.typing_events or []), "lifestyle_logs": len(payload.lifestyle_logs or [])}
