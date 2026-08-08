import uuid
import time
from typing import Dict, Any, List, Callable, Optional
from app.agents.base import PipelineContext, AgentStepResult
from app.agents.data_analyst import DataAnalystAgent
from app.agents.sql_agent import SQLAgent
from app.agents.data_quality import DataQualityAgent
from app.agents.feature_engineering import FeatureEngineeringAgent
from app.agents.model_selection import ModelSelectionAgent
from app.agents.evaluation_agent import EvaluationAgent
from app.agents.insight_agent import InsightGenerationAgent

class AgentOrchestrator:
    def __init__(self):
        self.agents = [
            DataAnalystAgent(),
            SQLAgent(),
            DataQualityAgent(),
            FeatureEngineeringAgent(),
            ModelSelectionAgent(),
            EvaluationAgent(),
            InsightGenerationAgent()
        ]
        
    def run_pipeline(
        self,
        target_table: str,
        business_question: str,
        task_type: str = "classification",
        target_column: str = "churn",
        progress_callback: Optional[Callable[[PipelineContext, AgentStepResult], None]] = None
    ) -> PipelineContext:
        pipeline_id = f"pipe_{uuid.uuid4().hex[:8]}"
        
        context = PipelineContext(
            pipeline_id=pipeline_id,
            target_table=target_table,
            business_question=business_question,
            task_type=task_type,
            target_column=target_column,
            status="running"
        )

        for agent in self.agents:
            try:
                step_result = agent.run(context)
                context.step_history.append(step_result)
                
                if progress_callback:
                    progress_callback(context, step_result)
                    
                if step_result.status == "failed":
                    context.status = "error"
                    break
            except Exception as e:
                failed_step = AgentStepResult(
                    agent_name=agent.agent_name,
                    status="failed",
                    summary=f"Unhandled agent exception: {str(e)}",
                    execution_time_sec=0.0,
                    output_data={},
                    errors=[str(e)]
                )
                context.step_history.append(failed_step)
                context.status = "error"
                break
                
        if context.status != "error":
            context.status = "completed"
            
        return context

orchestrator = AgentOrchestrator()
