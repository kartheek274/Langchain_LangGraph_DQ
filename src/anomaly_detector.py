import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from typing import Dict, Any, List

class AnomalyDetector:
    """
    Detects statistical and machine learning anomalies in numerical sales features.
    """
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()

    def detect_iqr_outliers(self, column: str, factor: float = 1.5) -> pd.Series:
        if column not in self.df.columns:
            return pd.Series(False, index=self.df.index)
        Q1 = self.df[column].quantile(0.25)
        Q3 = self.df[column].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - (factor * IQR)
        upper_bound = Q3 + (factor * IQR)
        return (self.df[column] < lower_bound) | (self.df[column] > upper_bound)

    def detect_isolation_forest(self, features: List[str], contamination: float = 0.02) -> pd.Series:
        valid_features = [f for f in features if f in self.df.columns]
        if not valid_features:
            return pd.Series(False, index=self.df.index)
        
        # Fill NA temporarily for modeling
        X = self.df[valid_features].fillna(self.df[valid_features].median())
        iso = IsolationForest(contamination=contamination, random_state=42)
        preds = iso.fit_predict(X)
        return pd.Series(preds == -1, index=self.df.index)

    def analyze_anomalies(self) -> Dict[str, Any]:
        sales_outliers = self.detect_iqr_outliers("Item_Outlet_Sales").sum()
        mrp_outliers = self.detect_iqr_outliers("Item_MRP").sum()
        iso_anomalies = self.detect_isolation_forest(["Item_MRP", "Item_Outlet_Sales", "Item_Visibility"]).sum()
        
        return {
            "sales_iqr_outlier_count": int(sales_outliers),
            "mrp_iqr_outlier_count": int(mrp_outliers),
            "isolation_forest_anomaly_count": int(iso_anomalies),
            "total_records_analyzed": len(self.df)
        }
