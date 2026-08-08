import time
from typing import Dict, Any
from app.database import db_manager
from app.ml.feature_pipeline import AutomatedFeatureEngineering
from app.ml.model_trainer import ModelTrainer
from app.ml.explainability import ModelExplainer
from app.ml.error_analysis import ErrorAnalyzer
from app.agents.base import AgentStepResult, PipelineContext

class EvaluationAgent:
    def __init__(self):
        self.agent_name = "Evaluation Agent"

    def run(self, context: PipelineContext) -> AgentStepResult:
        start_time = time.time()
        
        target_col = context.target_column
        task_type = context.task_type
        
        raw_df = db_manager.execute_query(f"SELECT * FROM {context.target_table}")
        fe_pipeline = AutomatedFeatureEngineering(target_col=target_col)
        X, y, _ = fe_pipeline.fit_transform(raw_df)
        
        # Retrieve best model name from step 5
        best_name = "XGBoost"
        if context.model_selection_output and "best_model_name" in context.model_selection_output:
            best_name = context.model_selection_output["best_model_name"]
            
        trainer = ModelTrainer(task_type=task_type)
        candidate_models = trainer.get_candidate_models()
        best_model = candidate_models.get(best_name, list(candidate_models.values())[0])
        best_model.fit(X, y)
        
        # 1. SHAP & Explainability Analysis
        shap_res = ModelExplainer.compute_shap_explanations(best_model, X)
        
        # 2. Error Analysis
        error_res = ErrorAnalyzer.analyze_errors(best_model, X, y, task_type=task_type)
        
        output_data = {
            "model_name": best_name,
            "shap_analysis": shap_res,
            "error_analysis": error_res,
            "top_features": shap_res.get("top_feature_names", []),
            "error_summary": error_res.get("error_pattern_summary", "")
        }
        
        context.evaluation_output = output_data

        exec_time = round(time.time() - start_time, 3)
        return AgentStepResult(
            agent_name=self.agent_name,
            status="completed",
            summary=f"Evaluation & Error Analysis complete. Computed SHAP values for top features ({', '.join(shap_res.get('top_feature_names', [])[:3])}) and error pattern diagnosis.",
            execution_time_sec=exec_time,
            output_data=output_data
        )
