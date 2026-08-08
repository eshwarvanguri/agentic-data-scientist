import numpy as np
import pandas as pd
from typing import Dict, Any, List
from sklearn.metrics import confusion_matrix

class ErrorAnalyzer:
    @staticmethod
    def analyze_errors(
        model: Any, X: pd.DataFrame, y: pd.Series, task_type: str = "classification"
    ) -> Dict[str, Any]:
        """
        Performs error diagnosis, confusion matrix analysis, and worst error profiling.
        """
        preds = model.predict(X)
        
        if task_type == "classification":
            cm = confusion_matrix(y, preds)
            tn, fp, fn, tp = cm.ravel() if cm.shape == (2, 2) else (0, 0, 0, 0)
            
            # Identify misclassified instances
            misclassified_mask = (y != preds)
            num_misclassified = int(misclassified_mask.sum())
            error_rate = float(round((num_misclassified / len(y)) * 100, 2)) if len(y) > 0 else 0.0
            
            prob_preds = model.predict_proba(X)[:, 1] if hasattr(model, "predict_proba") else preds
            
            analysis_df = X.copy()
            analysis_df["actual"] = y.values
            analysis_df["predicted"] = preds
            analysis_df["predicted_prob"] = np.round(prob_preds, 4)
            analysis_df["error_type"] = np.where(
                (analysis_df["actual"] == 0) & (analysis_df["predicted"] == 1), "False Positive",
                np.where((analysis_df["actual"] == 1) & (analysis_df["predicted"] == 0), "False Negative", "Correct")
            )
            
            # High-confidence misclassifications (worst errors)
            fp_df = analysis_df[analysis_df["error_type"] == "False Positive"].sort_values(by="predicted_prob", ascending=False)
            fn_df = analysis_df[analysis_df["error_type"] == "False Negative"].sort_values(by="predicted_prob", ascending=True)
            
            worst_fp_samples = fp_df.head(5).to_dict(orient="records")
            worst_fn_samples = fn_df.head(5).to_dict(orient="records")

            return {
                "task_type": "classification",
                "confusion_matrix": {
                    "true_negatives": int(tn),
                    "false_positives": int(fp),
                    "false_negatives": int(fn),
                    "true_positives": int(tp)
                },
                "total_instances": len(y),
                "misclassified_count": num_misclassified,
                "error_rate_pct": error_rate,
                "false_positive_count": int(fp),
                "false_negative_count": int(fn),
                "worst_false_positives": worst_fp_samples,
                "worst_false_negatives": worst_fn_samples,
                "error_pattern_summary": (
                    f"Model exhibited {fp} False Positives (False Alarms) and {fn} False Negatives (Missed Detections). "
                    f"False Negatives represent {round(fn/(fp+fn+1e-5)*100, 1)}% of total errors."
                )
            }
        else:
            residuals = y - preds
            abs_residuals = np.abs(residuals)
            
            analysis_df = X.copy()
            analysis_df["actual"] = y.values
            analysis_df["predicted"] = np.round(preds, 4)
            analysis_df["residual"] = np.round(residuals, 4)
            analysis_df["abs_residual"] = np.round(abs_residuals, 4)
            
            worst_error_samples = analysis_df.sort_values(by="abs_residual", ascending=False).head(5).to_dict(orient="records")
            
            return {
                "task_type": "regression",
                "total_instances": len(y),
                "mean_residual": float(round(np.mean(residuals), 4)),
                "std_residual": float(round(np.std(residuals), 4)),
                "max_absolute_error": float(round(np.max(abs_residuals), 4)),
                "p90_absolute_error": float(round(np.percentile(abs_residuals, 90), 4)),
                "worst_error_samples": worst_error_samples,
                "error_pattern_summary": (
                    f"Mean residual is {round(np.mean(residuals), 4)} with standard deviation {round(np.std(residuals), 4)}. "
                    f"Top 10% worst predictions exceed an absolute error of {round(np.percentile(abs_residuals, 90), 2)}."
                )
            }
