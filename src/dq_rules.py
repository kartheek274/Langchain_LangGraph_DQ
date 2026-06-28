import pandas as pd
import numpy as np
from typing import Dict, Any, List

class DataQualityEngine:
    """
    Core engine executing deterministic DQ rules on pandas DataFrame.
    """
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()

    def check_nulls(self) -> Dict[str, Any]:
        null_counts = self.df.isnull().sum()
        total_rows = len(self.df)
        null_summary = {
            col: {
                "null_count": int(count),
                "null_pct": round(float((count / total_rows) * 100), 2)
            }
            for col, count in null_counts.items() if count > 0
        }
        return {"total_rows": total_rows, "columns_with_nulls": null_summary}

    def check_duplicates(self, key_columns: List[str] = None) -> Dict[str, Any]:
        if key_columns:
            dup_count = int(self.df.duplicated(subset=key_columns).sum())
        else:
            dup_count = int(self.df.duplicated().sum())
        return {"duplicate_records": dup_count}

    def check_categorical_consistency(self, col: str) -> Dict[str, Any]:
        if col not in self.df.columns:
            return {}
        val_counts = self.df[col].value_counts().to_dict()
        return {"column": col, "value_distribution": {str(k): int(v) for k, v in val_counts.items()}}

    def check_zero_logical_anomalies(self, cols: List[str]) -> Dict[str, Any]:
        zero_summary = {}
        for col in cols:
            if col in self.df.columns:
                zero_count = int((self.df[col] == 0).sum())
                zero_summary[col] = zero_count
        return {"zero_value_anomalies": zero_summary}

    def run_all_checks(self) -> Dict[str, Any]:
        return {
            "null_check": self.check_nulls(),
            "duplicate_check": self.check_duplicates(),
            "item_fat_content_distribution": self.check_categorical_consistency("Item_Fat_Content"),
            "zero_value_check": self.check_zero_logical_anomalies(["Item_Visibility"])
        }
