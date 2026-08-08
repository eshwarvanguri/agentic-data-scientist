from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, Dict, Any
from app.agents.orchestrator import orchestrator

router = APIRouter()

class PipelineRunRequest(BaseModel):
    target_table: str = "customer_churn"
    business_question: str = "Predict customer churn risk and identify primary risk drivers to reduce churn rate."
    target_column: str = "churn"
    task_type: str = "classification"

# In-memory storage for active runs
active_runs: Dict[str, Any] = {}

@router.post("/run")
def run_pipeline(req: PipelineRunRequest):
    try:
        context = orchestrator.run_pipeline(
            target_table=req.target_table,
            business_question=req.business_question,
            task_type=req.task_type,
            target_column=req.target_column
        )
        active_runs[context.pipeline_id] = context
        return context
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status/{pipeline_id}")
def get_pipeline_status(pipeline_id: str):
    if pipeline_id not in active_runs:
        raise HTTPException(status_code=404, detail="Pipeline ID not found.")
    return active_runs[pipeline_id]
