import re
from typing import Tuple, List

DANGEROUS_KEYWORDS = [
    r"\bDROP\b", r"\bDELETE\b", r"\bUPDATE\b", r"\bINSERT\b",
    r"\bALTER\b", r"\bTRUNCATE\b", r"\bEXEC\b", r"\bEXECUTE\b",
    r"\bGRANT\b", r"\bREVOKE\b", r"\bCREATE\b", r"\bREPLACE\b"
]

class SQLValidator:
    @staticmethod
    def validate_sql(query: str) -> Tuple[bool, str, List[str]]:
        """
        Validates SQL query for safety.
        Returns: (is_valid, cleaned_query_or_error, warnings)
        """
        warnings = []
        if not query or not query.strip():
            return False, "Empty SQL query provided.", warnings
            
        clean_query = query.strip()
        
        # Remove trailing semicolons for single query restriction
        if clean_query.endswith(";"):
            clean_query = clean_query[:-1].strip()
            
        # Check for multiple statements separated by semicolon
        if ";" in clean_query:
            return False, "Multiple SQL statements separated by ';' are disallowed for safety.", warnings
            
        # Check for dangerous DDL/DML keywords
        upper_query = clean_query.upper()
        for kw in DANGEROUS_KEYWORDS:
            if re.search(kw, upper_query):
                return False, f"SQL validation failed: Dangerous command '{kw.replace(r'\\b', '')}' detected in query.", warnings

        # Must start with SELECT or WITH
        if not (upper_query.startswith("SELECT") or upper_query.startswith("WITH")):
            return False, "SQL validation failed: Only SELECT or CTE (WITH ...) read-only queries are permitted.", warnings
            
        # Check for LIMIT clause recommendations
        if "LIMIT" not in upper_query:
            warnings.append("Query has no explicit LIMIT clause. Automatic cap of 10,000 rows will apply.")

        return True, clean_query, warnings
