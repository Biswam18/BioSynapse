import json
import time
import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

st.set_page_config(page_title="BioSynapse Dashboard", layout="wide")

# Theme fixed to Light (no toggle)

# Clean styles + subtle health pulse inside header
st.markdown(
	"""
	<style>
		:root { --bg-card: rgba(255,255,255,0.78); --bg-muted: rgba(246,249,252,0.78); --border: #e6eef5; --text: #0f172a; --grad-1: #0ea5e9; --grad-2: #22d3ee; --grad-3: #a78bfa; }
		html, body, [class^="block-container"] { font-family: "Inter", ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial; }
		.header { position: relative; padding: 24px 26px; border-radius: 16px; background: linear-gradient(135deg, var(--grad-1) 0%, var(--grad-2) 45%, var(--grad-3) 100%); color: white; margin: 8px 0 18px 0; box-shadow: 0 10px 28px rgba(34,211,238,0.22); overflow: hidden; }
		.header h1 { margin: 0; font-size: 30px; letter-spacing: 0.1px; }
		.header p { margin: 8px 0 0 0; opacity: 0.96; }
		.kpi-card { padding: 18px 20px; border: 1px solid var(--border); border-radius: 16px; background: var(--bg-card); backdrop-filter: blur(8px); box-shadow: 0 6px 18px rgba(2,6,23,0.05); }
		.section-title { font-weight: 800; margin: 6px 0 12px 0; color: var(--text); }
		.empty { border: 1px dashed #cbd5e1; border-radius: 16px; padding: 22px; text-align: center; color: #475569; background: var(--bg-muted); }
		.stButton>button { background: linear-gradient(135deg, #4f46e5 0%, #06b6d4 100%); color: #fff; border: 0; border-radius: 12px; padding: 10px 16px; box-shadow: 0 10px 18px rgba(6,182,212,0.2); font-weight: 700; }
		.stTabs [data-baseweb="tab"] { background: var(--bg-card); border-radius: 12px; padding: 8px 14px; border: 1px solid var(--border); }
		textarea, .stTextInput>div>div>input { border-radius: 12px !important; }
		/* Subtle health pulse badge */
		@keyframes pulseRing { 0% { transform: scale(0.6); opacity: 0.6;} 70%{ transform: scale(1.3); opacity: 0;} 100%{ transform: scale(1.3); opacity: 0;} }
		.pulse { position: absolute; right: 18px; top: 18px; display: inline-flex; align-items: center; gap: 8px; }
		.pulse .ring { position: absolute; inset: -6px; border-radius: 9999px; background: radial-gradient(circle at center, rgba(255,255,255,0.8), rgba(255,255,255,0)); animation: pulseRing 1.8s ease-out infinite; }
		.pulse .icon { position: relative; z-index: 1; font-size: 18px; filter: drop-shadow(0 2px 6px rgba(0,0,0,0.18)); }
		/* Hide any stray top-level text input under the header */
		[data-testid="stTextInput"] { display: none !important; }
		.kpi-card [data-testid="stTextInput"], .stSidebar [data-testid="stTextInput"] { display: flex !important; }
		/* Light theme app background */
		.stApp { background: linear-gradient(180deg, #e6eef7 0%, #edf2f7 100%) !important; }
	</style>
	""",
	unsafe_allow_html=True,
)

st.markdown(
	"""
	<style>
		html, body { overflow-x: hidden; scroll-behavior: smooth; }
		.block-container { padding-top: 8px !important; }
		@media (max-width: 640px){ .header { margin: 12px 0 18px 0; } }
	</style>
	""",
	unsafe_allow_html=True,
)

# Sidebar: Advanced only (Light theme locked)
with st.sidebar:
	st.markdown("### Advanced")
	with st.expander("Authentication (optional)"):
		api_token = st.text_input("API Token", type="password")
		st.caption("Create via /auth/register then paste api_key")
	session_id = st.text_input("Session ID (optional)")
	# Sensitivity slider to adjust risk scores client-side
	sensitivity = st.slider("Sensitivity", min_value=0.5, max_value=2.0, value=1.2, step=0.1, help="Scale risk scores to be more/less sensitive to anomalies")
	# Client-side thresholds for anomaly decision
	risk_alert_threshold = st.slider("Risk alert threshold", 0, 100, 35, 1, help="Show alert if any risk score ≥ this value")
	min_health_index = st.slider("Min health index", 0, 100, 65, 1, help="Show alert if health index < this value")

# Header with subtle pulse
st.markdown(
	"""
	<div class="header">
		<div class="pulse"><span class="ring"></span><span class="icon">❤️</span></div>
		<h1>BioSynapse: Early Health Insights</h1>
		<p>Multimodal early‑risk analytics across voice, typing, and lifestyle.</p>
	</div>
	""",
	unsafe_allow_html=True,
)

backend_url = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
if "history" not in st.session_state: st.session_state["history"] = []
if "typing_text" not in st.session_state: st.session_state["typing_text"] = ""
if "lifestyle_text" not in st.session_state: st.session_state["lifestyle_text"] = ""

