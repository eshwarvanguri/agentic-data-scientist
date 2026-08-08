from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse, PlainTextResponse
from app.reports.generator import ExecutiveReportGenerator
from app.api.endpoints.pipeline import active_runs

router = APIRouter()

@router.get("/html/{pipeline_id}", response_class=HTMLResponse)
def get_html_report(pipeline_id: str):
    if pipeline_id not in active_runs:
        raise HTTPException(status_code=404, detail="Pipeline run ID not found.")
    context = active_runs[pipeline_id]
    html_content = ExecutiveReportGenerator.generate_html(context)
    return HTMLResponse(content=html_content)

@router.get("/markdown/{pipeline_id}", response_class=PlainTextResponse)
def get_markdown_report(pipeline_id: str):
    if pipeline_id not in active_runs:
        raise HTTPException(status_code=404, detail="Pipeline run ID not found.")
    context = active_runs[pipeline_id]
    md_content = ExecutiveReportGenerator.generate_markdown(context)
    return PlainTextResponse(content=md_content)
