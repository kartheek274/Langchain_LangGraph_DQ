import pandas as pd
import logging
from pathlib import Path
from src.config import GOLD_DIR

logger = logging.getLogger(__name__)

class AnalyticsLayer:
    """
    Gold Layer: Generates business aggregated datasets, KPIs, and analytical summary tables ready for BI & reporting.
    """
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()

    def run(self) -> dict:
        logger.info("--- Starting Layer 3: Analytics Layer (Gold) ---")

        # 1. Outlet Performance Aggregation
        outlet_summary = self.df.groupby(['Outlet_Type', 'Outlet_Location_Type']).agg(
            total_sales=('Item_Outlet_Sales', 'sum'),
            average_sales=('Item_Outlet_Sales', 'mean'),
            total_items=('Item_Identifier', 'count'),
            anomaly_count=('is_anomaly', 'sum')
        ).reset_index()

        # 2. Item Type Performance Aggregation
        item_summary = self.df.groupby('Item_Type').agg(
            total_revenue=('Item_Outlet_Sales', 'sum'),
            avg_mrp=('Item_MRP', 'mean'),
            avg_visibility=('Item_Visibility', 'mean')
        ).reset_index().sort_values(by='total_revenue', ascending=False)

        # Save Gold Datasets
        outlet_gold_path = GOLD_DIR / "outlet_performance_gold.csv"
        item_gold_path = GOLD_DIR / "item_analytics_gold.csv"

        outlet_summary.to_csv(outlet_gold_path, index=False)
        item_summary.to_csv(item_gold_path, index=False)

        logger.info(f"Gold Layer aggregated outlet table saved at: {outlet_gold_path}")
        logger.info(f"Gold Layer aggregated item table saved at: {item_gold_path}")

        return {
            "outlet_summary": outlet_summary,
            "item_summary": item_summary
        }
