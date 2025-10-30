from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Dict
import hashlib
import secrets
from backend.db import get_db
from backend.models.tables import User

router = APIRouter(prefix="/auth", tags=["auth"])


def _hash_password(password: str) -> str:
	return hashlib.sha256(password.encode("utf-8")).hexdigest()


@router.post("/register")
async def register(payload: Dict[str, str], db: Session = Depends(get_db)):
	username = (payload.get("username") or "").strip()
	password = payload.get("password") or ""
	if not username or not password:
		raise HTTPException(status_code=400, detail="username and password required")
	if db.query(User).filter(User.username == username).first():
		raise HTTPException(status_code=409, detail="username already exists")
	api_key = secrets.token_hex(16)
	user = User(username=username, password_hash=_hash_password(password), api_key=api_key)
	db.add(user)
	db.commit()
	db.refresh(user)
	return {"api_key": api_key}


@router.post("/login")
async def login(payload: Dict[str, str], db: Session = Depends(get_db)):
	username = (payload.get("username") or "").strip()
	password = payload.get("password") or ""
	user = db.query(User).filter(User.username == username).first()
	if not user or user.password_hash != _hash_password(password):
		raise HTTPException(status_code=401, detail="invalid credentials")
	return {"api_key": user.api_key}
