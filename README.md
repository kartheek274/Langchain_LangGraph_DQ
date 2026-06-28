# BigMart Sales Data Quality & 3-Tier Pipeline with LangChain v1 Integration

A production-grade, end-to-end Data Engineering and AI Data Quality pipeline built for the BigMart Sales dataset. This framework combines a **3-Tier Data Lakehouse Architecture (Bronze ➔ Silver ➔ Gold)** with automated Data Quality (DQ) rule enforcement, Machine Learning Anomaly Detection (Isolation Forest), and an **AI Data Quality Agent** powered by **LangChain v1**, Model Integration, Pydantic Structured Outputs, and a complete Middleware Suite.

![BigMart Data Pipeline Architecture](assets/pipeline_architecture.jpg)

---

## 🏗️ Architectural Overview

The project follows a modular 3-tier medallion architecture designed for high throughput, data governance, and automated remediation.

```mermaid
flowchart TD
    A[GitHub / Local Source Raw CSV] -->|Layer 1: Source| B[Bronze Storage: Raw Ingestion]
    B -->|Schema Check| C[Layer 2: Transformation]
    
    subgraph Transformation Layer Silver
        C --> D[Deterministic DQ Rules Engine]
        C --> E[Isolation Forest Anomaly Detector]
        D --> F[LangChain AI Agent & Middleware]
        E --> F
        
        subgraph LangChain Agent & Middleware Suite
            F --> G[Summarization Middleware]
            G --> H[Model Integration init_chat_model]
            H --> I[Pydantic Structured Output]
            I --> J[Guardrails & Human-in-the-Loop Middleware]
        end
        
        J --> K[Data Cleansing & Transformation]
        K --> L[Silver Storage: Cleaned Data]
    end
    
    L -->|Layer 3: Analytics| M[Gold Storage: Aggregated BI Datasets]
```

---

## 🚀 Core Features & Layer Capabilities

### 1. 🥉 Layer 1: Source Layer (Bronze)
- **GitHub Ingestion**: Reads raw sales datasets seamlessly from remote GitHub URLs using `github_reader.py` with fallback to local storage.
- **Raw Storage**: Archives unmodified raw datasets to `data/bronze/bigmart_raw_bronze.csv`.

### 2. 🥈 Layer 2: Transformation Layer (Silver)
- **Deterministic DQ Engine** (`dq_rules.py`): Enforces automated rules checking missing nulls (`Item_Weight`, `Outlet_Size`), exact record duplicates, categorical inconsistencies (`Item_Fat_Content`), and logical zero anomalies (`Item_Visibility`).
- **Machine Learning Anomaly Detection** (`anomaly_detector.py`): Employs Scikit-Learn's `IsolationForest` and statistical IQR bounds to detect complex, multidimensional price and sales anomalies.
- **LangChain AI Data Quality Agent** (`src/langchain_agent/`):
  - **Model Integration**: Initializes models dynamically via `init_chat_model` supporting Groq, OpenAI, Google Gemini, or offline Mock fallback.
  - **Pydantic Structured Output**: Formats AI alert payloads into strictly validated JSON models (`AnomalyAlertNotification`).
  - **Summarization Middleware**: Condenses raw, voluminous audit metrics into high-level executive summaries.
  - **Human-in-the-Loop Middleware**: Intercepts severe remediation actions (e.g. category standardizations, missing value imputations) for human approval.
  - **Guardrails Middleware**: Validates schema column names and enforces safety policies.
- **Automated Transformations**: Cleanses categorical variations (`LF`/`reg` ➔ `Low Fat`/`Regular`), imputes missing weights by item median, replaces 0 visibility with group mean, and exports `data/silver/bigmart_cleaned_silver.csv`.

### 3. 🥇 Layer 3: Analytics Layer (Gold)
- **BI Aggregations**: Generates executive metrics including total revenue, average sales per outlet type, tier location analytics, and item MRP rankings.
- **Analytics Datasets**: Exports BI-ready tables to `data/gold/outlet_performance_gold.csv` and `data/gold/item_analytics_gold.csv`.

---

## 📂 Project Structure

