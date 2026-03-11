"""
methods/fixed_point.py
-----------------------
Implementación del Método de Punto Fijo (Aproximación Sucesiva).

Reescribe f(x) = 0  como  x = g(x) e itera:
    x_(n+1) = g(x_n)

Converge si |g'(x)| < 1 en el entorno de la raíz.
"""

from dataclasses import dataclass, field
from src.utils.math_parser import parse_function


@dataclass
class IterationStep:
    iteration: int
    x: float
    fx: float
    gx: float
    x_new: float
    error: float


@dataclass
class MethodResult:
    method_name: str = "Punto Fijo"
    root: float = 0.0
    f_root: float = 0.0
    iterations: list = field(default_factory=list)
    converged: bool = False
    message: str = ""
    fx_expr: str = ""
    gx_expr: str = ""
    x0: float = 0.0
    tolerance: float = 0.0
    extra: dict = field(default_factory=dict)


def solve(gx_expr, fx_expr, x0, tolerance=1e-6, max_iter=100):
    """
    Ejecuta el método de punto fijo.

    Args:
        gx_expr: Función iterativa g(x), reescritura de f(x)=0 como x=g(x)
        fx_expr: Función original f(x) para mostrar f(raíz)
        x0:      Aproximación inicial
    """
    result = MethodResult(
        fx_expr=fx_expr, gx_expr=gx_expr, x0=x0, tolerance=tolerance,
        extra={"gx_expr": gx_expr}
    )
    g = parse_function(gx_expr)
    f = parse_function(fx_expr)
    x = x0

    for i in range(1, max_iter + 1):
        fx   = f(x)
        x_new = g(x)

        if not (abs(x_new) < 1e10):
            result.message = f"El método diverge en iteración {i}. Prueba otra g(x) o x0 distinto."
            break

        error = abs(x_new - x)

        result.iterations.append(IterationStep(
            iteration=i, x=x, fx=fx, gx=x_new, x_new=x_new, error=error
        ))
        x = x_new

        if error < tolerance:
            result.converged = True
            result.message = f"Convergió en {i} iteraciones con error = {error:.2e}"
            break
    else:
        result.message = f"Máximo de {max_iter} iteraciones alcanzado sin converger."

    result.root   = x
    result.f_root = f(x)
    return result
