import pandas as pd
import numpy as np
from typing import Dict, Any, List

class DataProfiler:
    @staticmethod
    def profile_dataframe(df: pd.DataFrame) -> Dict[str, Any]:
        """
        Runs comprehensive data quality checks and statistical EDA.
        """
        n_rows, n_cols = df.shape
        duplicate_rows = int(df.duplicated().sum())
        
        col_stats = []
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object', 'category', 'bool']).columns.tolist()
        
        for col in df.columns:
            missing_count = int(df[col].isnull().sum())
            missing_pct = float(round((missing_count / n_rows) * 100, 2)) if n_rows > 0 else 0.0
            n_unique = int(df[col].nunique())
            dtype_str = str(df[col].dtype)
            
            col_info = {
                "name": col,
                "type": dtype_str,
                "missing_count": missing_count,
                "missing_pct": missing_pct,
                "unique_count": n_unique,
            }
            
            if col in numeric_cols:
                series = df[col].dropna()
                if len(series) > 0:
                    mean_val = float(round(series.mean(), 4))
                    std_val = float(round(series.std(), 4))
                    min_val = float(round(series.min(), 4))
                    p25 = float(round(series.quantile(0.25), 4))
                    median_val = float(round(series.median(), 4))
                    p75 = float(round(series.quantile(0.75), 4))
                    max_val = float(round(series.max(), 4))
                    skew_val = float(round(series.skew(), 4)) if len(series) > 2 else 0.0
                    
                    # Outliers detection (IQR rule)
                    iqr = p75 - p25
                    lower_bound = p25 - 1.5 * iqr
                    upper_bound = p75 + 1.5 * iqr
                    outliers_count = int(((series < lower_bound) | (series > upper_bound)).sum())
                    
                    col_info.update({
                        "mean": mean_val,
                        "std": std_val,
                        "min": min_val,
                        "p25": p25,
                        "median": median_val,
                        "p75": p75,
                        "max": max_val,
                        "skewness": skew_val,
                        "outliers_count": outliers_count,
                        "outliers_pct": float(round((outliers_count / len(series)) * 100, 2))
                    })
            elif col in categorical_cols:
                top_values = df[col].value_counts().head(5).to_dict()
                col_info.update({
                    "top_values": {str(k): int(v) for k, v in top_values.items()}
                })
                
            col_stats.append(col_info)
            
        # Correlations (numeric only)
        corr_matrix = {}
        if len(numeric_cols) > 1:
            corr_df = df[numeric_cols].corr().fillna(0.0)
            corr_matrix = {
                col: {c: float(round(corr_df.loc[col, c], 4)) for c in numeric_cols}
                for col in numeric_cols
            }
            
        return {
            "summary": {
                "num_rows": n_rows,
                "num_cols": n_cols,
                "duplicate_rows": duplicate_rows,
                "duplicate_pct": float(round((duplicate_rows / n_rows) * 100, 2)) if n_rows > 0 else 0.0,
                "numeric_cols_count": len(numeric_cols),
                "categorical_cols_count": len(categorical_cols),
            },
            "columns": col_stats,
            "numeric_columns": numeric_cols,
            "categorical_columns": categorical_cols,
            "correlation_matrix": corr_matrix
        }
