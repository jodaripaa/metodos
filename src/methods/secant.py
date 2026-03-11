"""
methods/secant.py
------------------
Implementación del Método de la Secante para encontrar raíces de f(x) = 0.

No requiere derivada. Aproxima f'(x) con una recta secante:
    x_(n+1) = x_n - f(x_n) * (x_n - x_(n-1)) / (f(x_n) - f(x_(n-1)))
"""

from dataclasses import dataclass, field
from src.utils.math_parser import parse_function


@dataclass
class IterationStep:
    iteration: int
    x0: float
    x1: float
    fx0: float
    fx1: float
    x_new: float
    error: float


@dataclass
class MethodResult:
    method_name: str = "Método Secante"
    root: float = 0.0
    f_root: float = 0.0
    iterations: list = field(default_factory=list)
    converged: bool = False
    message: str = ""
    fx_expr: str = ""
    x0: float = 0.0
    x1: float = 0.0
    tolerance: float = 0.0
    extra: dict = field(default_factory=dict)


def solve(fx_expr, x0, x1, tolerance=1e-6, max_iter=100):
    """
    Ejecuta el método de la Secante.
    Requiere dos puntos iniciales x0 y x1 distintos.
    """
    result = MethodResult(
        fx_expr=fx_expr, x0=x0, x1=x1, tolerance=tolerance,
        extra={"x1": x1}
    )
    f = parse_function(fx_expr)
    xp, xc = x0, x1   # x_previo, x_actual

    for i in range(1, max_iter + 1):
        fp = f(xp)
        fc = f(xc)
        denom = fc - fp

        if abs(denom) < 1e-15:
            result.message = f"f(x1) - f(x0) ≈ 0 en iteración {i}. Puntos demasiado cercanos."
            break

        # Fórmula de la secante
        x_new = xc - fc * (xc - xp) / denom
        error = abs(x_new - xc)

        result.iterations.append(IterationStep(
            iteration=i, x0=xp, x1=xc, fx0=fp, fx1=fc, x_new=x_new, error=error
        ))
        xp, xc = xc, x_new

        if error < tolerance:
            result.converged = True
            result.message = f"Convergió en {i} iteraciones con error = {error:.2e}"
            break
    else:
        result.message = f"Máximo de {max_iter} iteraciones alcanzado sin converger."

    result.root   = xc
    result.f_root = f(xc)
    return result
