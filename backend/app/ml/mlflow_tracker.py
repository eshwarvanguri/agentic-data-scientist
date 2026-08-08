import mlflow
import os
import hashlib
import json
from typing import Dict, Any
from app.config import settings

class MLflowTracker:
    def __init__(self, experiment_name: str = "AgenticDataScientist"):
        self.experiment_name = experiment_name
        try:
            mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
            mlflow.set_experiment(experiment_name)
        except Exception as e:
            print(f"MLflow init warning: {str(e)}")

    @staticmethod
    def compute_dataset_version(df_columns: list, num_rows: int) -> str:
        data_str = f"{','.join(sorted(df_columns))}:{num_rows}"
        return hashlib.md5(data_str.encode('utf-8')).hexdigest()[:10]

    def log_agent_run(
        self,
        run_name: str,
        model_name: str,
        params: Dict[str, Any],
        metrics: Dict[str, float],
        dataset_version: str,
        feature_version: str,
        artifacts: Dict[str, Any] = None
    ) -> str:
        """
        Logs complete agentic data science experiment run to MLflow.
        """
        try:
            with mlflow.start_run(run_name=f"{run_name}_{model_name}") as run:
                mlflow.set_tag("agent_system", "Agentic Data Scientist")
                mlflow.set_tag("model_algorithm", model_name)
                mlflow.set_tag("dataset_version", dataset_version)
                mlflow.set_tag("feature_version", feature_version)

                mlflow.log_params({
                    "model_name": model_name,
                    "dataset_version": dataset_version,
                    "feature_version": feature_version,
                    **{k: str(v) for k, v in params.items()}
                })

                for metric_key, metric_val in metrics.items():
                    if isinstance(metric_val, (int, float)) and not str(metric_val) == 'nan':
                        mlflow.log_metric(metric_key, float(metric_val))

                if artifacts:
                    artifact_path = os.path.join(settings.ARTIFACTS_DIR, f"{run.info.run_id}_artifacts.json")
                    with open(artifact_path, "w") as f:
                        json.dump(artifacts, f, indent=2, default=str)
                    mlflow.log_artifact(artifact_path)

                return run.info.run_id
        except Exception as e:
            print(f"MLflow logging warning: {str(e)}")
            return "local_run_logged"
