"""
methods/newton_raphson.py
--------------------------
Implementación del Método de Newton-Raphson para encontrar raíces de f(x) = 0.

Fórmula iterativa:
    x_(n+1) = x_n - f(x_n) / f'(x_n)
"""

from dataclasses import dataclass, field
from src.utils.math_parser import parse_function


@dataclass
class IterationStep:
    iteration: int
    x: float
    fx: float
    dfx: float
    x_new: float
    error: float


@dataclass
class MethodResult:
    method_name: str = "Newton-Raphson"
    root: float = 0.0
    f_root: float = 0.0
    iterations: list = field(default_factory=list)
    converged: bool = False
    message: str = ""
    fx_expr: str = ""
    dfx_expr: str = ""
    x0: float = 0.0
    tolerance: float = 0.0
    extra: dict = field(default_factory=dict)


def solve(fx_expr, dfx_expr, x0, tolerance=1e-6, max_iter=100):
    """
    Ejecuta el método de Newton-Raphson.
    Retorna MethodResult con todas las iteraciones y la raíz encontrada.
    """
    result = MethodResult(
        fx_expr=fx_expr, dfx_expr=dfx_expr, x0=x0, tolerance=tolerance,
        extra={"dfx_expr": dfx_expr}
    )
    f  = parse_function(fx_expr)
    df = parse_function(dfx_expr)
    x = x0

    for i in range(1, max_iter + 1):
        fx  = f(x)
        dfx = df(x)

        if abs(dfx) < 1e-15:
            result.message = f"Derivada nula en iteración {i}. El método no puede continuar."
            break

        x_new = x - fx / dfx
        error = abs(x_new - x)

        result.iterations.append(IterationStep(
            iteration=i, x=x, fx=fx, dfx=dfx, x_new=x_new, error=error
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
