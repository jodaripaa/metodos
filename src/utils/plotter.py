"""
utils/plotter.py
-----------------
Genera gráficas de f(x) con la raíz marcada usando Matplotlib.
Retorna la imagen como base64 para embeber directamente en HTML.
"""

import base64
import io
import math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from src.utils.math_parser import parse_function


def generate_plot(fx_expr: str, root: float, x_range: tuple = None) -> str:
    """
    Genera una gráfica de f(x) con la raíz marcada.

    Args:
        fx_expr:  Expresión de f(x)
        root:     Raíz aproximada encontrada
        x_range:  (x_min, x_max) rango del gráfico. Si None, se calcula automáticamente.

    Returns:
        String base64 de la imagen PNG.
    """
    f = parse_function(fx_expr)

    # Calcular rango automáticamente alrededor de la raíz
    if x_range is None:
        margin = max(3.0, abs(root) * 0.8)
        x_min  = root - margin
        x_max  = root + margin
    else:
        x_min, x_max = x_range

    x_vals = np.linspace(x_min, x_max, 800)

    # Evaluar f(x) con manejo de errores (asíntotas, etc.)
    y_vals = []
    for xv in x_vals:
        try:
            yv = f(float(xv))
            y_vals.append(yv if math.isfinite(yv) else None)
        except Exception:
            y_vals.append(None)

    # Recortar valores extremos para una mejor visualización
    finite_vals = [y for y in y_vals if y is not None]
    if not finite_vals:
        return ""

    y_median = float(np.median(finite_vals))
    y_clip   = max(abs(y_median) * 5, 10)
    y_vals   = [min(y_clip, max(-y_clip, y)) if y is not None else None for y in y_vals]

    # ---- Estilo ----
    bg_color   = "#0f1219"
    grid_color = "#1e2535"
    line_color = "#00e5ff"
    root_color = "#10b981"
    zero_color = "#2a3448"
    text_color = "#94a3b8"

    fig, ax = plt.subplots(figsize=(9, 5))
    fig.patch.set_facecolor(bg_color)
    ax.set_facecolor(bg_color)

    # Separar segmentos en None (discontinuidades)
    segments_x, segments_y = [], []
    seg_x, seg_y = [], []
    for xv, yv in zip(x_vals, y_vals):
        if yv is None:
            if seg_x:
                segments_x.append(seg_x); segments_y.append(seg_y)
                seg_x, seg_y = [], []
        else:
            seg_x.append(xv); seg_y.append(yv)
    if seg_x:
        segments_x.append(seg_x); segments_y.append(seg_y)

    # Trazar curva por segmentos
    for sx, sy in zip(segments_x, segments_y):
        ax.plot(sx, sy, color=line_color, linewidth=2.2, zorder=3)

    # Línea y = 0
    ax.axhline(0, color=zero_color, linewidth=1.2, zorder=2)
    ax.axvline(0, color=zero_color, linewidth=0.8, zorder=2)

    # Marcar la raíz
    try:
        f_root = f(root)
        if math.isfinite(f_root):
            ax.axvline(root, color=root_color, linewidth=1.2, linestyle='--', alpha=0.6, zorder=2)
            ax.scatter([root], [0], color=root_color, s=90, zorder=5, label=f"Raíz ≈ {root:.6f}")
            ax.scatter([root], [f_root], color="#f59e0b", s=60, zorder=5, marker='x', linewidths=2)
    except Exception:
        pass

    # Grid
    ax.grid(True, color=grid_color, linewidth=0.6, zorder=1)
    ax.set_xlabel("x", color=text_color, fontsize=11)
    ax.set_ylabel("f(x)", color=text_color, fontsize=11)
    ax.set_title(f"f(x) = {fx_expr}", color="#e2e8f0", fontsize=12, pad=12)

    # Colores de ejes
    for spine in ax.spines.values():
        spine.set_edgecolor(grid_color)
    ax.tick_params(colors=text_color, labelsize=9)

    legend = ax.legend(facecolor="#131720", edgecolor=grid_color, labelcolor=root_color, fontsize=10)

    plt.tight_layout()

    # Convertir a base64
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=130, bbox_inches='tight', facecolor=bg_color)
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode('utf-8')


def generate_convergence_plot(errors: list[float]) -> str:
    """
    Gráfica de convergencia del error por iteración (escala logarítmica).
    """
    if len(errors) < 2:
        return ""

    bg_color   = "#0f1219"
    grid_color = "#1e2535"
    text_color = "#94a3b8"

    fig, ax = plt.subplots(figsize=(9, 4))
    fig.patch.set_facecolor(bg_color)
    ax.set_facecolor(bg_color)

    iters = list(range(1, len(errors) + 1))
    ax.semilogy(iters, errors, color="#a78bfa", linewidth=2, marker='o',
                markersize=5, markerfacecolor="#7c3aed", zorder=3)

    ax.grid(True, color=grid_color, linewidth=0.6, zorder=1, which='both')
    ax.set_xlabel("Iteración", color=text_color, fontsize=11)
    ax.set_ylabel("Error |Δx| (log)", color=text_color, fontsize=11)
    ax.set_title("Convergencia del error", color="#e2e8f0", fontsize=12, pad=10)

    for spine in ax.spines.values():
        spine.set_edgecolor(grid_color)
    ax.tick_params(colors=text_color, labelsize=9)
    ax.xaxis.set_major_locator(ticker.MaxNLocator(integer=True))

    plt.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=130, bbox_inches='tight', facecolor=bg_color)
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode('utf-8')
