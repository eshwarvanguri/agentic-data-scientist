import sqlite3
import pandas as pd
import os
from typing import Dict, List, Any, Optional
from app.config import settings

class DatabaseManager:
    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or settings.SAMPLE_DB_PATH
        # Ensure seed DB exists
        if not os.path.exists(self.db_path):
            from sample_datasets.seed_db import create_sample_databases
            data_dir = os.path.dirname(self.db_path)
            create_sample_databases(data_dir)
            
    def get_connection(self):
        return sqlite3.connect(self.db_path)
        
    def list_tables(self) -> List[str]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
            tables = [row[0] for row in cursor.fetchall()]
        return tables

    def get_table_schema(self, table_name: str) -> List[Dict[str, str]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            schema = [{"cid": col[0], "name": col[1], "type": col[2], "notnull": col[3], "dflt_value": col[4], "pk": col[5]} for col in columns]
        return schema

    def get_database_summary(self) -> Dict[str, Any]:
        tables = self.list_tables()
        summary = {}
        with self.get_connection() as conn:
            for table in tables:
                cursor = conn.cursor()
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                row_count = cursor.fetchone()[0]
                schema = self.get_table_schema(table)
                summary[table] = {
                    "row_count": row_count,
                    "columns": schema
                }
        return summary

    def execute_query(self, query: str, max_rows: int = 10000) -> pd.DataFrame:
        with self.get_connection() as conn:
            df = pd.read_sql_query(query, conn)
            if len(df) > max_rows:
                df = df.iloc[:max_rows]
            return df

db_manager = DatabaseManager()
