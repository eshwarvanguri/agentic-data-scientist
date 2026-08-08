import time
from typing import Dict, Any
from app.database import db_manager
from app.ml.data_profiler import DataProfiler
from app.agents.base import AgentStepResult, PipelineContext

class DataQualityAgent:
    def __init__(self):
        self.agent_name = "Data Quality Agent"

    def run(self, context: PipelineContext) -> AgentStepResult:
        start_time = time.time()
        
        sql_info = context.sql_output
        if not sql_info or "executed_sql" not in sql_info:
            df = db_manager.execute_query(f"SELECT * FROM {context.target_table}")
        else:
            df = db_manager.execute_query(sql_info["executed_sql"])
            
        profile_results = DataProfiler.profile_dataframe(df)
        
        # Formulate quality issue alerts
        quality_flags = []
        if profile_results["summary"]["duplicate_rows"] > 0:
            quality_flags.append(f"Detected {profile_results['summary']['duplicate_rows']} duplicate records ({profile_results['summary']['duplicate_pct']}%).")
            
        for col_info in profile_results["columns"]:
            if col_info["missing_pct"] > 0:
                quality_flags.append(f"Column '{col_info['name']}' has {col_info['missing_count']} missing values ({col_info['missing_pct']}%).")
            if col_info.get("outliers_pct", 0) > 5.0:
                quality_flags.append(f"Column '{col_info['name']}' contains {col_info['outliers_count']} outliers ({col_info['outliers_pct']}%).")

        output_data = {
            "profile_summary": profile_results["summary"],
            "column_metrics": profile_results["columns"],
            "quality_flags": quality_flags,
            "correlation_matrix": profile_results["correlation_matrix"]
        }
        
        context.data_quality_output = output_data

        exec_time = round(time.time() - start_time, 3)
        return AgentStepResult(
            agent_name=self.agent_name,
            status="completed",
            summary=f"Data Quality audit completed. Found {len(quality_flags)} quality flags across {profile_results['summary']['num_rows']} records.",
            execution_time_sec=exec_time,
            output_data=output_data,
            warnings=quality_flags
        )
