from pydantic import BaseModel, Field
from typing import List, Optional

class DQIssue(BaseModel):
    column_name: str = Field(description="Name of the affected dataset column")
    issue_type: str = Field(description="Type of issue e.g., Missing Values, Inconsistent Categories, Outliers")
    affected_count: int = Field(description="Number of rows affected by this issue")
    severity: str = Field(description="Severity level: LOW, MEDIUM, HIGH, CRITICAL")
    description: str = Field(description="Detailed explanation of the data quality issue")

class AnomalyAlertNotification(BaseModel):
    title: str = Field(description="Short descriptive title for the anomaly alert notification")
    summary: str = Field(description="Executive summary of data patterns and detected anomalies")
    total_records_scanned: int = Field(description="Total number of records scanned in the pipeline")
    issues_detected: List[DQIssue] = Field(default_factory=list, description="List of identified data quality issues")
    recommended_actions: List[str] = Field(default_factory=list, description="Recommended remediation steps")

class RemediationAction(BaseModel):
    action_id: str = Field(description="Unique identifier for the action")
    action_type: str = Field(description="e.g. Impute Missing, Standardize Values, Drop Row")
    target_column: str = Field(description="The column to modify")
    proposed_solution: str = Field(description="Explanation of the exact transform proposed")
    requires_human_approval: bool = Field(default=True, description="Whether human approval is mandatory")
