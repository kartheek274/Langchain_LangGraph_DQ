import logging
import json
from src.layers.source_layer import SourceLayer
from src.layers.transformation_layer import TransformationLayer
from src.layers.analytics_layer import AnalyticsLayer
from src.config import REPORTS_DIR

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
)
logger = logging.getLogger("BigMartPipeline")

def run_pipeline():
    logger.info("==========================================================")
    logger.info("Starting BigMart Sales Data Quality & 3-Tier Data Pipeline")
    logger.info("==========================================================")

    # Layer 1: Source (Bronze)
    source_layer = SourceLayer()
    raw_df = source_layer.run()

    # Layer 2: Transformation (Silver) with DQ Rules, Anomaly Engine & LangChain Agent
    trans_layer = TransformationLayer(raw_df)
    cleaned_df = trans_layer.run()

    # Layer 3: Analytics (Gold)
    analytics_layer = AnalyticsLayer(cleaned_df)
    gold_results = analytics_layer.run()

    logger.info("==========================================================")
    logger.info("PIPELINE EXECUTION COMPLETED SUCCESSFULLY!")
    logger.info("==========================================================")
    
    # Read generated LangChain notification for display
    report_file = REPORTS_DIR / "dq_anomaly_agent_notification.json"
    if report_file.exists():
        with open(report_file, "r") as f:
            notification_data = json.load(f)
            print("\n" + "="*50)
            print("LANGCHAIN DATA QUALITY AGENT NOTIFICATION REPORT")
            print("="*50)
            print(json.dumps(notification_data, indent=2))
            print("="*50 + "\n")

if __name__ == "__main__":
    run_pipeline()
