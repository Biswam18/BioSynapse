from fastapi import APIRouter, Depends, Header
from sqlalchemy.orm import Session
from typing import Optional, List, Dict, Any
from backend.db import get_db
from backend.models.tables import AnalysisRecord, ThresholdSetting, User

router = APIRouter(prefix="/records", tags=["records"])


def _get_user_from_token(db: Session, authorization: Optional[str]) -> Optional[User]:
	if not authorization:
		return None
	token = authorization.replace("Bearer", "").strip()
	if not token:
		return None
	return db.query(User).filter(User.api_key == token).first()


@router.post("/save")
async def save_record(
	payload: Dict[str, Any],
	session_id: Optional[str] = None,
	db: Session = Depends(get_db),
	authorization: Optional[str] = Header(default=None, alias="Authorization"),
):
	user = _get_user_from_token(db, authorization)
	rec = AnalysisRecord(
		user_id=user.id if user else None,
		session_id=session_id,
		comment=payload.get("comment"),
		health_index=payload.get("health_index"),
		scores=payload.get("scores", {}),
		features=payload.get("features", {}),
	)
	db.add(rec)
	db.commit()
	db.refresh(rec)
	return {"id": rec.id, "created_at": rec.created_at.isoformat()}


@router.get("/history")
async def history(
	session_id: Optional[str] = None,
	limit: int = 50,
	db: Session = Depends(get_db),
	authorization: Optional[str] = Header(default=None, alias="Authorization"),
):
	user = _get_user_from_token(db, authorization)
	q = db.query(AnalysisRecord)
	if user:
		q = q.filter(AnalysisRecord.user_id == user.id)
	if session_id:
		q = q.filter(AnalysisRecord.session_id == session_id)
	recs = (
		q.order_by(AnalysisRecord.id.desc())
		.limit(min(200, max(1, limit)))
		.all()
	)
	return [
		{
			"id": r.id,
			"created_at": r.created_at.isoformat() if r.created_at else None,
			"session_id": r.session_id,
			"comment": r.comment,
			"health_index": r.health_index,
			"scores": r.scores,
			"features": r.features,
		}
		for r in recs[::-1]
	]


@router.get("/thresholds")
async def get_thresholds(session_id: str, db: Session = Depends(get_db)):
	row = db.query(ThresholdSetting).filter(ThresholdSetting.session_id == session_id).first()
	if not row:
		return {
			"session_id": session_id,
			"fatigue_increase_pct": 20,
			"health_drop_abs": 15,
			"depression_increase_pct": 25,
		}
	return {
		"session_id": row.session_id,
		"fatigue_increase_pct": row.fatigue_increase_pct,
		"health_drop_abs": row.health_drop_abs,
		"depression_increase_pct": row.depression_increase_pct,
	}


@router.post("/thresholds")
async def set_thresholds(
	session_id: str,
	payload: Dict[str, int],
	db: Session = Depends(get_db),
):
	row = db.query(ThresholdSetting).filter(ThresholdSetting.session_id == session_id).first()
	if not row:
		row = ThresholdSetting(
			session_id=session_id,
			fatigue_increase_pct=int(payload.get("fatigue_increase_pct", 20)),
			health_drop_abs=int(payload.get("health_drop_abs", 15)),
			depression_increase_pct=int(payload.get("depression_increase_pct", 25)),
		)
		db.add(row)
	else:
		row.fatigue_increase_pct = int(payload.get("fatigue_increase_pct", row.fatigue_increase_pct))
		row.health_drop_abs = int(payload.get("health_drop_abs", row.health_drop_abs))
		row.depression_increase_pct = int(payload.get("depression_increase_pct", row.depression_increase_pct))
	db.commit()
	return {"ok": True}
