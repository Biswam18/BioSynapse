from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, DateTime, JSON, String, Float, func, UniqueConstraint

Base = declarative_base()


class User(Base):
	__tablename__ = "users"

	id = Column(Integer, primary_key=True, autoincrement=True)
	created_at = Column(DateTime, nullable=False, server_default=func.now())
	username = Column(String(64), nullable=False, unique=True)
	password_hash = Column(String(128), nullable=False)
	api_key = Column(String(64), nullable=False, unique=True)


class AnalysisRecord(Base):
	__tablename__ = "analysis_records"

	id = Column(Integer, primary_key=True, autoincrement=True)
	created_at = Column(DateTime, nullable=False, server_default=func.now())
	user_id = Column(Integer, nullable=True)
	session_id = Column(String(64), nullable=True)
	comment = Column(String(255), nullable=True)

	health_index = Column(Float, nullable=True)
	scores = Column(JSON, nullable=False)
	features = Column(JSON, nullable=True)


class ThresholdSetting(Base):
	__tablename__ = "threshold_settings"
	__table_args__ = (UniqueConstraint("session_id", name="uq_thresholds_session"),)

	id = Column(Integer, primary_key=True, autoincrement=True)
	session_id = Column(String(64), nullable=False)
	created_at = Column(DateTime, nullable=False, server_default=func.now())
	updated_at = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())

	fatigue_increase_pct = Column(Integer, nullable=False, default=20)
	health_drop_abs = Column(Integer, nullable=False, default=15)
	depression_increase_pct = Column(Integer, nullable=False, default=25)
