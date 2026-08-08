import ast
import sys
import multiprocessing
import traceback
import io
import contextlib
from typing import Dict, Any, Tuple, List
from app.config import settings

FORBIDDEN_IMPORTS = {"os", "subprocess", "socket", "sys", "shutil", "importlib", "urllib", "ctypes", "pickle", "builtins"}
FORBIDDEN_CALLS = {"eval", "exec", "__import__", "compile", "breakpoint"}

class CodeSecurityVisitor(ast.NodeVisitor):
    def __init__(self):
        self.errors: List[str] = []
        self.warnings: List[str] = []

    def visit_Import(self, node: ast.Import):
        for alias in node.names:
            module_base = alias.name.split('.')[0]
            if module_base in FORBIDDEN_IMPORTS:
                self.errors.append(f"Forbidden module import: '{alias.name}'")
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom):
        if node.module:
            module_base = node.module.split('.')[0]
            if module_base in FORBIDDEN_IMPORTS:
                self.errors.append(f"Forbidden module import from: '{node.module}'")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call):
        if isinstance(node.func, ast.Name):
            if node.func.id in FORBIDDEN_CALLS:
                self.errors.append(f"Forbidden function call: '{node.func.id}()'")
        elif isinstance(node.func, ast.Attribute):
            if node.func.attr in FORBIDDEN_CALLS:
                self.errors.append(f"Forbidden attribute call: '{node.func.attr}()'")
        self.generic_visit(node)

class PythonCodeSandbox:
    @staticmethod
    def validate_code(code_str: str) -> Tuple[bool, List[str]]:
        """
        Parses Python AST to check for safety violations.
        """
        try:
            tree = ast.parse(code_str)
        except SyntaxError as e:
            return False, [f"Syntax Error in generated Python code: {str(e)}"]

        visitor = CodeSecurityVisitor()
        visitor.visit(tree)
        
        if visitor.errors:
            return False, visitor.errors
        return True, []

    @staticmethod
    def execute_safe(code_str: str, global_vars: Dict[str, Any] = None, timeout: int = 30) -> Dict[str, Any]:
        """
        Validates and safely executes Python code string with AST check & stdout capture.
        """
        is_valid, errors = PythonCodeSandbox.validate_code(code_str)
        if not is_valid:
            return {
                "success": False,
                "error": "Code validation failed: " + "; ".join(errors),
                "stdout": "",
                "result_vars": {}
            }

        execution_scope = global_vars if global_vars is not None else {}
        
        stdout_capture = io.StringIO()
        try:
            with contextlib.redirect_stdout(stdout_capture):
                exec(code_str, execution_scope)
            
            # Filter non-serializable variables out of result
            result_vars = {
                k: v for k, v in execution_scope.items() 
                if not k.startswith("__") and not callable(v) and type(v).__name__ in [
                    "int", "float", "str", "bool", "list", "dict", "DataFrame", "Series", "ndarray", "dict"
                ]
            }

            return {
                "success": True,
                "error": None,
                "stdout": stdout_capture.getvalue(),
                "result_vars": result_vars
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Runtime Error during execution: {str(e)}\n{traceback.format_exc()}",
                "stdout": stdout_capture.getvalue(),
                "result_vars": {}
            }
