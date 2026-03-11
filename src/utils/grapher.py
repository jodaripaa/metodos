"""
grapher.py
----------
Módulo para generar gráficas de funciones matemáticas
y visualizar las raíces encontradas por los métodos numéricos.

Usa matplotlib con estilo oscuro para mantener coherencia con la UI.
"""

import io
import base64
import numpy as np
import matplotlib
matplotlib.use("Agg")  # Backend sin GUI para uso en servidor
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from src.utils.evaluator import make_function


# Paleta de colores coherente con el diseño de la UI
COLORS = {
    "bg"       : "#090b10",
    "surface"  : "#0f1219",
    "grid"     : "#1e2535",
    "text"     : "#94a3b8",
    "text_bright": "#e2e8f0",
    "newton"   : "#00e5ff",
    "secant"   : "#a78bfa",
    "fixed"    : "#34d399",
    "root"     : "#f59e0b",
    "zero_line": "#2a3448",
    "axis"     : "#2a3448",
}

METHOD_COLORS = {
    "Newton-Raphson": COLORS["newton"],
    "Secante"       : COLORS["secant"],
    "Punto Fijo"    : COLORS["fixed"],
}


def _fig_to_base64(fig) -> str:
    """Convierte una figura matplotlib a string base64 para incrustar en HTML."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=130, bbox_inches="tight",
                facecolor=COLORS["bg"], edgecolor="none")
    buf.seek(0)
    img_b64 = base64.b64encode(buf.read()).decode("utf-8")
    plt.close(fig)
    return img_b64


def _get_plot_range(root: float, x0: float, x1: float = None) -> tuple:
    """Determina un rango inteligente para graficar la función."""
    center = root
    span = max(abs(root - x0) * 2.5, 3.0)
    if x1 is not None:
        span = max(span, abs(root - x1) * 2.5)
    return center - span, center + span


def generate_function_plot(result: dict) -> str:
    """
    Genera la gráfica principal de la función con la raíz marcada.

    Parámetros:
        result : Diccionario retornado por cualquiera de los métodos numéricos.

    Retorna:
        String base64 de la imagen PNG.
    """
    fx_expr = result["func_expr"]
    root    = result["root"]
    method  = result["method"]
    x0      = result["x0"]
    x1      = result.get("x1", None)

    color = METHOD_COLORS.get(method, COLORS["newton"])

    try:
        f = make_function(fx_expr)
    except Exception:
        return ""

    # Rango de graficación
    x_min, x_max = _get_plot_range(root, x0, x1)
    x_vals = np.linspace(x_min, x_max, 800)

    # Evaluar con manejo de errores en cada punto
    y_vals = []
    for xv in x_vals:
        try:
            yv = f(float(xv))
            y_vals.append(yv if abs(yv) < 1e6 else np.nan)
        except Exception:
            y_vals.append(np.nan)
    y_vals = np.array(y_vals)

    # Limitar eje Y para mejor visualización
    valid = y_vals[np.isfinite(y_vals)]
    if len(valid) == 0:
        return ""
    y_center = np.median(valid)
    y_span   = min(np.std(valid) * 4 + 1, 20)
    y_min    = y_center - y_span
    y_max    = y_center + y_span

    # --- Configurar figura ---
    fig, ax = plt.subplots(figsize=(9, 5))
    fig.patch.set_facecolor(COLORS["bg"])
    ax.set_facecolor(COLORS["surface"])

    # Grid sutil
    ax.grid(True, color=COLORS["grid"], linewidth=0.6, alpha=0.7, linestyle="--")
    ax.set_axisbelow(True)

    # Ejes X e Y como líneas blancas sutiles
    ax.axhline(0, color=COLORS["zero_line"], linewidth=1.2, alpha=0.8)
    ax.axvline(0, color=COLORS["zero_line"], linewidth=0.8, alpha=0.5)

    # Curva de la función
    ax.plot(x_vals, y_vals, color=color, linewidth=2.2,
            label=f"f(x) = {fx_expr}", alpha=0.9)

    # Sombreado bajo la curva cerca de la raíz (efecto visual)
    ax.fill_between(x_vals, y_vals, 0,
                    where=(y_vals >= 0), alpha=0.06, color=color)
    ax.fill_between(x_vals, y_vals, 0,
                    where=(y_vals < 0), alpha=0.04, color=color)

    # Punto de la raíz
    try:
        f_root = f(root)
        ax.plot(root, 0, "o", color=COLORS["root"],
                markersize=10, zorder=6, label=f"Raíz ≈ {root:.6f}")
        # Línea vertical punteada hacia la raíz
        ax.axvline(root, color=COLORS["root"], linewidth=1.2,
                   linestyle=":", alpha=0.7)
        # Etiqueta de la raíz
        ax.annotate(
            f"  x ≈ {root:.5f}",
            xy=(root, 0),
            xytext=(root + (x_max - x_min) * 0.03, y_span * 0.12),
            color=COLORS["root"],
            fontsize=9,
            fontfamily="monospace",
            arrowprops=dict(arrowstyle="->", color=COLORS["root"], lw=1.2),
        )
    except Exception:
        pass

    # Punto de inicio x0
    try:
        y_x0 = f(x0)
        if y_min <= y_x0 <= y_max:
            ax.plot(x0, y_x0, "^", color="#64748b",
                    markersize=8, zorder=5, label=f"x₀ = {x0}", alpha=0.8)
    except Exception:
        pass

    # Punto de inicio x1 (Secante)
    if x1 is not None:
        try:
            y_x1 = f(x1)
            if y_min <= y_x1 <= y_max:
                ax.plot(x1, y_x1, "s", color="#64748b",
                        markersize=8, zorder=5, label=f"x₁ = {x1}", alpha=0.8)
        except Exception:
            pass

    # Estilos del plot
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)
    ax.set_xlabel("x", color=COLORS["text"], fontsize=10, labelpad=8)
    ax.set_ylabel("f(x)", color=COLORS["text"], fontsize=10, labelpad=8)
    ax.set_title(f"f(x) = {fx_expr}  —  Método {method}",
                 color=COLORS["text_bright"], fontsize=11, pad=14)

    ax.tick_params(colors=COLORS["text"], labelsize=8)
    for spine in ax.spines.values():
        spine.set_edgecolor(COLORS["grid"])

    legend = ax.legend(
        facecolor=COLORS["surface"],
        edgecolor=COLORS["grid"],
        labelcolor=COLORS["text_bright"],
        fontsize=8.5,
        loc="best",
    )

    plt.tight_layout(pad=1.5)
    return _fig_to_base64(fig)


def generate_convergence_plot(result: dict) -> str:
    """
    Genera la gráfica de convergencia del error a través de las iteraciones.

    Muestra cómo el error disminuye (idealmente de forma logarítmica)
    con cada iteración del método.
    """
    iterations = result.get("iterations", [])
    method     = result["method"]
    tolerance  = result["tolerance"]

    if not iterations:
        return ""

    color  = METHOD_COLORS.get(method, COLORS["newton"])
    errors = [it["error"] for it in iterations]
    iters  = list(range(1, len(errors) + 1))

    fig, ax = plt.subplots(figsize=(9, 4))
    fig.patch.set_facecolor(COLORS["bg"])
    ax.set_facecolor(COLORS["surface"])

    ax.grid(True, color=COLORS["grid"], linewidth=0.6, alpha=0.7, linestyle="--")
    ax.set_axisbelow(True)

    # Línea de errores
    ax.semilogy(iters, errors, "o-", color=color, linewidth=2,
                markersize=7, label="Error |Δx|", zorder=4)

    # Área bajo la curva
    ax.fill_between(iters, errors, alpha=0.1, color=color)

    # Línea de tolerancia
    ax.axhline(tolerance, color=COLORS["root"], linewidth=1.5,
               linestyle="--", alpha=0.9, label=f"Tolerancia = {tolerance}")

    ax.set_xlabel("Iteración", color=COLORS["text"], fontsize=10, labelpad=8)
    ax.set_ylabel("Error (escala log)", color=COLORS["text"], fontsize=10, labelpad=8)
    ax.set_title(f"Convergencia del Error — Método {method}",
                 color=COLORS["text_bright"], fontsize=11, pad=14)

    ax.set_xticks(iters)
    ax.tick_params(colors=COLORS["text"], labelsize=8)
    for spine in ax.spines.values():
        spine.set_edgecolor(COLORS["grid"])

    legend = ax.legend(
        facecolor=COLORS["surface"],
        edgecolor=COLORS["grid"],
        labelcolor=COLORS["text_bright"],
        fontsize=9,
    )

    plt.tight_layout(pad=1.5)
    return _fig_to_base64(fig)
