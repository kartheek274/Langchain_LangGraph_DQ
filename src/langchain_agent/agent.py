import json
import logging
from typing import Dict, Any
from src.langchain_agent.models import get_model_integration
from src.langchain_agent.schemas import AnomalyAlertNotification
from src.langchain_agent.middleware import SummarizationMiddleware, HumanInTheLoopMiddleware, GuardrailsMiddleware

logger = logging.getLogger(__name__)

class DataQualityLangChainAgent:
    """
    LangChain AI Agent orchestrating Data Quality Notifications, Structured Outputs, and Middleware execution.
    """
    def __init__(self, valid_columns: list):
        self.model = get_model_integration()
        self.summarizer_mw = SummarizationMiddleware()
        self.hitl_mw = HumanInTheLoopMiddleware(auto_approve=True)
        self.guardrails_mw = GuardrailsMiddleware(valid_columns=valid_columns)

    def process_dq_audit_and_notify(self, raw_dq_metrics: Dict[str, Any], anomaly_metrics: Dict[str, Any]) -> AnomalyAlertNotification:
        logger.info("=== Starting LangChain AI Data Quality Agent ===")
        
        # Step 1: Execute Summarization Middleware on voluminous logs
        compact_summary = self.summarizer_mw.process(raw_dq_metrics)
        logger.info(f"Summarized DQ Metrics: {compact_summary}")

        # Step 2: Formulate Prompt for Model Integration with Structured Output
        prompt = f"""
        You are a Senior Data Quality Engineering Agent reviewing the BigMart Sales dataset.
        Analyze the following summarized data quality audit and anomaly metrics:

        [Summarized DQ Audit]: {json.dumps(compact_summary, indent=2)}
        [Anomaly Detection Metrics]: {json.dumps(anomaly_metrics, indent=2)}

        Generate a structured Data Quality & Anomaly Alert Notification identifying specific issues in columns 
        Item_Weight, Outlet_Size, Item_Fat_Content, Item_Visibility, and recommending remediation actions.
        """

        # Step 3: Invoke LLM Model Integration with Pydantic Structured Output
        structured_llm = self.model.with_structured_output(AnomalyAlertNotification)
        notification = structured_llm.invoke(prompt)

        # Step 4: Execute Guardrails Middleware
        if isinstance(notification, dict):
            notification = self.guardrails_mw.validate_notification(notification)

        # Step 5: Execute Human-In-The-Loop Middleware for proposed remediation actions
        actions = getattr(notification, 'recommended_actions', []) if not isinstance(notification, dict) else notification.get('recommended_actions', [])
        for action in actions:
            self.hitl_mw.request_approval(action_description=action, target="Transformation Pipeline")

        logger.info("=== LangChain AI Data Quality Agent Execution Completed ===")
        return notification
