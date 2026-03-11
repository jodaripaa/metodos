"""
exports/excel_exporter.py
--------------------------
Genera un archivo Excel (.xlsx) con los resultados del método numérico.
Usa openpyxl con formato profesional: colores, bordes y anchos de columna.
"""

import io
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import (
    Font, PatternFill, Alignment, Border, Side, numbers
)
from openpyxl.utils import get_column_letter


# ---- Colores ----
CLR_HEADER   = "0F172A"
CLR_PRIMARY  = "0EA5E9"
CLR_GREEN_BG = "DCFCE7"
CLR_GREEN_FG = "059669"
CLR_LIGHT    = "F8FAFC"
CLR_ALT      = "EFF6FF"
CLR_BORDER   = "CBD5E1"
CLR_WHITE    = "FFFFFF"
CLR_TITLE_FG = "E2E8F0"
CLR_LABEL    = "64748B"


def _thin_border():
    side = Side(style='thin', color=CLR_BORDER)
    return Border(left=side, right=side, top=side, bottom=side)


def _header_cell(ws, row, col, value):
    cell = ws.cell(row=row, column=col, value=value)
    cell.font      = Font(name='Calibri', bold=True, color=CLR_TITLE_FG, size=10)
    cell.fill      = PatternFill("solid", fgColor=CLR_HEADER)
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border    = _thin_border()
    return cell


def _data_cell(ws, row, col, value, bold=False, color=None, bg=None, fmt=None, align='center'):
    cell = ws.cell(row=row, column=col, value=value)
    cell.font      = Font(name='Calibri', bold=bold, size=9,
                          color=color or "1E293B")
    cell.alignment = Alignment(horizontal=align, vertical='center')
    cell.border    = _thin_border()
    if bg:
        cell.fill = PatternFill("solid", fgColor=bg)
    if fmt:
        cell.number_format = fmt
    return cell


def _write_summary_sheet(wb, result):
    """Hoja 1: Resumen de parámetros y resultado final."""
    ws = wb.active
    ws.title = "Resumen"
    ws.sheet_view.showGridLines = False

    # --- Título ---
    ws.merge_cells("A1:D1")
    title = ws["A1"]
    title.value     = "NumericalSolver — Reporte de Resultados"
    title.font      = Font(name='Calibri', bold=True, size=16, color=CLR_TITLE_FG)
    title.fill      = PatternFill("solid", fgColor=CLR_HEADER)
    title.alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 36

    ws.merge_cells("A2:D2")
    sub = ws["A2"]
    sub.value     = f"{result.method_name}  |  {datetime.now().strftime('%d/%m/%Y %H:%M')}"
    sub.font      = Font(name='Calibri', size=11, color=CLR_PRIMARY)
    sub.fill      = PatternFill("solid", fgColor="0F172A")
    sub.alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[2].height = 24

    # --- Parámetros ---
    ws.merge_cells("A4:D4")
    sec = ws["A4"]
    sec.value     = "PARÁMETROS DE ENTRADA"
    sec.font      = Font(name='Calibri', bold=True, size=10, color=CLR_TITLE_FG)
    sec.fill      = PatternFill("solid", fgColor="1E293B")
    sec.alignment = Alignment(horizontal='left', vertical='center', indent=1)
    ws.row_dimensions[4].height = 20

    params = [
        ("Método", result.method_name),
        ("f(x)", result.fx_expr),
        ("x₀ inicial", result.x0),
        ("Tolerancia", result.tolerance),
        ("Máx. iteraciones", len(result.iterations)),
    ]
    if hasattr(result, 'extra') and result.extra:
        if 'dfx_expr' in result.extra:
            params.insert(2, ("f'(x)", result.extra['dfx_expr']))
        elif 'gx_expr' in result.extra:
            params.insert(2, ("g(x)", result.extra['gx_expr']))
        elif 'x1' in result.extra:
            params.insert(3, ("x₁ inicial", result.extra['x1']))

    for i, (label, value) in enumerate(params, start=5):
        _data_cell(ws, i, 1, label, bold=True, bg=CLR_LIGHT, align='left')
        _data_cell(ws, i, 2, value, align='left')
        ws.merge_cells(f"B{i}:D{i}")

    # --- Resultado ---
    row = 5 + len(params) + 1
    ws.merge_cells(f"A{row}:D{row}")
    sec2 = ws[f"A{row}"]
    sec2.value     = "RESULTADO FINAL"
    sec2.font      = Font(name='Calibri', bold=True, size=10, color=CLR_TITLE_FG)
    sec2.fill      = PatternFill("solid", fgColor="1E293B")
    sec2.alignment = Alignment(horizontal='left', vertical='center', indent=1)
    ws.row_dimensions[row].height = 20

    results_data = [
        ("Raíz aproximada", result.root),
        ("f(raíz)",         result.f_root),
        ("Iteraciones",     len(result.iterations)),
        ("Convergió",       "Sí ✓" if result.converged else "No ✗"),
        ("Mensaje",         result.message),
    ]
    for j, (label, value) in enumerate(results_data, start=row + 1):
        is_root = label == "Raíz aproximada"
        bg_c = CLR_GREEN_BG if is_root else CLR_LIGHT
        fg_c = CLR_GREEN_FG if is_root else None
        _data_cell(ws, j, 1, label, bold=True, bg=bg_c, align='left')
        _data_cell(ws, j, 2, value, bold=is_root, color=fg_c, bg=bg_c,
                   align='left', fmt='0.0000000000' if is_root else None)
        ws.merge_cells(f"B{j}:D{j}")

    ws.column_dimensions['A'].width = 22
    ws.column_dimensions['B'].width = 45
    ws.column_dimensions['C'].width = 12
    ws.column_dimensions['D'].width = 12


