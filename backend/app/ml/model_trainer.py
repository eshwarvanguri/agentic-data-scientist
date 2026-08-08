import numpy as np
import pandas as pd
import time
from typing import Dict, Any, List, Tuple
from sklearn.model_selection import StratifiedKFold, KFold, cross_validate
from sklearn.metrics import (
    accuracy_score, roc_auc_score, f1_score, precision_score, recall_score,
    mean_squared_error, mean_absolute_error, r2_score
)
from sklearn.linear_model import LogisticRegression, RidgeClassifier, Ridge
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor, ExtraTreesClassifier
import xgboost as xgb
import lightgbm as lgb

class ModelTrainer:
    def __init__(self, task_type: str = "classification"):
        self.task_type = task_type
        
    def get_candidate_models(self) -> Dict[str, Any]:
        if self.task_type == "classification":
            return {
                "LogisticRegression": LogisticRegression(max_iter=1000, random_state=42),
                "DecisionTree": DecisionTreeClassifier(max_depth=6, random_state=42),
                "RandomForest": RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42),
                "ExtraTrees": ExtraTreesClassifier(n_estimators=100, max_depth=8, random_state=42),
                "XGBoost": xgb.XGBClassifier(n_estimators=100, max_depth=5, learning_rate=0.1, random_state=42, eval_metric='logloss'),
                "LightGBM": lgb.LGBMClassifier(n_estimators=100, max_depth=5, learning_rate=0.1, random_state=42, verbose=-1)
            }
        else:
            return {
                "RidgeRegression": Ridge(random_state=42),
                "RandomForest": RandomForestRegressor(n_estimators=100, max_depth=8, random_state=42),
                "XGBoost": xgb.XGBRegressor(n_estimators=100, max_depth=5, learning_rate=0.1, random_state=42),
                "LightGBM": lgb.LGBMRegressor(n_estimators=100, max_depth=5, learning_rate=0.1, random_state=42, verbose=-1)
            }

    def train_and_evaluate_all(
        self, X: pd.DataFrame, y: pd.Series, cv_splits: int = 5
    ) -> Tuple[Dict[str, Any], Any, str]:
        """
        Trains baseline and candidate models, performs K-Fold CV, ranks models by performance metric.
        Returns: (leaderboard_dict, best_model_instance, best_model_name)
        """
        candidate_models = self.get_candidate_models()
        leaderboard = []
        best_model = None
        best_score = -float('inf')
        best_name = ""

        if self.task_type == "classification":
            cv = StratifiedKFold(n_splits=cv_splits, shuffle=True, random_state=42)
            primary_metric_key = "roc_auc"
        else:
            cv = KFold(n_splits=cv_splits, shuffle=True, random_state=42)
            primary_metric_key = "r2"

        for name, model in candidate_models.items():
            start_time = time.time()
            
            if self.task_type == "classification":
                # Metrics computation
                cv_results = cross_validate(
                    model, X, y, cv=cv,
                    scoring=['accuracy', 'roc_auc', 'f1', 'precision', 'recall'],
                    error_score='raise'
                )
                train_time = round(time.time() - start_time, 3)
                
                acc = float(np.mean(cv_results['test_accuracy']))
                auc = float(np.mean(cv_results['test_roc_auc'])) if not np.isnan(np.mean(cv_results['test_roc_auc'])) else acc
                f1 = float(np.mean(cv_results['test_f1']))
                prec = float(np.mean(cv_results['test_precision']))
                rec = float(np.mean(cv_results['test_recall']))
                
                metrics = {
                    "model_name": name,
                    "accuracy": round(acc, 4),
                    "roc_auc": round(auc, 4),
                    "f1_score": round(f1, 4),
                    "precision": round(prec, 4),
                    "recall": round(rec, 4),
                    "fit_time_sec": train_time
                }
                score_to_compare = auc
            else:
                cv_results = cross_validate(
                    model, X, y, cv=cv,
                    scoring=['neg_mean_squared_error', 'neg_mean_absolute_error', 'r2']
                )
                train_time = round(time.time() - start_time, 3)
                
                rmse = float(np.sqrt(-np.mean(cv_results['test_neg_mean_squared_error'])))
                mae = float(-np.mean(cv_results['test_neg_mean_absolute_error']))
                r2 = float(np.mean(cv_results['test_r2']))
                
                metrics = {
                    "model_name": name,
                    "rmse": round(rmse, 4),
                    "mae": round(mae, 4),
                    "r2": round(r2, 4),
                    "fit_time_sec": train_time
                }
                score_to_compare = r2

            leaderboard.append(metrics)
            
            if score_to_compare > best_score:
                best_score = score_to_compare
                best_name = name
                # Fit best model on entire dataset for SHAP & prediction pipeline
                best_model = candidate_models[name]
                best_model.fit(X, y)

        # Sort leaderboard
        leaderboard.sort(key=lambda x: x.get(primary_metric_key, 0), reverse=True)
        
        return {
            "task_type": self.task_type,
            "primary_metric": primary_metric_key,
            "leaderboard": leaderboard,
            "best_model_name": best_name,
            "best_score": round(best_score, 4)
        }, best_model, best_name
