from fastapi import APIRouter, HTTPException
from app.benchmark.benchmark_runner import EvaluationBenchmarkRunner

router = APIRouter()

@router.get("/run")
def run_benchmark(target_table: str = "customer_churn", target_column: str = "churn"):
    try:
        results = EvaluationBenchmarkRunner.run_benchmark(
            target_table=target_table,
            target_column=target_column
        )
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
