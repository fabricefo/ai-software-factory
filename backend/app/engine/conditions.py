"""Safe conditional edge evaluator for LangGraph transitions."""

from typing import Any, Dict


def evaluate_condition(expression: str, state: Dict[str, Any]) -> bool:
    """Safely evaluate a boolean condition expression against the current state.
    
    Supports:
    - Standard comparisons (==, !=, <, >, <=, >=)
    - Boolean operators (and, or, not, &&, ||, !)
    - Access to nested state keys (e.g. `state.review_status == 'approved'`)
    """
    if not expression or not expression.strip():
        return True

    clean_expr = expression.strip()
    
    # Normalize JS operators to Python equivalents
    clean_expr = clean_expr.replace("&&", " and ").replace("||", " or ")
    # Handle simple '!' negation when followed by a word or parenthesis
    import re
    clean_expr = re.sub(r'!\s*([a-zA-Z0-9_\.]+)', r'not \1', clean_expr)

    # Allowed safe primitives in eval
    safe_globals = {
        "__builtins__": {
            "True": True,
            "False": False,
            "None": None,
            "len": len,
            "str": str,
            "int": int,
            "float": float,
            "bool": bool,
        }
    }
    
    # Provide both 'state' object and top-level state variables directly
    class StateProxy(dict):
        def __getattr__(self, item: str) -> Any:
            return self.get(item, None)

    proxy = StateProxy(state)
    safe_locals = {**state, "state": proxy}

    try:
        result = eval(clean_expr, safe_globals, safe_locals)
        return bool(result)
    except Exception as e:
        print(f"[ConditionEvaluator] Evaluation error for '{expression}': {e}")
        return False
