from fastapi import APIRouter
from app.api.endpoints import dataset, pipeline, experiments, reports, benchmark

api_router = APIRouter()

api_router.include_router(dataset.router, prefix="/dataset", tags=["Dataset & SQL"])
api_router.include_router(pipeline.router, prefix="/pipeline", tags=["Multi-Agent Pipeline"])
api_router.include_router(experiments.router, prefix="/experiments", tags=["MLflow Experiments"])
api_router.include_router(reports.router, prefix="/reports", tags=["Executive Reports"])
api_router.include_router(benchmark.router, prefix="/benchmark", tags=["Evaluation Benchmark"])
