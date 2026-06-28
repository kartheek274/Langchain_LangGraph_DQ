import os
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
BRONZE_DIR = DATA_DIR / "bronze"
SILVER_DIR = DATA_DIR / "silver"
GOLD_DIR = DATA_DIR / "gold"
REPORTS_DIR = BASE_DIR / "reports"

# Ensure directories exist
for path in [BRONZE_DIR, SILVER_DIR, GOLD_DIR, REPORTS_DIR]:
    path.mkdir(parents=True, exist_ok=True)

# Default dataset path fallback
LOCAL_BIGMART_PATH = Path(r"C:\kartheek\Krish\Langchain-V1-Crash-Course-main\BigMart Sales.csv")

# Example public GitHub raw CSV URL (can be overridden by user)
GITHUB_RAW_URL = "https://raw.githubusercontent.com/kartheek274/MLops/main/BigMart%20Sales.csv"

# LLM Configurations
DEFAULT_MODEL_PROVIDER = os.getenv("LLM_PROVIDER", "groq") # groq, openai, google, mock
DEFAULT_MODEL_NAME = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
