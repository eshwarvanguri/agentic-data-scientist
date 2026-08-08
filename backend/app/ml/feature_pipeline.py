import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple, List
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.feature_selection import VarianceThreshold

class AutomatedFeatureEngineering:
    def __init__(self, target_col: str, drop_cols: List[str] = None):
        self.target_col = target_col
        self.drop_cols = drop_cols or []
        self.scaler = StandardScaler()
        self.feature_names: List[str] = []
        self.transformations_log: List[str] = []

    def fit_transform(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series, Dict[str, Any]]:
        """
        Executes end-to-end feature engineering pipeline.
        Returns: (X_transformed, y, log_summary)
        """
        data = df.copy()
        
        # 1. Drop duplicates
        initial_len = len(data)
        data = data.drop_duplicates().reset_index(drop=True)
        dupes_dropped = initial_len - len(data)
        if dupes_dropped > 0:
            self.transformations_log.append(f"Removed {dupes_dropped} duplicate rows.")

        # 2. Extract target column
        if self.target_col not in data.columns:
            raise ValueError(f"Target column '{self.target_col}' not found in dataframe columns: {list(data.columns)}")
            
        y = data[self.target_col].copy()
        data = data.drop(columns=[self.target_col])
        
        # Drop explicitly identified non-predictive columns (e.g. ID columns)
        cols_to_drop = [c for c in self.drop_cols if c in data.columns]
        for col in list(data.columns):
            if col.lower().endswith("_id") or col.lower() == "id":
                cols_to_drop.append(col)
        cols_to_drop = list(set(cols_to_drop))
        
        if cols_to_drop:
            data = data.drop(columns=cols_to_drop)
            self.transformations_log.append(f"Dropped non-predictive ID columns: {cols_to_drop}")

        # 3. Handle missing values
        num_cols = data.select_dtypes(include=[np.number]).columns.tolist()
        cat_cols = data.select_dtypes(include=['object', 'category', 'bool']).columns.tolist()

        for col in num_cols:
            if data[col].isnull().sum() > 0:
                median_val = data[col].median()
                data[col] = data[col].fillna(median_val)
                self.transformations_log.append(f"Imputed missing values in numeric column '{col}' with median ({median_val:.2f}).")

        for col in cat_cols:
            if data[col].isnull().sum() > 0:
                mode_val = data[col].mode()[0] if not data[col].mode().empty else "Unknown"
                data[col] = data[col].fillna(mode_val)
                self.transformations_log.append(f"Imputed missing values in categorical column '{col}' with mode ('{mode_val}').")

        # 4. Polynomial & Interaction Features for top numeric columns
        if len(num_cols) >= 2:
            interaction_count = 0
            for i in range(min(len(num_cols), 4)):
                for j in range(i + 1, min(len(num_cols), 4)):
                    col1, col2 = num_cols[i], num_cols[j]
                    inter_col = f"{col1}_x_{col2}"
                    data[inter_col] = data[col1] * data[col2]
                    interaction_count += 1
            if interaction_count > 0:
                self.transformations_log.append(f"Generated {interaction_count} interaction feature terms.")

        # 5. One-Hot Encoding for categorical columns
        if cat_cols:
            data = pd.get_dummies(data, columns=cat_cols, drop_first=True, dtype=float)
            self.transformations_log.append(f"One-Hot encoded categorical columns: {cat_cols}")

        # 6. Target encoding / target cleanup if target is categorical
        if y.dtype == 'object' or str(y.dtype) == 'category':
            le = LabelEncoder()
            y = pd.Series(le.fit_transform(y), name=self.target_col)
            self.transformations_log.append(f"Encoded target column '{self.target_col}' with LabelEncoder.")

        # 7. Variance Thresholding (remove zero-variance features)
        selector = VarianceThreshold(threshold=0.01)
        selector.fit(data)
        retained_cols = data.columns[selector.get_support()].tolist()
        dropped_var_cols = [c for c in data.columns if c not in retained_cols]
        if dropped_var_cols:
            data = data[retained_cols]
            self.transformations_log.append(f"Removed low variance features: {dropped_var_cols}")

        # 8. Feature Scaling
        scaled_data = self.scaler.fit_transform(data)
        X_processed = pd.DataFrame(scaled_data, columns=data.columns)
        self.feature_names = list(data.columns)
        self.transformations_log.append(f"Applied StandardScaler across {len(self.feature_names)} features.")

        summary = {
            "num_features_before": len(df.columns) - 1,
            "num_features_after": len(self.feature_names),
            "features_created": self.feature_names,
            "log": self.transformations_log
        }
        
        return X_processed, y, summary
