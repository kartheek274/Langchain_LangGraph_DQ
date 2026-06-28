import pandas as pd
import numpy as np
import logging
from pathlib import Path
from src.config import SILVER_DIR, REPORTS_DIR
from src.dq_rules import DataQualityEngine
from src.anomaly_detector import AnomalyDetector
from src.langchain_agent.agent import DataQualityLangChainAgent

logger = logging.getLogger(__name__)

class TransformationLayer:
    """
    Silver Layer: Applies DQ rules, triggers LangChain Agent notifications with middleware,
    cleanses anomalies/nulls/duplicates, standardizes categories, and produces silver dataset.
    """
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.output_path = SILVER_DIR / "bigmart_cleaned_silver.csv"

    def run(self) -> pd.DataFrame:
        logger.info("--- Starting Layer 2: Transformation Layer (Silver) ---")
        
        # 1. Run Data Quality Checks
        dq_engine = DataQualityEngine(self.df)
        raw_dq_metrics = dq_engine.run_all_checks()
        logger.info(f"DQ Checks Output: {raw_dq_metrics}")

        # 2. Run Anomaly Detection
        anomaly_detector = AnomalyDetector(self.df)
        anomaly_metrics = anomaly_detector.analyze_anomalies()
        logger.info(f"Anomaly Detection Output: {anomaly_metrics}")

        # 3. Trigger LangChain AI Agent (Notifications, Structured Output, Middleware)
        valid_cols = list(self.df.columns)
        agent = DataQualityLangChainAgent(valid_columns=valid_cols)
        notification = agent.process_dq_audit_and_notify(raw_dq_metrics, anomaly_metrics)
        
        # Save structured alert report
        report_file = REPORTS_DIR / "dq_anomaly_agent_notification.json"
        with open(report_file, "w") as f:
            if hasattr(notification, 'model_dump_json'):
                f.write(notification.model_dump_json(indent=2))
            else:
                import json
                f.write(json.dumps(notification, indent=2, default=str))
        logger.info(f"LangChain Structured Notification saved at: {report_file}")

        # 4. Perform Transformations & Data Cleaning
        cleaned_df = self.df.copy()

        # Deduplication
        cleaned_df = cleaned_df.drop_duplicates()

        # Categorical Standardization for Item_Fat_Content
        fat_content_map = {
            'LF': 'Low Fat',
            'low fat': 'Low Fat',
            'reg': 'Regular'
        }
        cleaned_df['Item_Fat_Content'] = cleaned_df['Item_Fat_Content'].replace(fat_content_map)

        # Impute missing Item_Weight by Item_Type median
        cleaned_df['Item_Weight'] = cleaned_df['Item_Weight'].fillna(
            cleaned_df.groupby('Item_Type')['Item_Weight'].transform('median')
        )

        # Impute missing Outlet_Size by Outlet_Type mode
        mode_outlet_size = cleaned_df.groupby('Outlet_Type')['Outlet_Size'].agg(lambda x: x.mode()[0] if not x.mode().empty else 'Medium')
        cleaned_df['Outlet_Size'] = cleaned_df.apply(
            lambda row: mode_outlet_size[row['Outlet_Type']] if pd.isna(row['Outlet_Size']) else row['Outlet_Size'],
            axis=1
        )

        # Impute 0 values in Item_Visibility with Item_Type mean
        visibility_mean = cleaned_df[cleaned_df['Item_Visibility'] > 0].groupby('Item_Type')['Item_Visibility'].mean()
        cleaned_df['Item_Visibility'] = cleaned_df.apply(
            lambda row: visibility_mean[row['Item_Type']] if row['Item_Visibility'] == 0 else row['Item_Visibility'],
            axis=1
        )

        # Flag ML anomalies using Isolation Forest
        cleaned_df['is_anomaly'] = anomaly_detector.detect_isolation_forest(["Item_MRP", "Item_Outlet_Sales", "Item_Visibility"])

        # Save Cleaned Silver Dataset
        cleaned_df.to_csv(self.output_path, index=False)
        logger.info(f"Silver Layer cleaned dataset saved at: {self.output_path} (Shape: {cleaned_df.shape})")
        
        return cleaned_df