# Centered input form
left, main, right = st.columns([1,2,1])
with main:
    st.markdown("""
      <div style='padding:30px 34px 27px 34px;background:rgba(255,255,255,0.76);border-radius:20px;box-shadow:0 6px 38px 0 rgba(34,211,238,0.11);backdrop-filter:blur(22px);margin:0 0 28px 0;border:1.3px solid #e2eaf2;max-width:520px;display:flex;gap:18px;flex-direction:row;align-items:flex-start;'>
         <div style='font-size:32px;line-height:1.0;margin-right:18px;margin-top:4px;opacity:0.92;user-select:none;'>🩺</div>
         <div style='flex:1;'>
           <div style='font-weight:800;margin-bottom:2px;font-size:1.12rem;'>Get started</div>
    """, unsafe_allow_html=True)
    audio_file = st.file_uploader("Voice sample (optional)", type=["wav","mp3","m4a"])
    col_text, col_btn = st.columns([3,1])
    with col_text:
        st.session_state["typing_text"] = st.text_area("Typing events (optional)", value=st.session_state.get("typing_text",""), placeholder="Paste events or use Sample →", height=140)
    with col_btn:
        if st.button("Sample"):
            demo=[{"key":"a","timestamp_ms":1000,"event":"down"},{"key":"a","timestamp_ms":1100,"event":"up"},{"key":"b","timestamp_ms":1280,"event":"down"},{"key":"b","timestamp_ms":1400,"event":"up"}]
            st.session_state["typing_text"]=json.dumps(demo,indent=2)
    st.session_state["lifestyle_text"] = st.text_area("Lifestyle logs (optional)", value=st.session_state.get("lifestyle_text",""), placeholder='[{"date":"2025-10-30","sleep_hours":7.2,"steps":6200,"mood":4}]', height=110)
    col_opts, col_an = st.columns([1,1])
    with col_opts: save_to_db = st.checkbox("Save to database")
    with col_an: analyze = st.button("Analyze", type="primary", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown(
		"""
		<style>
		.ecg { height: 56px; }
		.ecg path {
			fill: none; stroke: #22d3ee; stroke-width: 2.2;
			stroke-linejoin: round; stroke-linecap: round;
			stroke-dasharray: 180 600; animation: dash 2.2s linear infinite;
		}
		@keyframes dash { to { stroke-dashoffset: -780; } }
		</style>
		<div style='margin:-6px 0 18px 0; display:flex; justify-content:center;'>
			<svg class='ecg' viewBox='0 0 400 60' preserveAspectRatio='none'>
				<path d='M0 30 L40 30 L55 30 L65 10 L75 45 L85 18 L100 30 L160 30 L175 30 L185 8 L198 52 L210 20 L228 30 L300 30 L315 30 L327 12 L338 48 L349 18 L365 30 L400 30'/>
			</svg>
		</div>
		""",
		unsafe_allow_html=True,
	)

# Submit
typing_json = st.session_state.get("typing_text") or ""
lifestyle_json = st.session_state.get("lifestyle_text") or ""
if analyze:
	files={}; data={}
	if audio_file is not None: files["audio"]=(audio_file.name,audio_file.getvalue())
	if typing_json: data["typing_events_json"]=typing_json
	if lifestyle_json: data["lifestyle_logs_json"]=lifestyle_json
	with st.spinner("Computing risk scores..."):
		resp=requests.post(f"{backend_url}/predict/risk", data=data, files=files if files else None)
		if resp.ok:
			res=resp.json()
			scores_raw = res.get("scores",{}) or {}
			# Apply sensitivity scaling on numeric scores
			scaled_scores = {}
			for k,v in scores_raw.items():
				if isinstance(v,(int,float)):
					val = max(0, min(100, v * sensitivity))
					scaled_scores[k] = val
				else:
					scaled_scores[k] = v
			# Decide anomaly client-side
			health_index = scaled_scores.get("health_index") if isinstance(scaled_scores.get("health_index"),(int,float)) else None
			others = {k:v for k,v in scaled_scores.items() if k != "health_index" and isinstance(v,(int,float))}
			anomaly = any(v >= risk_alert_threshold for v in others.values()) or (health_index is not None and health_index < min_health_index)
			if anomaly:
				st.warning("Potential anomaly detected based on current thresholds.")
			else:
				st.success("No early anomaly detected based on current signals.")
			item={"ts":time.time(),"created_at":None,"scores":scaled_scores,"features":res.get("features",{})}
			st.session_state["history"].append(item)
			if save_to_db:
				payload={"scores":item["scores"],"features":item["features"],"health_index":item["scores"].get("health_index")}
				try: requests.post(f"{backend_url}/records/save", params={"session_id":None}, json=payload)
				except Exception: pass
		else:
			try: st.error(resp.json())
			except Exception: st.error(f"Request failed: {resp.status_code}")
