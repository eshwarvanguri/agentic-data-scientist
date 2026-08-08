import os
from typing import Dict, Any
from jinja2 import Template
from app.agents.base import PipelineContext
from app.config import settings

HTML_REPORT_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Agentic Data Scientist - Executive Report</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #0f172a; color: #f8fafc; margin: 0; padding: 40px; }
        .container { max-width: 1000px; margin: 0 auto; background: #1e293b; padding: 40px; border-radius: 12px; box-shadow: 0 10px 30px rgba(0,0,0,0.5); }
        h1, h2, h3 { color: #38bdf8; border-bottom: 1px solid #334155; padding-bottom: 8px; }
        .badge { display: inline-block; padding: 4px 12px; background: #0284c7; color: white; border-radius: 20px; font-weight: bold; font-size: 14px; }
        .card { background: #0f172a; border: 1px solid #334155; border-radius: 8px; padding: 20px; margin-bottom: 20px; }
        table { width: 100%; border-collapse: collapse; margin-top: 15px; }
        th, td { text-align: left; padding: 12px; border-bottom: 1px solid #334155; }
        th { background: #1e293b; color: #94a3b8; }
        tr:hover { background: #1e293b; }
        .success { color: #4ade80; font-weight: bold; }
        .warning { color: #fbbf24; }
        .highlight { background: rgba(56, 189, 248, 0.1); border-left: 4px solid #38bdf8; padding: 15px; border-radius: 4px; margin: 15px 0; }
        ul { line-height: 1.6; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 Agentic Data Scientist Executive Report</h1>
        <p><strong>Business Objective:</strong> {{ context.business_question }}</p>
        <p><strong>Dataset Table:</strong> <code>{{ context.target_table }}</code> | <strong>Target Column:</strong> <code>{{ context.target_column }}</code> | <strong>Pipeline Status:</strong> <span class="badge">{{ context.status.upper() }}</span></p>

        <!-- Executive Insights -->
        <h2>1. Executive Business Recommendations</h2>
        <div class="highlight">
            <p><strong>Summary:</strong> {{ insights.get('executive_summary', 'Executive report synthesis complete.') }}</p>
        </div>
        <h3>Actionable Next Steps:</h3>
        <ul>
        {% for rec in insights.get('actionable_recommendations', []) %}
            <li>{{ rec }}</li>
        {% endfor %}
        </ul>

        <!-- Data Quality Audit -->
        <h2>2. Data Quality Audit Overview</h2>
        <div class="card">
            <p>Total Records Analyzed: <strong>{{ quality.get('profile_summary', {}).get('num_rows', 0) }}</strong> | Columns: <strong>{{ quality.get('profile_summary', {}).get('num_cols', 0) }}</strong> | Duplicate Rows: <strong>{{ quality.get('profile_summary', {}).get('duplicate_rows', 0) }}</strong></p>
            {% if quality.get('quality_flags') %}
                <h4 class="warning">Detected Data Quality Flags:</h4>
                <ul>
                {% for flag in quality.get('quality_flags', []) %}
                    <li class="warning">{{ flag }}</li>
                {% endfor %}
                </ul>
            {% else %}
                <p class="success">✓ No major data quality anomalies detected.</p>
            {% endif %}
        </div>

        <!-- Model Comparison Leaderboard -->
        <h2>3. Model Selection & Cross-Validation Leaderboard</h2>
        <table>
            <thead>
                <tr>
                    <th>Model Algorithm</th>
                    <th>Metric Score</th>
                    <th>Accuracy</th>
                    <th>ROC-AUC / R2</th>
                    <th>F1 Score</th>
                    <th>Fit Time (sec)</th>
                </tr>
            </thead>
            <tbody>
            {% for model in models.get('leaderboard', []) %}
                <tr {% if model.model_name == models.get('best_model_name') %}style="background: rgba(56,189,248,0.15); font-weight: bold;"{% endif %}>
                    <td>{{ model.model_name }} {% if model.model_name == models.get('best_model_name') %}<span class="badge">WINNER</span>{% endif %}</td>
                    <td>{{ models.get('primary_metric', '').upper() }}</td>
                    <td>{{ model.accuracy or 'N/A' }}</td>
                    <td>{{ model.roc_auc or model.r2 or 'N/A' }}</td>
                    <td>{{ model.f1_score or 'N/A' }}</td>
                    <td>{{ model.fit_time_sec }}s</td>
                </tr>
            {% endfor %}
            </tbody>
        </table>

        <!-- SHAP & Error Analysis -->
        <h2>4. Feature Importance (SHAP) & Error Pattern Analysis</h2>
        <div class="card">
            <h3>Top Predictive Drivers:</h3>
            <ol>
            {% for feat in evaluation.get('shap_analysis', {}).get('global_feature_importance', [])[:5] %}
                <li><strong>{{ feat.feature }}</strong> (SHAP Importance: {{ feat.shap_importance }})</li>
            {% endfor %}
            </ol>
            <h3>Error Diagnosis:</h3>
            <p>{{ evaluation.get('error_summary', 'No error diagnostic issues reported.') }}</p>
        </div>

        <div style="text-align: center; color: #64748b; margin-top: 40px; font-size: 12px;">
            Generated automatically by <strong>Agentic Data Scientist Platform</strong> • MLflow Tracking URI: <code>{{ mlflow_uri }}</code>
        </div>
    </div>
</body>
</html>
"""

class ExecutiveReportGenerator:
    @staticmethod
    def generate_markdown(context: PipelineContext) -> str:
        bq = context.business_question
        target_table = context.target_table
        target_col = context.target_column
        insights = context.insights_output or {}
        models = context.model_selection_output or {}
        evaluation = context.evaluation_output or {}
        quality = context.data_quality_output or {}

        md = f"""# 🤖 Agentic Data Scientist - Executive Report

**Business Question:** {bq}  
**Dataset Table:** `{target_table}` | **Target Variable:** `{target_col}`  

---

## 1. Executive Summary & Actionable Recommendations

> {insights.get('executive_summary', 'No summary available.')}

### Strategic Recommendations:
"""
        for rec in insights.get("actionable_recommendations", []):
            md += f"- 🎯 {rec}\n"

        md += "\n---\n\n## 2. Data Quality Audit\n\n"
        if quality.get("profile_summary"):
            s = quality["profile_summary"]
            md += f"- **Total Records:** {s.get('num_rows')} | **Columns:** {s.get('num_cols')}\n"
            md += f"- **Duplicate Rows:** {s.get('duplicate_rows')} ({s.get('duplicate_pct')}%)\n"

        if quality.get("quality_flags"):
            md += "\n### Flagged Data Health Issues:\n"
            for flag in quality["quality_flags"]:
                md += f"- ⚠️ {flag}\n"

        md += "\n---\n\n## 3. Model Leaderboard & Cross-Validation Results\n\n"
        md += "| Algorithm | Primary Metric | ROC-AUC / R2 | Accuracy | F1-Score | Fit Time |\n"
        md += "| :--- | :--- | :--- | :--- | :--- | :--- |\n"
        
        for m in models.get("leaderboard", []):
            winner_tag = " 🏆 (Winner)" if m.get("model_name") == models.get("best_model_name") else ""
            md += f"| **{m.get('model_name')}**{winner_tag} | {models.get('primary_metric', '').upper()} | {m.get('roc_auc', m.get('r2', 'N/A'))} | {m.get('accuracy', 'N/A')} | {m.get('f1_score', 'N/A')} | {m.get('fit_time_sec')}s |\n"

        md += "\n---\n\n## 4. SHAP Feature Importances & Error Analysis\n\n"
        md += "### Top Feature Drivers:\n"
        if evaluation.get("shap_analysis"):
            for item in evaluation["shap_analysis"].get("global_feature_importance", [])[:5]:
                md += f"1. `{item['feature']}` - SHAP Impact: `{item['shap_importance']}`\n"

        md += f"\n**Error Diagnostic Summary:**  \n{evaluation.get('error_summary', 'N/A')}\n"
        
        return md

    @staticmethod
    def generate_html(context: PipelineContext) -> str:
        template = Template(HTML_REPORT_TEMPLATE)
        return template.render(
            context=context,
            insights=context.insights_output or {},
            quality=context.data_quality_output or {},
            models=context.model_selection_output or {},
            evaluation=context.evaluation_output or {},
            mlflow_uri=settings.MLFLOW_TRACKING_URI
        )
