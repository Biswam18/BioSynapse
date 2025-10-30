from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from backend.routers.predict import router as predict_router
from backend.routers.ingest import router as ingest_router
from backend.routers.records import router as records_router
from backend.routers.auth import router as auth_router
from backend.db import engine
from backend.models.tables import Base
import time
import logging
from backend import config

logger = logging.getLogger("biosynapse")
logging.basicConfig(level=logging.INFO)

app = FastAPI(title="BioSynapse API", version="0.1.0")

origins = [o.strip() for o in (config.ALLOWED_ORIGINS or "").split(",") if o.strip()] or ["*"]
app.add_middleware(
	CORSMiddleware,
	allow_origins=origins,
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

# Auto-create tables (for dev). For production, prefer Alembic migrations.
@app.on_event("startup")
async def on_startup():
	Base.metadata.create_all(bind=engine)
	config.log_effective_config()


@app.middleware("http")
async def add_timing_logging(request: Request, call_next):
	start = time.perf_counter()
	response = await call_next(request)
	dur_ms = (time.perf_counter() - start) * 1000.0
	logger.info("%s %s -> %s (%.1f ms)", request.method, request.url.path, response.status_code, dur_ms)
	return response

app.include_router(auth_router)
app.include_router(predict_router)
app.include_router(ingest_router)
app.include_router(records_router)


@app.get("/health")
async def health_check():
	return {"status": "ok"}
