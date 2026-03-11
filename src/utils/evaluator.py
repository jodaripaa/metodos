"""
evaluator.py
------------
Módulo para evaluar expresiones matemáticas de forma segura.
Convierte strings como "x^3 - 2*x - 5" en funciones Python evaluables.
"""

import math
import re


# Funciones matemáticas permitidas en el contexto de evaluación
SAFE_MATH_ENV = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "exp": math.exp,
    "log": math.log,
    "log10": math.log10,
    "sqrt": math.sqrt,
    "abs": abs,
    "pi": math.pi,
    "e": math.e,
}


def preprocess(expr: str) -> str:
    """
    Preprocesa una expresión matemática del usuario para hacerla
    compatible con Python.

    Transformaciones:
      - x^n  →  x**n
      - 2x   →  2*x
      - x2   →  x*2  (cuando aplique)
    """
    expr = expr.strip()
    # Convertir potencias: ^ → **
    expr = expr.replace("^", "**")
    # Multiplicación implícita: 2x → 2*x
    expr = re.sub(r'(\d)(x)', r'\1*x', expr)
    # Multiplicación implícita: x2 → x*2 (ej: x2 como variable no estándar)
    expr = re.sub(r'(x)(\d)', r'x*\2', expr)
    return expr


def make_function(expr: str):
    """
    Convierte una expresión string en una función Python f(x).

    Parámetros:
        expr: Expresión matemática como string. Ej: "x**3 - 2*x - 5"

    Retorna:
        callable: Función f(x) evaluable.

    Lanza:
        ValueError: Si la expresión es inválida o contiene código peligroso.
    """
    processed = preprocess(expr)

    # Validación de seguridad: bloquear palabras reservadas peligrosas
    # Usamos \b (word boundary) para evitar falsos positivos (ej: "cos" no debe detectar "os")
    import re as _re
    forbidden_patterns = [
        r"\bimport\b", r"\bexec\b", r"\beval\b", r"__",
        r"\bopen\b", r"\bos\b", r"\bsys\b", r"\bsubprocess\b",
    ]
    for pat in forbidden_patterns:
        if _re.search(pat, processed):
            raise ValueError("Expresión inválida: contiene código no permitido")

    def f(x: float) -> float:
        try:
            env = {**SAFE_MATH_ENV, "x": x}
            result = eval(processed, {"__builtins__": {}}, env)
            if not math.isfinite(result):
                raise ValueError("El resultado no es finito")
            return float(result)
        except ZeroDivisionError:
            raise ValueError(f"División por cero al evaluar en x={x}")
        except Exception as ex:
            raise ValueError(f"Error evaluando f({x}): {ex}")

    # Validar que la expresión compila correctamente con un valor de prueba
    try:
        f(1.0)
    except ValueError:
        pass  # Errores aritméticos en x=1 son aceptables
    except Exception as ex:
        raise ValueError(f"Expresión inválida: {ex}")

    return f


def validate_expression(expr: str) -> tuple[bool, str]:
    """
    Valida si una expresión matemática es sintácticamente correcta.

    Retorna:
        (True, "") si es válida.
        (False, mensaje_error) si es inválida.
    """
    try:
        make_function(expr)
        return True, ""
    except ValueError as e:
        return False, str(e)
    except Exception as e:
        return False, f"Expresión no reconocida: {e}"
