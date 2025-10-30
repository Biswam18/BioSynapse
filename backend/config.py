import os
import logging
from dotenv import load_dotenv

# Load .env if present
load_dotenv()

logger = logging.getLogger("biosynapse.config")

# Settings
DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./biosynapse.db")
MODEL_PATH: str | None = os.getenv("MODEL_PATH")
MODEL_FEATURES_PATH: str | None = os.getenv("MODEL_FEATURES_PATH")
ALLOWED_ORIGINS: str = os.getenv("ALLOWED_ORIGINS", "*")


def log_effective_config():
	logger.info("DATABASE_URL set: %s", "mysql" if DATABASE_URL.startswith("mysql+") else ("sqlite" if DATABASE_URL.startswith("sqlite") else "other"))
	if MODEL_PATH:
		if not os.path.exists(MODEL_PATH):
			logger.warning("MODEL_PATH set but file not found: %s", MODEL_PATH)
		else:
			logger.info("MODEL_PATH loaded: %s", MODEL_PATH)
	if MODEL_FEATURES_PATH:
		if not os.path.exists(MODEL_FEATURES_PATH):
			logger.warning("MODEL_FEATURES_PATH set but file not found: %s", MODEL_FEATURES_PATH)
