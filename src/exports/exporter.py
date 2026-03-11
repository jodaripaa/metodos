"""
exporter.py
-----------
Módulo para exportar resultados de los métodos numéricos
a formatos PDF y Excel (.xlsx).
"""

import io
import base64
from datetime import datetime

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph,
    Spacer, HRFlowable, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT

import openpyxl
from openpyxl.styles import (
    Font, PatternFill, Alignment, Border, Side
)
from openpyxl.utils import get_column_letter


# ─── Colores del tema ─────────────────────────────────────────────────────────
DARK_BG    = colors.HexColor("#0f1219")
DARK_CARD  = colors.HexColor("#131720")
ACCENT     = colors.HexColor("#00e5ff")
ACCENT_SEC = colors.HexColor("#a78bfa")
ACCENT_FP  = colors.HexColor("#34d399")
TEXT_DIM   = colors.HexColor("#94a3b8")
TEXT_MAIN  = colors.HexColor("#e2e8f0")
GREEN      = colors.HexColor("#10b981")
RED        = colors.HexColor("#f43f5e")
AMBER      = colors.HexColor("#f59e0b")
BORDER_C   = colors.HexColor("#1e2535")

METHOD_ACCENT = {
    "Newton-Raphson": ACCENT,
    "Secante"       : ACCENT_SEC,
    "Punto Fijo"    : ACCENT_FP,
}

# ─── EXPORTAR A PDF ────────────────────────────────────────────────────────────

