from fastapi import APIRouter, HTTPException
from app.database import db_manager
from app.sandbox.sql_validator import SQLValidator

router = APIRouter()

@router.get("/tables")
def get_tables():
    return {"tables": db_manager.list_tables()}

@router.get("/schema/{table_name}")
def get_schema(table_name: str):
    try:
        schema = db_manager.get_table_schema(table_name)
        return {"table_name": table_name, "columns": schema}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/query")
def execute_custom_sql(payload: dict):
    sql = payload.get("sql", "")
    is_valid, clean_sql, warnings = SQLValidator.validate_sql(sql)
    if not is_valid:
        raise HTTPException(status_code=400, detail=f"SQL Validation Error: {clean_sql}")
    
    try:
        df = db_manager.execute_query(clean_sql, max_rows=100)
        return {
            "query": clean_sql,
            "row_count": len(df),
            "columns": list(df.columns),
            "rows": df.to_dict(orient="records"),
            "warnings": warnings
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Execution error: {str(e)}")
