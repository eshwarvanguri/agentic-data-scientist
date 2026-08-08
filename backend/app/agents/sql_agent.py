import time
from typing import Dict, Any
from app.database import db_manager
from app.sandbox.sql_validator import SQLValidator
from app.agents.base import AgentStepResult, PipelineContext

class SQLAgent:
    def __init__(self):
        self.agent_name = "SQL Agent"

    def run(self, context: PipelineContext) -> AgentStepResult:
        start_time = time.time()
        
        table = context.target_table
        schema_info = db_manager.get_table_schema(table)
        columns = [col["name"] for col in schema_info]
        
        # Formulate query
        generated_sql = f"SELECT {', '.join(columns)} FROM {table}"
        
        # 1. SQL Validation step
        is_valid, clean_sql, warnings = SQLValidator.validate_sql(generated_sql)
        
        if not is_valid:
            exec_time = round(time.time() - start_time, 3)
            return AgentStepResult(
                agent_name=self.agent_name,
                status="failed",
                summary="SQL Validation Failed.",
                execution_time_sec=exec_time,
                output_data={},
                generated_code=generated_sql,
                validation_status="REJECTED",
                errors=[clean_sql]
            )
            
        # 2. Execution step
        try:
            df = db_manager.execute_query(clean_sql)
            row_count, col_count = df.shape
            
            output_data = {
                "executed_sql": clean_sql,
                "row_count": row_count,
                "col_count": col_count,
                "columns": list(df.columns),
                "validation_status": "APPROVED",
                "sample_preview": df.head(5).to_dict(orient="records")
            }
            
            # Store raw DataFrame in context temporarily as dict or register in db_manager
            context.sql_output = output_data

            exec_time = round(time.time() - start_time, 3)
            return AgentStepResult(
                agent_name=self.agent_name,
                status="completed",
                summary=f"SQL Query validated and executed successfully. Extracted {row_count} rows across {col_count} columns.",
                execution_time_sec=exec_time,
                output_data=output_data,
                generated_code=clean_sql,
                validation_status="APPROVED",
                warnings=warnings
            )
        except Exception as e:
            exec_time = round(time.time() - start_time, 3)
            return AgentStepResult(
                agent_name=self.agent_name,
                status="failed",
                summary=f"Query Execution Error: {str(e)}",
                execution_time_sec=exec_time,
                output_data={},
                generated_code=clean_sql,
                validation_status="FAILED_EXECUTION",
                errors=[str(e)]
            )
