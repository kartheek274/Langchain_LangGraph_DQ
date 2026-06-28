import pandas as pd
import urllib.request
import logging
from pathlib import Path
from src.config import LOCAL_BIGMART_PATH, GITHUB_RAW_URL

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def read_dataset(github_url: str = None, local_fallback: Path = LOCAL_BIGMART_PATH) -> pd.DataFrame:
    """
    Reads the BigMart Sales CSV dataset from a GitHub raw URL or local fallback.
    """
    url = github_url or GITHUB_RAW_URL
    logger.info(f"Attempting to load dataset from GitHub URL: {url}")
    
    try:
        # Try reading directly from GitHub URL
        df = pd.read_csv(url)
        logger.info(f"Successfully loaded dataset from GitHub! Shape: {df.shape}")
        return df
    except Exception as e:
        logger.warning(f"Could not load from GitHub URL ({e}). Falling back to local dataset at: {local_fallback}")
        if local_fallback and Path(local_fallback).exists():
            df = pd.read_csv(local_fallback)
            logger.info(f"Successfully loaded local dataset! Shape: {df.shape}")
            return df
        else:
            raise FileNotFoundError(f"Neither GitHub URL nor local file {local_fallback} could be loaded.")