def _write_iterations_sheet(wb, result):
    """Hoja 2: Tabla completa de iteraciones."""
    ws = wb.create_sheet(title="Iteraciones")
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = "A2"

    method = result.method_name

    if method == "Newton-Raphson":
        headers = ["Iteración", "x", "f(x)", "f'(x)", "x_nuevo", "Error |Δx|"]
        def row_data(s):
            return [s.iteration, s.x, s.fx, s.dfx, s.x_new, s.error]
    elif method == "Método Secante":
        headers = ["Iteración", "x₀", "x₁", "f(x₀)", "f(x₁)", "x_nuevo", "Error |Δx|"]
        def row_data(s):
            return [s.iteration, s.x0, s.x1, s.fx0, s.fx1, s.x_new, s.error]
    else:
        headers = ["Iteración", "x", "f(x)", "g(x)", "x_nuevo", "Error |Δx|"]
        def row_data(s):
            return [s.iteration, s.x, s.fx, s.gx, s.x_new, s.error]

    # Encabezados
    for col, h in enumerate(headers, 1):
        _header_cell(ws, 1, col, h)
    ws.row_dimensions[1].height = 22

    # Datos
    sci_fmt  = '0.00000000E+00'
    num_fmt  = '0.00000000'
    err_fmt  = '0.00E+00'

    for row_i, step in enumerate(result.iterations, start=2):
        values = row_data(step)
        is_last = row_i == len(result.iterations) + 1
        bg = CLR_GREEN_BG if is_last else (CLR_ALT if row_i % 2 == 0 else CLR_WHITE)
        fg = CLR_GREEN_FG if is_last else None

        for col_i, val in enumerate(values, 1):
            if col_i == 1:
                fmt = None
            elif col_i == len(values):
                fmt = err_fmt
            elif isinstance(val, float) and abs(val) > 1e4:
                fmt = sci_fmt
            elif isinstance(val, float):
                fmt = num_fmt
            else:
                fmt = None
            _data_cell(ws, row_i, col_i, val, bold=is_last,
                       color=fg, bg=bg, fmt=fmt)

    # Ancho de columnas
    col_widths = [9] + [18] * (len(headers) - 1)
    for ci, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(ci)].width = w


def generate_excel(result) -> bytes:
    """
    Genera el Excel completo y retorna los bytes del archivo.
    """
    wb = Workbook()
    _write_summary_sheet(wb, result)
    _write_iterations_sheet(wb, result)

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf.read()
