# BioSynapse: AI-Driven Early Disease Prediction

## Quick Audio Test
- Record a 5s WAV and post to API (PowerShell):
```powershell
python scripts/record_audio.py --out sample.wav --duration 5 --post --backend http://localhost:8000
```
- Or just record and upload via dashboard file uploader:
```powershell
python scripts/record_audio.py --out sample.wav --duration 5
```

BioSynapse predicts early indicators of disease or mental fatigue using multimodal signals: voice, typing behavior, and lifestyle logs. It extracts micro-biomarkers, correlates modalities, and generates risk insights with a FastAPI backend and a Streamlit dashboard.

## Quick Test
- Generate typing events (Windows PowerShell):
```powershell
python scripts/generate_typing_events.py --num_keys 60 --base_interval_ms 180 --jitter_ms 70 --out typing_events.json
```
- Call API (PowerShell) without audio:
```powershell
$body = @{ typing_events_json = Get-Content -Raw -Path .\typing_events.json }
Invoke-RestMethod -Uri http://localhost:8000/predict/risk -Method Post -Body $body
```
- Or test via dashboard: `streamlit run dashboard/app.py` and paste the JSON into the Typing Events box.

## Features
- Voice biomarker analysis (F0, jitter/shimmer proxies, spectral rolloff/bandwidth, tempo, MFCCs)
- Typing behavior analytics (interkey cadence, hold/flight times, outlier rate)
- Lifestyle correlation (sleep/activity logs)
- Multi-disease risk scoring (baseline model; extendable)
- Interactive dashboard (Plotly/Streamlit) with drift notifications
- Optional persistence to MySQL/SQLite for historical trends

## Tech Stack
- Python, FastAPI, Streamlit
- NumPy, Pandas, scikit-learn, XGBoost, Librosa
- MySQL (recommended) via SQLAlchemy + PyMySQL; SQLite supported for quick start

## Quickstart (Windows PowerShell)
```powershell
python -m venv .venv
. .venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Optional MySQL DSN
$env:DATABASE_URL = "mysql+pymysql://user:password@localhost:3306/biosynapse"

# Backend
uvicorn backend.main:app --reload --port 8000

# Dashboard
streamlit run dashboard/app.py
```

## Persistence and History
- Tables auto-create on startup for development. For production, use migrations (Alembic) if needed.
- Endpoints:
  - POST `/records/save?session_id=optional`: body `{ scores: {}, features: {}, health_index: 0.0, comment?: string }`
  - GET `/records/history?session_id=optional&limit=50`
- In the Streamlit app:
  - Provide a `Session ID` to segment history.
  - Check `Save analysis to database` before Analyze to persist results.
  - Click `Load History from DB` to populate charts with stored analyses.

## Structure
```
backend/
  main.py                # FastAPI app (+table auto-create on startup)
  schemas.py             # Pydantic models
  db.py                  # SQLAlchemy engine (MySQL via PyMySQL or SQLite fallback)
  routers/
    predict.py           # /predict/risk
    ingest.py            # /ingest
    records.py           # /records/save, /records/history
  services/              # Feature extraction, risk scoring
  utils/                 # Modality-specific helpers
  models/
    model_interface.py   # BaselineRiskModel
    tables.py            # SQLAlchemy models (AnalysisRecord)

dashboard/
  app.py                 # Streamlit dashboard
```

## Environment
- Set `DATABASE_URL` for MySQL, e.g. `mysql+pymysql://user:pass@host:3306/dbname`.
- Default DB if unset: SQLite file `biosynapse.db` in project root.
- Configure Streamlit via `.streamlit/config.toml` (optional).

## Authentication (optional)
- Register (PowerShell):
```powershell
$payload = @{ username = "alice"; password = "StrongPass123" } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:8000/auth/register -Method Post -Body $payload -ContentType 'application/json'
```
- Login to retrieve `api_key`:
```powershell
$payload = @{ username = "alice"; password = "StrongPass123" } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:8000/auth/login -Method Post -Body $payload -ContentType 'application/json'
```
- Use `api_key` as `Authorization: Bearer <api_key>` when calling:
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/records/history?session_id=myweek" -Headers @{ Authorization = "Bearer <api_key>" }
```
- In the dashboard, open Authentication expander and paste API Token.

## Docker (optional)
- Build and run all services:
```bash
docker compose up --build
```
- Backend: http://localhost:8000
- Dashboard: http://localhost:8501
- MySQL DSN inside backend: mysql+pymysql://biosyn:strong_password@db:3306/biosynapse
- MySQL exposed on host port 3306 with credentials in compose file (dev only).

## Training Stub
- Export CSV from dashboard (Download CSV button). Add a target column `target_health_index` manually (e.g., curated labels or proxy from outcomes).
- Train:
```bash
python scripts/train_baseline.py --data biosynapse_history.csv --out models/baseline_model.joblib
```
- Note: This is a placeholder. Replace targets and pipeline as your dataset evolves. You can then wire the saved model into the API predict flow.

## Serve a trained model (optional)
- Train and save a model (see Training Stub). Set an environment variable so the API uses it:
```powershell
$env:MODEL_PATH = "D:\\Project3\\models\\baseline_model.joblib"
uvicorn backend.main:app --reload --port 8000
```
- In Docker Compose, you can mount the model and set `MODEL_PATH` via environment.
- If `MODEL_PATH` is unset or invalid, the API falls back to the heuristic baseline model.

## Testing
- Run unit tests (PowerShell):
```powershell
pytest -q
```
- Audio tests will auto-skip if audio dependencies are unavailable.

## Disclaimer
This is a research project and not a medical device. Do not use for diagnosis or treatment.

# Model Feature Schema
- The training stub now saves an ordered feature list next to the model at `<model>.features.json`.
- The API will auto-detect this file. Alternatively, set:
```powershell
$env:MODEL_PATH = "D:\\Project3\\models\\baseline_model.joblib"
$env:MODEL_FEATURES_PATH = "D:\\Project3\\models\\baseline_model.joblib.features.json"
uvicorn backend.main:app --reload --port 8000
```
- Missing features are filled with 0.0; extra features are ignored when a schema is provided.
