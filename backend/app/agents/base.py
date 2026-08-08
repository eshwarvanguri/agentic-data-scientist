from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
import time

class AgentStepResult(BaseModel):
    agent_name: str
    status: str = "completed"  # completed, failed, skipped
    summary: str
    execution_time_sec: float
    output_data: Dict[str, Any] = Field(default_factory=dict)
    generated_code: Optional[str] = None
    validation_status: Optional[str] = None
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)

class PipelineContext(BaseModel):
    pipeline_id: str
    target_table: str
    business_question: str
    task_type: str = "classification"
    target_column: str = "churn"
    
    # State accumulated across agents
    data_analyst_output: Optional[Dict[str, Any]] = None
    sql_output: Optional[Dict[str, Any]] = None
    data_quality_output: Optional[Dict[str, Any]] = None
    feature_engineering_output: Optional[Dict[str, Any]] = None
    model_selection_output: Optional[Dict[str, Any]] = None
    evaluation_output: Optional[Dict[str, Any]] = None
    insights_output: Optional[Dict[str, Any]] = None
    
    # Execution history
    step_history: List[AgentStepResult] = Field(default_factory=list)
    created_at: float = Field(default_factory=time.time)
    status: str = "idle"  # idle, running, completed, error
