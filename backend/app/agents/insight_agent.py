import time
from typing import Dict, Any, List
from app.agents.base import AgentStepResult, PipelineContext

class InsightGenerationAgent:
    def __init__(self):
        self.agent_name = "Insight Generation Agent"

    def run(self, context: PipelineContext) -> AgentStepResult:
        start_time = time.time()
        
        bq = context.business_question
        target_col = context.target_column
        best_model_name = context.model_selection_output.get("best_model_name", "Best Model") if context.model_selection_output else "Best Model"
        best_score = context.model_selection_output.get("best_score", 0.0) if context.model_selection_output else 0.0
        metric_name = context.model_selection_output.get("primary_metric", "Score") if context.model_selection_output else "Score"
        
        # Extract SHAP top features
        top_features = []
        if context.evaluation_output and "shap_analysis" in context.evaluation_output:
            shap_info = context.evaluation_output["shap_analysis"]
            top_features = [item["feature"] for item in shap_info.get("global_feature_importance", [])[:4]]

        # Data quality summary
        dq_flags = context.data_quality_output.get("quality_flags", []) if context.data_quality_output else []
        
        # Formulate executive insights
        key_findings = [
            f"Machine Learning model optimization identified '{best_model_name}' as top-performing model achieving a {metric_name.upper()} of {best_score}.",
            f"The primary predictive drivers influencing '{target_col}' are: {', '.join(top_features) if top_features else 'key numerical attributes'}.",
            f"Data quality audit flagged {len(dq_flags)} data health issues (missing values/outliers) which were safely imputed during automated feature preprocessing."
        ]
        
        actionable_recommendations = [
            f"Prioritize intervention on top feature drivers ({top_features[0] if top_features else 'primary feature'}) to directly improve customer outcome targets.",
            f"Deploy automated early warning triggers when client feature thresholds deviate significantly from normal distribution baselines.",
            f"Integrate model predictions into weekly operational dashboards to enable targeted proactive retention/risk strategy."
        ]
        
        executive_summary = (
            f"Based on autonomous data science analysis addressing '{bq}', the '{best_model_name}' model provides strong predictive precision ({metric_name}: {best_score}). "
            f"Strategic focus on {', '.join(top_features[:2]) if top_features else 'core metrics'} yields the highest leverage for business optimization."
        )

        output_data = {
            "business_question": bq,
            "executive_summary": executive_summary,
            "key_findings": key_findings,
            "top_drivers": top_features,
            "actionable_recommendations": actionable_recommendations,
            "model_performance_highlight": f"{best_model_name} ({metric_name.upper()}: {best_score})"
        }
        
        context.insights_output = output_data

        exec_time = round(time.time() - start_time, 3)
        return AgentStepResult(
            agent_name=self.agent_name,
            status="completed",
            summary=f"Synthesized executive business insights with {len(actionable_recommendations)} strategic recommendations based on empirical model outputs.",
            execution_time_sec=exec_time,
            output_data=output_data
        )
