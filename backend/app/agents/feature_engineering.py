import time
import pandas as pd
from typing import Dict, Any
from app.database import db_manager
from app.ml.feature_pipeline import AutomatedFeatureEngineering
from app.sandbox.code_sandbox import PythonCodeSandbox
from app.agents.base import AgentStepResult, PipelineContext

class FeatureEngineeringAgent:
    def __init__(self):
        self.agent_name = "Feature Engineering Agent"

    def run(self, context: PipelineContext) -> AgentStepResult:
        start_time = time.time()
        
        target_col = context.target_column
        sql_info = context.sql_output
        query = sql_info.get("executed_sql", f"SELECT * FROM {context.target_table}") if sql_info else f"SELECT * FROM {context.target_table}"
        
        raw_df = db_manager.execute_query(query)
        
        # Generated feature engineering code template for transparency
        code_template = f"""
import pandas as pd
from app.ml.feature_pipeline import AutomatedFeatureEngineering

# Initialize Automated Feature Engineering Pipeline
fe_pipeline = AutomatedFeatureEngineering(target_col="{target_col}")
X_transformed, y, summary = fe_pipeline.fit_transform(df_input)
"""
        # Validate code template
        is_valid, validation_errors = PythonCodeSandbox.validate_code(code_template)
        
        if not is_valid:
            exec_time = round(time.time() - start_time, 3)
            return AgentStepResult(
                agent_name=self.agent_name,
                status="failed",
                summary="Feature engineering code AST validation failed.",
                execution_time_sec=exec_time,
                output_data={},
                generated_code=code_template,
                validation_status="REJECTED",
                errors=validation_errors
            )

        # Run feature engineering pipeline
        fe_pipeline = AutomatedFeatureEngineering(target_col=target_col)
        X_transformed, y, summary = fe_pipeline.fit_transform(raw_df)
        
        output_data = {
            "target_column": target_col,
            "original_num_features": raw_df.shape[1] - 1,
            "engineered_num_features": X_transformed.shape[1],
            "feature_names": list(X_transformed.columns),
            "transformations_log": summary["log"],
            "validation_status": "APPROVED"
        }
        
        context.feature_engineering_output = output_data

        exec_time = round(time.time() - start_time, 3)
        return AgentStepResult(
            agent_name=self.agent_name,
            status="completed",
            summary=f"Engineered {X_transformed.shape[1]} features from {raw_df.shape[1]-1} raw inputs across {len(summary['log'])} pipeline steps.",
            execution_time_sec=exec_time,
            output_data=output_data,
            generated_code=code_template,
            validation_status="APPROVED"
        )
