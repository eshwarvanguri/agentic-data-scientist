import shap
import numpy as np
import pandas as pd
from typing import Dict, Any, List

class ModelExplainer:
    @staticmethod
    def compute_shap_explanations(model: Any, X: pd.DataFrame, max_samples: int = 200) -> Dict[str, Any]:
        """
        Calculates SHAP values and feature importance scores for model interpretability.
        """
        # Sample data if dataset is large to run quickly
        sample_df = X.sample(n=min(len(X), max_samples), random_state=42) if len(X) > max_samples else X
        
        feature_names = list(X.columns)
        
        try:
            # Check model type to pick appropriate SHAP explainer
            model_class_name = type(model).__name__
            if "Tree" in model_class_name or "Forest" in model_class_name or "XGB" in model_class_name or "LGBM" in model_class_name:
                explainer = shap.TreeExplainer(model)
                shap_values = explainer.shap_values(sample_df)
            else:
                explainer = shap.LinearExplainer(model, sample_df)
                shap_values = explainer.shap_values(sample_df)

            # Handle multi-class / list output format in SHAP
            if isinstance(shap_values, list):
                # Binary classification (take positive class index 1) or multi-class
                shap_matrix = np.array(shap_values[1]) if len(shap_values) > 1 else np.array(shap_values[0])
            else:
                shap_matrix = np.array(shap_values)
                
            if len(shap_matrix.shape) == 3: # (samples, features, classes)
                shap_matrix = shap_matrix[:, :, 1]

            mean_abs_shap = np.mean(np.abs(shap_matrix), axis=0)
            
            importance_list = []
            for name, val in zip(feature_names, mean_abs_shap):
                importance_list.append({
                    "feature": name,
                    "shap_importance": float(round(val, 4))
                })
                
            importance_list.sort(key=lambda x: x["shap_importance"], reverse=True)
            
            # Sample instance feature impacts (top 3 sample predictions)
            top_sample_impacts = []
            for sample_idx in range(min(3, len(sample_df))):
                sample_features = []
                for f_name, f_val, s_val in zip(feature_names, sample_df.iloc[sample_idx], shap_matrix[sample_idx]):
                    sample_features.append({
                        "feature": f_name,
                        "value": float(round(f_val, 4)),
                        "shap_impact": float(round(s_val, 4))
                    })
                sample_features.sort(key=lambda x: abs(x["shap_impact"]), reverse=True)
                top_sample_impacts.append({
                    "sample_index": sample_idx,
                    "top_drivers": sample_features[:5]
                })

            return {
                "explainer_type": model_class_name,
                "global_feature_importance": importance_list,
                "top_feature_names": [item["feature"] for item in importance_list[:10]],
                "sample_case_explanations": top_sample_impacts
            }
            
        except Exception as e:
            # Fallback to model native feature_importances_ or coef_ if SHAP fails
            fallback_importances = []
            if hasattr(model, "feature_importances_"):
                for name, imp in zip(feature_names, model.feature_importances_):
                    fallback_importances.append({"feature": name, "shap_importance": float(round(imp, 4))})
            elif hasattr(model, "coef_"):
                coefs = model.coef_[0] if len(model.coef_.shape) > 1 else model.coef_
                for name, imp in zip(feature_names, np.abs(coefs)):
                    fallback_importances.append({"feature": name, "shap_importance": float(round(imp, 4))})
            else:
                for name in feature_names:
                    fallback_importances.append({"feature": name, "shap_importance": 0.0})
                    
            fallback_importances.sort(key=lambda x: x["shap_importance"], reverse=True)
            return {
                "explainer_type": f"Fallback ({str(e)})",
                "global_feature_importance": fallback_importances,
                "top_feature_names": [item["feature"] for item in fallback_importances[:10]],
                "sample_case_explanations": []
            }
