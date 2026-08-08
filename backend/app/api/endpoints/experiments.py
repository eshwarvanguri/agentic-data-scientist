from fastapi import APIRouter, HTTPException
import mlflow
from app.config import settings

router = APIRouter()

@router.get("/runs")
def get_mlflow_runs():
    try:
        mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
        experiments = mlflow.search_experiments()
        exp_ids = [e.experiment_id for e in experiments]
        
        if not exp_ids:
            return {"runs": []}
            
        runs_df = mlflow.search_runs(experiment_ids=exp_ids)
        if runs_df.empty:
            return {"runs": []}
            
        # Format runs
        runs_list = []
        for _, row in runs_df.iterrows():
            runs_list.append({
                "run_id": row.get("run_id"),
                "experiment_id": row.get("experiment_id"),
                "status": row.get("status"),
                "start_time": str(row.get("start_time")),
                "metrics": {k.replace("metrics.", ""): v for k, v in row.items() if k.startswith("metrics.") and not str(v) == "nan"},
                "params": {k.replace("params.", ""): str(v) for k, v in row.items() if k.startswith("params.")},
                "tags": {k.replace("tags.", ""): str(v) for k, v in row.items() if k.startswith("tags.")}
            })
        return {"runs": runs_list}
    except Exception as e:
        return {"runs": [], "warning": str(e)}
