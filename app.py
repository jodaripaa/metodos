"""
app.py
------
Punto de entrada principal de la aplicación Flask.
Define todas las rutas y orquesta los módulos del proyecto.
"""

import json
from dataclasses import asdict
from flask import Flask, render_template, request, jsonify, send_file
import io

from src.methods import newton_raphson, secant, fixed_point
from src.utils.plotter import generate_plot, generate_convergence_plot
from src.exports.pdf_exporter import generate_pdf
from src.exports.excel_exporter import generate_excel
from src.presets import PRESETS

app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False


# ------------------------------------------------------------------ #
#  Helpers                                                             #
# ------------------------------------------------------------------ #

def result_to_dict(result):
    """Convierte un MethodResult a dict serializable para JSON."""
    d = {
        "method_name": result.method_name,
        "root":        result.root,
        "f_root":      result.f_root,
        "converged":   result.converged,
        "message":     result.message,
        "fx_expr":     result.fx_expr,
        "x0":          result.x0,
        "tolerance":   result.tolerance,
        "extra":       getattr(result, 'extra', {}),
        "iterations": [
            {k: v for k, v in vars(step).items()}
            for step in result.iterations
        ],
    }
    return d


def _store_result(result):
    """Guarda el último resultado en la sesión de la app (en memoria)."""
    app._last_result = result


def _get_result():
    return getattr(app, '_last_result', None)


# ------------------------------------------------------------------ #
#  Rutas principales                                                   #
# ------------------------------------------------------------------ #

@app.route("/")
def index():
    """Página principal con el solver."""
    return render_template("index.html", presets=PRESETS)


# ------------------------------------------------------------------ #
#  API: Resolver                                                       #
# ------------------------------------------------------------------ #

@app.route("/api/solve/newton", methods=["POST"])
def solve_newton():
    data = request.get_json()
    try:
        result = newton_raphson.solve(
            fx_expr   = data["fx"],
            dfx_expr  = data["dfx"],
            x0        = float(data["x0"]),
            tolerance = float(data.get("tolerance", 1e-6)),
            max_iter  = int(data.get("max_iter", 100)),
        )
        plot_b64 = generate_plot(data["fx"], result.root)
        conv_b64 = generate_convergence_plot([s.error for s in result.iterations])
        _store_result(result)
        return jsonify({
            "ok": True,
            "result": result_to_dict(result),
            "plot": plot_b64,
            "convergence_plot": conv_b64,
        })
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@app.route("/api/solve/secant", methods=["POST"])
def solve_secant():
    data = request.get_json()
    try:
        result = secant.solve(
            fx_expr   = data["fx"],
            x0        = float(data["x0"]),
            x1        = float(data["x1"]),
            tolerance = float(data.get("tolerance", 1e-6)),
            max_iter  = int(data.get("max_iter", 100)),
        )
        plot_b64 = generate_plot(data["fx"], result.root)
        conv_b64 = generate_convergence_plot([s.error for s in result.iterations])
        _store_result(result)
        return jsonify({
            "ok": True,
            "result": result_to_dict(result),
            "plot": plot_b64,
            "convergence_plot": conv_b64,
        })
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@app.route("/api/solve/fixed_point", methods=["POST"])
def solve_fixed_point():
    data = request.get_json()
    try:
        result = fixed_point.solve(
            gx_expr   = data["gx"],
            fx_expr   = data["fx"],
            x0        = float(data["x0"]),
            tolerance = float(data.get("tolerance", 1e-6)),
            max_iter  = int(data.get("max_iter", 100)),
        )
        plot_b64 = generate_plot(data["fx"], result.root)
        conv_b64 = generate_convergence_plot([s.error for s in result.iterations])
        _store_result(result)
        return jsonify({
            "ok": True,
            "result": result_to_dict(result),
            "plot": plot_b64,
            "convergence_plot": conv_b64,
        })
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 400


# ------------------------------------------------------------------ #
#  API: Exportar                                                       #
# ------------------------------------------------------------------ #

@app.route("/api/export/pdf", methods=["POST"])
def export_pdf():
    result = _get_result()
    if not result:
        return jsonify({"error": "No hay resultados para exportar"}), 400
    data     = request.get_json() or {}
    plot_b64 = data.get("plot", "")
    conv_b64 = data.get("convergence_plot", "")
    try:
        pdf_bytes = generate_pdf(result, plot_b64, conv_b64)
        return send_file(
            io.BytesIO(pdf_bytes),
            mimetype="application/pdf",
            as_attachment=True,
            download_name=f"reporte_{result.method_name.replace(' ', '_')}.pdf",
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/export/excel", methods=["POST"])
def export_excel():
    result = _get_result()
    if not result:
        return jsonify({"error": "No hay resultados para exportar"}), 400
    try:
        excel_bytes = generate_excel(result)
        return send_file(
            io.BytesIO(excel_bytes),
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            as_attachment=True,
            download_name=f"resultados_{result.method_name.replace(' ', '_')}.xlsx",
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5050)