def export_pdf(result: dict, graph_b64: str = None) -> bytes:
    """
    Genera un informe PDF completo con los resultados del método numérico.

    Parámetros:
        result   : Diccionario de resultados del método.
        graph_b64: Imagen de la gráfica en base64 (opcional).

    Retorna:
        bytes del PDF generado.
    """
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=2*cm, rightMargin=2*cm,
        topMargin=2*cm,  bottomMargin=2*cm,
    )

    method  = result["method"]
    accent  = METHOD_ACCENT.get(method, ACCENT)
    styles  = getSampleStyleSheet()
    story   = []

    # ── Estilos personalizados ──────────────────────────────────────────────
    title_style = ParagraphStyle(
        "Title", parent=styles["Heading1"],
        fontSize=20, textColor=TEXT_MAIN,
        spaceAfter=4, alignment=TA_CENTER,
        fontName="Helvetica-Bold",
    )
    subtitle_style = ParagraphStyle(
        "Subtitle", parent=styles["Normal"],
        fontSize=11, textColor=accent,
        spaceAfter=2, alignment=TA_CENTER,
        fontName="Helvetica-Bold",
    )
    label_style = ParagraphStyle(
        "Label", parent=styles["Normal"],
        fontSize=9, textColor=TEXT_DIM,
        fontName="Helvetica",
    )
    mono_style = ParagraphStyle(
        "Mono", parent=styles["Normal"],
        fontSize=9, textColor=TEXT_MAIN,
        fontName="Courier",
    )
    section_style = ParagraphStyle(
        "Section", parent=styles["Normal"],
        fontSize=11, textColor=accent,
        spaceBefore=12, spaceAfter=6,
        fontName="Helvetica-Bold",
    )

    # ── Encabezado ─────────────────────────────────────────────────────────
    story.append(Paragraph("NumericalSolver", title_style))
    story.append(Paragraph(f"Método {method}", subtitle_style))
    story.append(Spacer(1, 0.3*cm))
    story.append(HRFlowable(width="100%", thickness=1,
                             color=accent, spaceAfter=0.4*cm))

    # ── Datos del problema ──────────────────────────────────────────────────
    now = datetime.now().strftime("%d/%m/%Y %H:%M")
    info_data = [
        ["Campo", "Valor"],
        ["Función f(x)",   result.get("func_expr", "—")],
        ["Iteraciones",    str(result.get("iter_count", "—"))],
        ["Tolerancia",     str(result.get("tolerance", "—"))],
        ["x₀",             str(result.get("x0", "—"))],
    ]
    if result.get("x1") is not None:
        info_data.append(["x₁", str(result["x1"])])
    if result.get("gfunc_expr"):
        info_data.append(["g(x)", result["gfunc_expr"]])
    info_data.append(["Fecha", now])

    story.append(Paragraph("Configuración del Problema", section_style))
    info_table = Table(info_data, colWidths=[5*cm, 11*cm])
    info_table.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,0), DARK_BG),
        ("TEXTCOLOR",   (0,0), (-1,0), accent),
        ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,-1), 9),
        ("BACKGROUND",  (0,1), (-1,-1), DARK_CARD),
        ("TEXTCOLOR",   (0,1), (0,-1), TEXT_DIM),
        ("TEXTCOLOR",   (1,1), (1,-1), TEXT_MAIN),
        ("FONTNAME",    (1,1), (1,-1), "Courier"),
        ("GRID",        (0,0), (-1,-1), 0.5, BORDER_C),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [DARK_CARD, DARK_BG]),
        ("TOPPADDING",  (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING", (0,0), (-1,-1), 8),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 0.5*cm))

    # ── Resultado final ──────────────────────────────────────────────────────
    story.append(Paragraph("Resultado Final", section_style))
    converged = result.get("converged", False)
    status_color = GREEN if converged else RED

    result_data = [
        ["Raíz Aproximada", "f(Raíz)", "Estado"],
        [
            f"{result.get('root', 0):.10f}",
            f"{result.get('f_root', 0):.2e}",
            "✓ Convergió" if converged else "✗ Máx. iteraciones",
        ]
    ]
    res_table = Table(result_data, colWidths=[6*cm, 5*cm, 5*cm])
    res_table.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,0), DARK_BG),
        ("TEXTCOLOR",   (0,0), (-1,0), accent),
        ("FONTNAME",    (0,0), (-1,0), "Helvetica-Bold"),
        ("BACKGROUND",  (0,1), (-1,1), DARK_CARD),
        ("TEXTCOLOR",   (0,1), (1,1), TEXT_MAIN),
        ("TEXTCOLOR",   (2,1), (2,1), status_color),
        ("FONTNAME",    (0,1), (1,1), "Courier-Bold"),
        ("FONTSIZE",    (0,1), (1,1), 10),
        ("FONTNAME",    (2,1), (2,1), "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,-1), 9),
        ("GRID",        (0,0), (-1,-1), 0.5, BORDER_C),
        ("ALIGN",       (0,0), (-1,-1), "CENTER"),
        ("TOPPADDING",  (0,0), (-1,-1), 8),
        ("BOTTOMPADDING", (0,0), (-1,-1), 8),
    ]))
    story.append(res_table)
    story.append(Spacer(1, 0.5*cm))

    # ── Tabla de iteraciones ─────────────────────────────────────────────────
    story.append(Paragraph("Tabla de Iteraciones", section_style))

    iterations = result.get("iterations", [])
    method_name = result["method"]

    if method_name == "Newton-Raphson":
        headers = ["Iter.", "x", "f(x)", "f'(x)", "x_nuevo", "Error ε"]
        rows = [
            [
                str(it["step_label"].split()[-1]),
                f"{it['x_current']:.8f}",
                f"{it['fx']:.8f}",
                f"{it['dfx']:.8f}",
                f"{it['x_new']:.8f}",
                f"{it['error']:.2e}",
            ]
            for it in iterations
        ]
    elif method_name == "Secante":
        headers = ["Iter.", "x₀", "x₁", "f(x₀)", "f(x₁)", "x_nuevo", "Error ε"]
        rows = [
            [
                str(it["step_label"].split()[-1]),
                f"{it['x0']:.8f}",
                f"{it['x1']:.8f}",
                f"{it['fx0']:.8f}",
                f"{it['fx1']:.8f}",
                f"{it['x_new']:.8f}",
                f"{it['error']:.2e}",
            ]
            for it in iterations
        ]
    else:  # Punto Fijo
        headers = ["Iter.", "x", "f(x)", "g(x) = x_nuevo", "Error ε"]
        rows = [
            [
                str(it["step_label"].split()[-1]),
                f"{it['x']:.8f}",
                f"{it['fx']:.8f}",
                f"{it['gx']:.8f}",
                f"{it['error']:.2e}",
            ]
            for it in iterations
        ]

    col_count = len(headers)
    col_width = 16.5 * cm / col_count

    table_data = [headers] + rows
    iter_table = Table(table_data, colWidths=[col_width] * col_count,
                       repeatRows=1)

    # Estilo de filas alternas
    row_styles = [
        ("BACKGROUND", (0,0), (-1,0), DARK_BG),
        ("TEXTCOLOR",  (0,0), (-1,0), accent),
        ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",   (0,0), (-1,-1), 8),
        ("FONTNAME",   (0,1), (-1,-1), "Courier"),
        ("TEXTCOLOR",  (0,1), (-1,-1), TEXT_DIM),
        ("GRID",       (0,0), (-1,-1), 0.4, BORDER_C),
        ("ALIGN",      (0,0), (-1,-1), "CENTER"),
        ("TOPPADDING", (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
    ]
    for idx, row in enumerate(rows):
        bg = DARK_CARD if idx % 2 == 0 else DARK_BG
        row_styles.append(("BACKGROUND", (0, idx+1), (-1, idx+1), bg))
        # Última fila resaltada si convergió
        if idx == len(rows) - 1 and converged:
            row_styles.append(("TEXTCOLOR", (0, idx+1), (-1, idx+1), GREEN))

    iter_table.setStyle(TableStyle(row_styles))
    story.append(iter_table)

    # ── Imagen de la gráfica ─────────────────────────────────────────────────
    if graph_b64:
        from reportlab.platypus import Image as RLImage
        img_bytes = base64.b64decode(graph_b64)
        img_buf = io.BytesIO(img_bytes)
        story.append(Spacer(1, 0.5*cm))
        story.append(Paragraph("Gráfica de la Función", section_style))
        img = RLImage(img_buf, width=16*cm, height=9*cm)
        story.append(img)

    # ── Pie de página ────────────────────────────────────────────────────────
    story.append(Spacer(1, 0.5*cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_C))
    story.append(Paragraph(
        f"NumericalSolver — Generado el {now}",
        ParagraphStyle("Footer", parent=styles["Normal"],
                       fontSize=7, textColor=TEXT_DIM,
                       alignment=TA_CENTER, spaceBefore=4)
    ))

    doc.build(story)
    buf.seek(0)
    return buf.read()


# ─── EXPORTAR A EXCEL ──────────────────────────────────────────────────────────

def export_excel(result: dict) -> bytes:
    """
    Genera un archivo Excel con los resultados del método numérico.

    Incluye:
        - Hoja de resumen con parámetros y resultado final.
        - Hoja de iteraciones con todos los valores calculados.
    """
    wb = openpyxl.Workbook()

    method = result["method"]

    # Colores para Excel
    BG_DARK  = "090B10"
    BG_CARD  = "131720"
    BG_SURF  = "0F1219"
    COL_MAIN = "E2E8F0"
    COL_DIM  = "64748B"
    COL_MAP  = {
        "Newton-Raphson": "00E5FF",
        "Secante"       : "A78BFA",
        "Punto Fijo"    : "34D399",
    }
    ACCENT_HEX = COL_MAP.get(method, "00E5FF")
    GREEN_HEX  = "10B981"
    RED_HEX    = "F43F5E"
    AMBER_HEX  = "F59E0B"

    def hfill(hex_color):
        return PatternFill("solid", fgColor=hex_color)

    def hfont(hex_color, bold=False, size=10, mono=False):
        name = "Courier New" if mono else "Calibri"
        return Font(color=hex_color, bold=bold, size=size, name=name)

    def border_thin():
        side = Side(style="thin", color="1E2535")
        return Border(left=side, right=side, top=side, bottom=side)

    def center_align():
        return Alignment(horizontal="center", vertical="center")

    # ── Hoja 1: Resumen ──────────────────────────────────────────────────────
    ws1 = wb.active
    ws1.title = "Resumen"
    ws1.sheet_view.showGridLines = False

    # Título
    ws1.merge_cells("A1:F1")
    ws1["A1"] = "NumericalSolver — Resultados"
    ws1["A1"].font    = hfont(ACCENT_HEX, bold=True, size=14)
    ws1["A1"].fill    = hfill(BG_DARK)
    ws1["A1"].alignment = center_align()

    ws1.merge_cells("A2:F2")
    ws1["A2"] = f"Método: {method}"
    ws1["A2"].font      = hfont(COL_MAIN, bold=True, size=11)
    ws1["A2"].fill      = hfill(BG_CARD)
    ws1["A2"].alignment = center_align()

    ws1.row_dimensions[1].height = 28
    ws1.row_dimensions[2].height = 22

    # Parámetros
    params = [
        ("Función f(x)",  result.get("func_expr", "—")),
        ("x₀ inicial",    result.get("x0", "—")),
        ("Tolerancia",    result.get("tolerance", "—")),
        ("Máx. iteraciones", result.get("max_iter", "—")),
        ("Iteraciones realizadas", result.get("iter_count", "—")),
        ("Raíz aproximada", f"{result.get('root', 0):.10f}"),
        ("f(Raíz)",       f"{result.get('f_root', 0):.2e}"),
        ("Estado", "Convergió ✓" if result.get("converged") else "Máx. iteraciones alcanzadas"),
        ("Fecha", datetime.now().strftime("%d/%m/%Y %H:%M")),
    ]
    if result.get("x1") is not None:
        params.insert(2, ("x₁ inicial", result["x1"]))
    if result.get("gfunc_expr"):
        params.insert(1, ("g(x) iterativa", result["gfunc_expr"]))

    for i, (label, value) in enumerate(params):
        row = i + 4
        ws1.row_dimensions[row].height = 18
        c_label = ws1.cell(row=row, column=1, value=label)
        c_label.font      = hfont(COL_DIM, size=10)
        c_label.fill      = hfill(BG_SURF)
        c_label.border    = border_thin()
        c_label.alignment = Alignment(horizontal="left", vertical="center",
                                       indent=1)

        c_val = ws1.cell(row=row, column=2, value=str(value))
        val_color = COL_MAIN
        val_bold  = False
        if label == "Raíz aproximada":
            val_color = ACCENT_HEX
            val_bold  = True
        elif label == "Estado":
            val_color = GREEN_HEX if result.get("converged") else RED_HEX
            val_bold  = True
        c_val.font      = hfont(val_color, bold=val_bold, size=10,
                                 mono=(label in ("Función f(x)", "g(x) iterativa",
                                                  "Raíz aproximada", "f(Raíz)")))
        c_val.fill      = hfill(BG_CARD)
        c_val.border    = border_thin()
        c_val.alignment = Alignment(horizontal="left", vertical="center", indent=1)

    ws1.column_dimensions["A"].width = 28
    ws1.column_dimensions["B"].width = 35

    # ── Hoja 2: Iteraciones ──────────────────────────────────────────────────
    ws2 = wb.create_sheet("Iteraciones")
    ws2.sheet_view.showGridLines = False

    iterations = result.get("iterations", [])

    if method == "Newton-Raphson":
        headers = ["Iteración", "x", "f(x)", "f'(x)", "x_nuevo", "Error ε", "Estado"]
        col_widths = [12, 20, 20, 20, 20, 16, 14]
        def get_row(it):
            st = "✓ OK" if it["converged_step"] else "…"
            return [
                int(it["step_label"].split()[-1]),
                it["x_current"], it["fx"], it["dfx"],
                it["x_new"], it["error"], st,
            ]
    elif method == "Secante":
        headers = ["Iteración", "x₀", "x₁", "f(x₀)", "f(x₁)", "x_nuevo", "Error ε", "Estado"]
        col_widths = [12, 18, 18, 18, 18, 18, 16, 12]
        def get_row(it):
            st = "✓ OK" if it["converged_step"] else "…"
            return [
                int(it["step_label"].split()[-1]),
                it["x0"], it["x1"], it["fx0"], it["fx1"],
                it["x_new"], it["error"], st,
            ]
    else:  # Punto Fijo
        headers = ["Iteración", "x", "f(x)", "g(x) = x_nuevo", "Error ε", "Estado"]
        col_widths = [12, 20, 20, 24, 16, 14]
        def get_row(it):
            st = "✓ OK" if it["converged_step"] else "…"
            return [
                int(it["step_label"].split()[-1]),
                it["x"], it["fx"], it["gx"], it["error"], st,
            ]

    # Título de hoja
    ws2.merge_cells(f"A1:{get_column_letter(len(headers))}1")
    ws2["A1"] = f"Iteraciones — Método {method}"
    ws2["A1"].font      = hfont(ACCENT_HEX, bold=True, size=12)
    ws2["A1"].fill      = hfill(BG_DARK)
    ws2["A1"].alignment = center_align()
    ws2.row_dimensions[1].height = 24

    # Cabeceras
    for col, h in enumerate(headers, 1):
        cell = ws2.cell(row=2, column=col, value=h)
        cell.font      = hfont(ACCENT_HEX, bold=True, size=9)
        cell.fill      = hfill(BG_SURF)
        cell.border    = border_thin()
        cell.alignment = center_align()
    ws2.row_dimensions[2].height = 16

    # Filas de datos
    for r_idx, it in enumerate(iterations):
        row_data = get_row(it)
        bg = BG_CARD if r_idx % 2 == 0 else BG_DARK
        is_last_converged = (r_idx == len(iterations) - 1 and result.get("converged"))

        for col, val in enumerate(row_data, 1):
            cell = ws2.cell(row=r_idx + 3, column=col)

            # Formato numérico
            if isinstance(val, float):
                if col == len(headers) - 1:  # columna error
                    cell.number_format = "0.00000E+00"
                else:
                    cell.number_format = "0.00000000"
                cell.value = val
            else:
                cell.value = val

            cell.fill   = hfill(bg)
            cell.border = border_thin()
            cell.alignment = center_align()

            # Color de texto
            if is_last_converged:
                cell.font = hfont(GREEN_HEX, size=9, mono=isinstance(val, float))
            elif col == len(headers):  # Estado
                c = GREEN_HEX if val == "✓ OK" else COL_DIM
                cell.font = hfont(c, bold=(val == "✓ OK"), size=9)
            elif col == 1:
                cell.font = hfont(COL_DIM, size=9)
            else:
                cell.font = hfont(COL_MAIN, size=9, mono=isinstance(val, float))

        ws2.row_dimensions[r_idx + 3].height = 15

    # Anchos de columna
    for col, w in enumerate(col_widths, 1):
        ws2.column_dimensions[get_column_letter(col)].width = w

    # Autofilter en cabeceras
    ws2.auto_filter.ref = f"A2:{get_column_letter(len(headers))}{len(iterations)+2}"

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf.read()
