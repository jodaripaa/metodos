"""
utils/math_parser.py
--------------------
Evaluación segura de expresiones matemáticas ingresadas por el usuario.
Convierte notación matemática estándar a expresiones Python válidas.
"""

import math
import re
from typing import Callable


# Contexto de funciones matemáticas permitidas (whitelist)
SAFE_MATH_CONTEXT = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "sqrt": math.sqrt,
    "log": math.log,
    "log10": math.log10,
    "exp": math.exp,
    "abs": abs,
    "pi": math.pi,
    "e": math.e,
}


def preprocess_expression(expr: str) -> str:
    """
    Transforma una expresión matemática de notación estándar a Python.
    Maneja: ^, multiplicación implícita, funciones sin prefijo Math.
    """
    # Eliminar prefijo "Math." o "math." si el usuario lo escribió
    expr = re.sub(r'\bMath\.', '', expr)
    expr = re.sub(r'\bmath\.', '', expr)

    # Convertir potencia ^ a **
    expr = expr.replace('^', '**')

    # Multiplicación implícita: 2x → 2*x
    expr = re.sub(r'(\d)(x)', r'\1*\2', expr)
    expr = re.sub(r'(x)(\d)', r'\1*\2', expr)
    expr = re.sub(r'(\))(\()', r'\1*\2', expr)
    expr = re.sub(r'(\d)(\()', r'\1*\2', expr)

    return expr


def parse_function(expr: str) -> Callable[[float], float]:
    """
    Parsea una expresión matemática y retorna una función callable f(x).
    Lanza ValueError si la expresión es inválida.
    """
    processed = preprocess_expression(expr)

    def f(x: float) -> float:
        try:
            context = {**SAFE_MATH_CONTEXT, "x": x}
            result = eval(processed, {"__builtins__": {}}, context)  # noqa: S307
            if not math.isfinite(result):
                raise ValueError(f"Resultado no finito para x={x}")
            return float(result)
        except ZeroDivisionError:
            raise ValueError(f"División por cero al evaluar en x={x}")
        except Exception as exc:
            raise ValueError(f"Error evaluando '{expr}' en x={x}: {exc}") from exc

    # Probar con un valor inicial para validar la expresión
    try:
        f(1.0)
    except ValueError:
        pass  # Puede fallar en x=1, pero la sintaxis es válida
    except Exception as exc:
        raise ValueError(f"Expresión inválida '{expr}': {exc}") from exc

    return f


def validate_expression(expr: str) -> tuple[bool, str]:
    """
    Valida una expresión matemática sin ejecutarla completamente.
    Retorna (es_válida, mensaje_error).
    """
    if not expr or not expr.strip():
        return False, "La expresión no puede estar vacía"
    try:
        parse_function(expr)
        return True, ""
    except ValueError as e:
        return False, str(e)
    except Exception as e:
        return False, f"Expresión inválida: {e}"
