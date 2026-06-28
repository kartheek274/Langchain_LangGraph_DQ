import pandas as pd
import logging
from pathlib import Path
from src.github_reader import read_dataset
from src.config import BRONZE_DIR

logger = logging.getLogger(__name__)

class SourceLayer:
    """
    Bronze Layer: Responsible for raw data ingestion from GitHub/local source,
    schema validation, and persistent archiving of raw datasets.
    """
    def __init__(self, github_url: str = None):
        self.github_url = github_url
        self.output_path = BRONZE_DIR / "bigmart_raw_bronze.csv"

    def run(self) -> pd.DataFrame:
        logger.info("--- Starting Layer 1: Source Layer (Bronze) ---")
        df = read_dataset(github_url=self.github_url)
        
        # Save raw immutable copy in Bronze storage
        df.to_csv(self.output_path, index=False)
        logger.info(f"Bronze Layer raw dataset archived at: {self.output_path}")
        return df
