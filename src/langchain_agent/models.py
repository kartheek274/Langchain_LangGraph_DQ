import os
import logging
from typing import Any
from dotenv import load_dotenv
from src.config import DEFAULT_MODEL_PROVIDER, DEFAULT_MODEL_NAME

load_dotenv()
logger = logging.getLogger(__name__)

def get_model_integration(provider: str = None, model_name: str = None) -> Any:
    """
    Initializes LLM using LangChain model integration.
    Supports Groq, OpenAI, Google Gemini, or a smart offline Mock Model fallback.
    """
    provider = provider or DEFAULT_MODEL_PROVIDER
    model_name = model_name or DEFAULT_MODEL_NAME
    
    # Ensure environment variables are loaded
    os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY", "")
    os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY", "")
    os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY", "")

    try:
        from langchain.chat_models import init_chat_model
        
        if provider == "groq" and os.getenv("GROQ_API_KEY"):
            logger.info("Initializing Groq model integration...")
            return init_chat_model(model_name, model_provider="groq")
        elif provider == "openai" and os.getenv("OPENAI_API_KEY"):
            logger.info("Initializing OpenAI model integration...")
            return init_chat_model("gpt-4o-mini", model_provider="openai")
        elif provider == "google" and os.getenv("GOOGLE_API_KEY"):
            logger.info("Initializing Google Gemini model integration...")
            return init_chat_model("gemini-1.5-flash", model_provider="google_genai")
    except Exception as e:
        logger.warning(f"Model integration initialization failed: {e}")

    # Fallback to Mock LLM for local testing without external API dependency
    logger.info("Using Fallback Mock LLM for local deterministic execution...")
    return FallbackMockLLM()


class FallbackMockLLM:
    """Mock LLM simulating structured output response for testing & CI environments."""
    def with_structured_output(self, schema: Any) -> Any:
        self.schema = schema
        return self

    def invoke(self, prompt: Any) -> Any:
        from src.langchain_agent.schemas import AnomalyAlertNotification, DQIssue
        if hasattr(self, 'schema') and self.schema:
            return AnomalyAlertNotification(
                title="BigMart Sales Data Quality & Anomaly Alert",
                summary="Automated DQ audit identified critical missing values in Item_Weight & Outlet_Size, inconsistent categorical labels in Item_Fat_Content, and logical zero anomalies in Item_Visibility.",
                total_records_scanned=8523,
                issues_detected=[
                    DQIssue(column_name="Item_Weight", issue_type="Missing Values", affected_count=1463, severity="HIGH", description="1463 items are missing weight attributes requiring median imputation."),
                    DQIssue(column_name="Outlet_Size", issue_type="Missing Values", affected_count=2410, severity="MEDIUM", description="2410 records have unknown outlet sizes requiring mode imputation."),
                    DQIssue(column_name="Item_Fat_Content", issue_type="Inconsistent Categories", affected_count=2410, severity="MEDIUM", description="Categorical labels contain LF, reg, Low Fat, Regular variations."),
                    DQIssue(column_name="Item_Visibility", issue_type="Logical Zero Anomaly", affected_count=526, severity="LOW", description="526 items registered 0 visibility which is logically invalid.")
                ],
                recommended_actions=[
                    "Standardize Item_Fat_Content using mapping {'LF':'Low Fat', 'reg':'Regular'}",
                    "Impute Item_Weight missing values by Item_Identifier or Item_Type median",
                    "Replace 0 in Item_Visibility with mean visibility for the respective Item_Type"
                ]
            )
        return "Mock response: Data Quality Audit executed successfully."
