"""
config/settings.py
Central configuration — all modules import from here.
Reads secrets from .env file automatically.
"""

import os
from dotenv import load_dotenv

load_dotenv()  # reads .env from project root

# ── Paths ──────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH  = os.path.join(DATA_DIR, "sentinel.db")

# ── Reddit API ─────────────────────────────────────────────────────────
REDDIT_CLIENT_ID     = os.getenv("REDDIT_CLIENT_ID", "")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET", "")
REDDIT_USER_AGENT    = os.getenv("REDDIT_USER_AGENT", "agentic-sentinel/1.0")

# ── Gemini ─────────────────────────────────────────────────
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# ── HuggingFace ────────────────────────────────────────────────────────
HF_TOKEN = os.getenv("HF_TOKEN", "")
# Model used for safety scoring in Bucket 3
HF_MODEL = "distilbert-base-uncased-finetuned-sst-2-english"

# ── Subreddits to search ───────────────────────────────────────────────
TARGET_SUBREDDITS = ["india", "AskIndia", "medicine", "pharmacy", "IndianMedicalAssociation"]

# ── Score thresholds ───────────────────────────────────────────────────
SCORE_HIGH_THRESHOLD   = 0.75   # → Known / Novel Signal
SCORE_MEDIUM_THRESHOLD = 0.45   # → Review
# Below 0.45 → Low Concern

# ── Signal labels ──────────────────────────────────────────────────────
LABEL_KNOWN_SIGNAL  = "Known Signal"
LABEL_NOVEL_SIGNAL  = "Novel Signal"
LABEL_LOW_CONCERN   = "Low Concern"
