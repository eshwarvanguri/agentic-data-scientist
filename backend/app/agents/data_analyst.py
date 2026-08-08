import time
from typing import Dict, Any
from app.database import db_manager
from app.agents.base import AgentStepResult, PipelineContext

class DataAnalystAgent:
    def __init__(self):
        self.agent_name = "Data Analyst Agent"

    def run(self, context: PipelineContext) -> AgentStepResult:
        start_time = time.time()
        
        db_summary = db_manager.get_database_summary()
        table_names = list(db_summary.keys())
        
        # Match table
        target_table = context.target_table if context.target_table in table_names else (table_names[0] if table_names else "")
        schema = db_summary.get(target_table, {}).get("columns", [])
        col_names = [col["name"] for col in schema]
        
        # Determine target column & task type
        target_col = context.target_column
        if target_col not in col_names:
            # Auto-detect target column
            candidates = ["churn", "defaulted", "target", "label", "is_churn", "response"]
            matched = [c for c in col_names if c.lower() in candidates]
            target_col = matched[0] if matched else col_names[-1]
            
        # Detect task type (classification or regression)
        task_type = context.task_type
        if target_col in col_names:
            # sample check
            sample_df = db_manager.execute_query(f"SELECT {target_col} FROM {target_table} LIMIT 100")
            unique_vals = sample_df[target_col].nunique()
            if unique_vals <= 10:
                task_type = "classification"
            else:
                task_type = "regression"

        output_data = {
            "business_question": context.business_question,
            "selected_table": target_table,
            "target_column": target_col,
            "task_type": task_type,
            "schema_overview": schema,
            "total_available_tables": table_names,
            "analytical_strategy": f"Perform {task_type} modeling to answer: '{context.business_question}' targeting '{target_col}' column."
        }
        
        # Update context
        context.target_table = target_table
        context.target_column = target_col
        context.task_type = task_type
        context.data_analyst_output = output_data

        exec_time = round(time.time() - start_time, 3)
        return AgentStepResult(
            agent_name=self.agent_name,
            status="completed",
            summary=f"Analyzed business question and selected table '{target_table}' with target column '{target_col}' ({task_type}).",
            execution_time_sec=exec_time,
            output_data=output_data
        )
