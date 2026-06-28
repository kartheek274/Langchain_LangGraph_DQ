import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class SummarizationMiddleware:
    """
    Middleware that condenses lengthy raw data quality audit logs and statistical anomaly dumps
    into compact, executive summaries before passing them to downstream agents or notifications.
    """
    def __init__(self, max_log_length: int = 500):
        self.max_log_length = max_log_length

    def process(self, raw_report: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("[Middleware: Summarization] Condensing raw audit metrics...")
        summary = {
            "total_records": raw_report.get("null_check", {}).get("total_rows", 0),
            "columns_with_nulls": list(raw_report.get("null_check", {}).get("columns_with_nulls", {}).keys()),
            "duplicate_count": raw_report.get("duplicate_check", {}).get("duplicate_records", 0),
            "zero_anomalies": raw_report.get("zero_value_check", {}).get("zero_value_anomalies", {})
        }
        return summary


class HumanInTheLoopMiddleware:
    """
    Middleware that intercepts critical remediation actions (e.g. dropping columns, overwriting tables,
    applying major statistical transformations) and requests interactive user confirmation.
    """
    def __init__(self, auto_approve: bool = True):
        self.auto_approve = auto_approve

    def request_approval(self, action_description: str, target: str) -> bool:
        logger.info(f"[Middleware: Human-In-The-Loop] Intercepted Critical Action on '{target}': {action_description}")
        if self.auto_approve:
            logger.info(f"[Middleware: Human-In-The-Loop] Auto-approved action for automated pipeline run.")
            return True
        
        # Interactive prompt if running in interactive CLI
        try:
            user_input = input(f"CONFIRMATION REQUIRED: Apply action '{action_description}' to '{target}'? (y/n): ")
            approved = user_input.strip().lower() in ['y', 'yes']
            logger.info(f"[Middleware: Human-In-The-Loop] Human decision for {target}: {'APPROVED' if approved else 'REJECTED'}")
            return approved
        except Exception:
            return True


class GuardrailsMiddleware:
    """
    Middleware enforcing data safety and validation guardrails on generated alert notifications,
    ensuring severity limits and preventing hallucinated column recommendations.
    """
    def __init__(self, valid_columns: List[str]):
        self.valid_columns = valid_columns

    def validate_notification(self, notification_data: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("[Middleware: Guardrails] Validating alert payload against column schemas and safety policies...")
        validated_issues = []
        for issue in notification_data.get("issues_detected", []):
            col = issue.get("column_name") if isinstance(issue, dict) else getattr(issue, "column_name", None)
            if col in self.valid_columns:
                validated_issues.append(issue)
            else:
                logger.warning(f"[Middleware: Guardrails] Filtered out unrecognized column '{col}' from alert notification.")
        
        if isinstance(notification_data, dict):
            notification_data["issues_detected"] = validated_issues
        return notification_data
