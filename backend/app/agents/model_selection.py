import time
from typing import Dict, Any
from app.database import db_manager
from app.ml.feature_pipeline import AutomatedFeatureEngineering
from app.ml.model_trainer import ModelTrainer
from app.ml.mlflow_tracker import MLflowTracker
from app.agents.base import AgentStepResult, PipelineContext

class ModelSelectionAgent:
    def __init__(self):
        self.agent_name = "Model Selection Agent"

    def run(self, context: PipelineContext) -> AgentStepResult:
        start_time = time.time()
        
        target_col = context.target_column
        task_type = context.task_type
        
        query = f"SELECT * FROM {context.target_table}"
        raw_df = db_manager.execute_query(query)
        
        fe_pipeline = AutomatedFeatureEngineering(target_col=target_col)
        X, y, fe_summary = fe_pipeline.fit_transform(raw_df)
        
        # Train & evaluate models with K-Fold CV
        trainer = ModelTrainer(task_type=task_type)
        leaderboard_info, best_model, best_name = trainer.train_and_evaluate_all(X, y, cv_splits=5)
        
        # MLflow experiment tracking
        tracker = MLflowTracker(experiment_name=f"AgenticDS_{context.target_table}")
        dataset_ver = tracker.compute_dataset_version(list(raw_df.columns), len(raw_df))
        feature_ver = tracker.compute_dataset_version(list(X.columns), len(X))
        
        best_metrics = leaderboard_info["leaderboard"][0]
        run_id = tracker.log_agent_run(
            run_name="agent_pipeline",
            model_name=best_name,
            params={"cv_splits": 5, "task_type": task_type, "target_col": target_col},
            metrics={k: v for k, v in best_metrics.items() if isinstance(v, (int, float))},
            dataset_version=dataset_ver,
            feature_version=feature_ver,
            artifacts=leaderboard_info
        )
        
        output_data = {
            "task_type": task_type,
            "leaderboard": leaderboard_info["leaderboard"],
            "best_model_name": best_name,
            "best_score": leaderboard_info["best_score"],
            "primary_metric": leaderboard_info["primary_metric"],
            "mlflow_run_id": run_id,
            "dataset_version": dataset_ver,
            "feature_version": feature_ver
        }
        
        context.model_selection_output = output_data

        exec_time = round(time.time() - start_time, 3)
        return AgentStepResult(
            agent_name=self.agent_name,
            status="completed",
            summary=f"Model selection complete. Top model: '{best_name}' with {leaderboard_info['primary_metric']} = {leaderboard_info['best_score']}. Logged to MLflow (Run ID: {run_id[:8]}).",
            execution_time_sec=exec_time,
            output_data=output_data
        )