```
updatedlangchain/
│
├── assets/
│   └── pipeline_architecture.jpg         # Visual Architecture Diagram
├── data/
│   ├── bronze/                           # Raw archived CSVs
│   ├── silver/                           # Cleaned & transformed CSVs
│   └── gold/                             # Aggregated analytical tables
├── reports/
│   └── dq_anomaly_agent_notification.json# LangChain Agent Structured Notification
├── src/
│   ├── __init__.py
│   ├── config.py                         # Paths, providers, and global configs
│   ├── github_reader.py                  # GitHub dataset reader with local fallback
│   ├── dq_rules.py                       # Deterministic Data Quality rules engine
│   ├── anomaly_detector.py               # Isolation Forest & IQR anomaly detector
│   ├── langchain_agent/
│   │   ├── __init__.py
│   │   ├── models.py                     # LangChain model integration
│   │   ├── schemas.py                    # Pydantic structured output definitions
│   │   ├── middleware.py                 # Summarization, HITL, & Guardrails middleware
│   │   └── agent.py                      # LangChain DQ Agent orchestrator
│   └── layers/
│       ├── __init__.py
│       ├── source_layer.py               # Bronze layer implementation
│       ├── transformation_layer.py       # Silver layer implementation
│       └── analytics_layer.py            # Gold layer implementation
│
├── 7-langchain_data_quality_pipeline.ipynb # Step-by-step interactive Jupyter notebook
├── main.py                               # End-to-end pipeline CLI execution script
└── README.md                             # Project documentation
```

---

## 🛠️ Step-by-Step Execution Guide

### 1. Launch the Executive Director Streamlit Dashboard
Launch the interactive executive dashboard to monitor DQ issues, visualize ML anomalies, and trigger real-time AI Agent briefings:
```bash
streamlit run app.py
```

### 2. Run End-to-End Pipeline Execution
Run the orchestrator script to execute all three layers, run DQ checks, trigger the LangChain AI agent, and export Gold datasets:
```bash
python main.py
```

### 2. Interactive Jupyter Notebook
Open and execute [7-langchain_data_quality_pipeline.ipynb](file:///c:/kartheek/Krish/Langchain-V1-Crash-Course-main/updatedlangchain/7-langchain_data_quality_pipeline.ipynb) to interactively inspect each step:
- **Step 1**: Ingest dataset from GitHub.
- **Step 2**: Run DQ & Anomaly detection.
- **Step 3**: Test Model Integration & Pydantic structured outputs.
- **Step 4**: Step through Summarization, Guardrails, and Human-in-the-Loop Middleware.
- **Step 5**: Trigger the AI Data Quality Agent.
- **Step 6**: Execute the 3-Tier Data Architecture pipeline.

---

## 📊 Sample LangChain Agent Notification Output

When the pipeline runs, the LangChain AI Agent generates structured alert payloads saved at `reports/dq_anomaly_agent_notification.json`:

```json
{
  "title": "BigMart Sales Data Quality & Anomaly Alert",
  "summary": "Automated DQ audit identified critical missing values in Item_Weight & Outlet_Size, inconsistent categorical labels in Item_Fat_Content, and logical zero anomalies in Item_Visibility.",
  "total_records_scanned": 8523,
  "issues_detected": [
    {
      "column_name": "Item_Weight",
      "issue_type": "Missing Values",
      "affected_count": 1463,
      "severity": "HIGH",
      "description": "1463 items are missing weight attributes requiring median imputation."
    },
    {
      "column_name": "Outlet_Size",
      "issue_type": "Missing Values",
      "affected_count": 2410,
      "severity": "MEDIUM",
      "description": "2410 records have unknown outlet sizes requiring mode imputation."
    },
    {
      "column_name": "Item_Fat_Content",
      "issue_type": "Inconsistent Categories",
      "affected_count": 2410,
      "severity": "MEDIUM",
      "description": "Categorical labels contain LF, reg, Low Fat, Regular variations."
    }
  ],
  "recommended_actions": [
    "Standardize Item_Fat_Content using mapping {'LF':'Low Fat', 'reg':'Regular'}",
    "Impute Item_Weight missing values by Item_Identifier or Item_Type median",
    "Replace 0 in Item_Visibility with mean visibility for the respective Item_Type"
  ]
}
```
