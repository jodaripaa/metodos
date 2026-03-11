"""
exports/pdf_exporter.py
------------------------
Genera un reporte PDF profesional con los resultados del método numérico.
Usa reportlab (Platypus) para tablas y estilos.
"""

import io
import base64
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, Image as RLImage
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT


# ---- Paleta de colores ----
C_PRIMARY   = colors.HexColor('#0ea5e9')
C_DARK      = colors.HexColor('#0f172a')
C_SURFACE   = colors.HexColor('#1e293b')
C_BORDER    = colors.HexColor('#334155')
C_TEXT      = colors.HexColor('#1e293b')
C_MUTED     = colors.HexColor('#64748b')
C_GREEN     = colors.HexColor('#059669')
C_RED       = colors.HexColor('#dc2626')
C_AMBER     = colors.HexColor('#d97706')
C_WHITE     = colors.white
C_LIGHT_BG  = colors.HexColor('#f8fafc')
C_HEADER_BG = colors.HexColor('#0f172a')


def _get_styles():
    styles = getSampleStyleSheet()
    custom = {
        'Title': ParagraphStyle('Title', fontName='Helvetica-Bold', fontSize=22,
                                textColor=C_DARK, alignment=TA_CENTER, spaceAfter=6),
        'Subtitle': ParagraphStyle('Subtitle', fontName='Helvetica', fontSize=12,
                                   textColor=C_MUTED, alignment=TA_CENTER, spaceAfter=4),
        'SectionHeader': ParagraphStyle('SectionHeader', fontName='Helvetica-Bold',
                                        fontSize=13, textColor=C_PRIMARY, spaceBefore=14, spaceAfter=6),
        'Body': ParagraphStyle('Body', fontName='Helvetica', fontSize=10,
                               textColor=C_TEXT, leading=14, spaceAfter=4),
        'Formula': ParagraphStyle('Formula', fontName='Courier-Bold', fontSize=10,
                                  textColor=C_DARK, backColor=C_LIGHT_BG,
                                  leftIndent=12, rightIndent=12, spaceAfter=6,
                                  spaceBefore=4, leading=16),
        'Label': ParagraphStyle('Label', fontName='Helvetica-Bold', fontSize=9,
                                textColor=C_MUTED),
        'Value': ParagraphStyle('Value', fontName='Courier', fontSize=10,
                                textColor=C_DARK),
        'SmallMuted': ParagraphStyle('SmallMuted', fontName='Helvetica', fontSize=8,
                                     textColor=C_MUTED, alignment=TA_CENTER),
    }
    return custom


def _method_formula(method_name: str, extra: dict) -> str:
    formulas = {
        "Newton-Raphson": "x_(n+1) = x_n - f(x_n) / f'(x_n)",
        "Método Secante": "x_(n+2) = x_(n+1) - f(x_(n+1)) * (x_(n+1) - x_n) / (f(x_(n+1)) - f(x_n))",
        "Punto Fijo": "x_(n+1) = g(x_n)",
    }
    return formulas.get(method_name, "")


def _build_summary_table(result, styles):
    """Tabla resumen con los parámetros y resultado principal."""
    status_text  = "CONVERGIÓ ✓" if result.converged else "NO CONVERGIÓ ✗"
    status_color = C_GREEN if result.converged else C_RED

    data = [
        [Paragraph('<b>Parámetro</b>', styles['Label']),
         Paragraph('<b>Valor</b>', styles['Label'])],
        ["Método",          result.method_name],
        ["f(x)",            result.fx_expr],
        ["x₀ inicial",      f"{result.x0}"],
        ["Tolerancia",      f"{result.tolerance:.2e}"],
        ["Iteraciones",     str(len(result.iterations))],
        ["Raíz aproximada", f"{result.root:.10f}"],
        ["f(raíz)",         f"{result.f_root:.2e}"],
        ["Estado",          Paragraph(f'<font color="{status_color.hexval()}">'
                                      f'<b>{status_text}</b></font>', styles['Body'])],
    ]

    t = Table(data, colWidths=[2.2*inch, 4.3*inch])
    t.setStyle(TableStyle([
        ('BACKGROUND',  (0, 0), (-1, 0),  C_HEADER_BG),
        ('TEXTCOLOR',   (0, 0), (-1, 0),  C_WHITE),
        ('FONTNAME',    (0, 0), (-1, 0),  'Helvetica-Bold'),
        ('FONTSIZE',    (0, 0), (-1, 0),  10),
        ('BACKGROUND',  (0, 1), (0, -1),  C_LIGHT_BG),
        ('FONTNAME',    (0, 1), (0, -1),  'Helvetica-Bold'),
        ('FONTSIZE',    (0, 1), (-1, -1), 9),
        ('GRID',        (0, 0), (-1, -1), 0.5, C_BORDER),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [C_WHITE, C_LIGHT_BG]),
        ('TOPPADDING',  (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING',(0,0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING',(0, 0), (-1, -1), 8),
        ('VALIGN',      (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    return t


def _build_iterations_table(result, styles):
    """Tabla con todas las iteraciones del método."""
    method = result.method_name

    # Encabezados según el método
    if method == "Newton-Raphson":
        headers = ["Iter.", "x", "f(x)", "f'(x)", "x_nuevo", "Error |Δx|"]
        rows = [[str(s.iteration), f"{s.x:.8f}", f"{s.fx:.6e}",
                 f"{s.dfx:.6e}", f"{s.x_new:.8f}", f"{s.error:.2e}"]
                for s in result.iterations]
    elif method == "Método Secante":
        headers = ["Iter.", "x₀", "x₁", "f(x₀)", "f(x₁)", "x_nuevo", "Error |Δx|"]
        rows = [[str(s.iteration), f"{s.x0:.8f}", f"{s.x1:.8f}",
                 f"{s.fx0:.6e}", f"{s.fx1:.6e}", f"{s.x_new:.8f}", f"{s.error:.2e}"]
                for s in result.iterations]
    else:  # Punto Fijo
        headers = ["Iter.", "x", "f(x)", "g(x)", "x_nuevo", "Error |Δx|"]
        rows = [[str(s.iteration), f"{s.x:.8f}", f"{s.fx:.6e}",
                 f"{s.gx:.8f}", f"{s.x_new:.8f}", f"{s.error:.2e}"]
                for s in result.iterations]

    # Construir tabla
    header_row = [Paragraph(f'<b>{h}</b>', styles['Label']) for h in headers]
    data = [header_row] + rows

    n_cols  = len(headers)
    col_w   = 6.5 * inch / n_cols
    col_widths = [0.5*inch] + [col_w] * (n_cols - 1)

    t = Table(data, colWidths=col_widths, repeatRows=1)

    style_cmds = [
        ('BACKGROUND',   (0, 0), (-1, 0),  C_HEADER_BG),
        ('TEXTCOLOR',    (0, 0), (-1, 0),  C_WHITE),
        ('FONTNAME',     (0, 1), (-1, -1), 'Courier'),
        ('FONTSIZE',     (0, 0), (-1, -1), 8),
        ('GRID',         (0, 0), (-1, -1), 0.3, C_BORDER),
        ('ROWBACKGROUNDS',(0,1), (-1, -1), [C_WHITE, C_LIGHT_BG]),
        ('TOPPADDING',   (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING',(0, 0), (-1, -1), 4),
        ('LEFTPADDING',  (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('ALIGN',        (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN',       (0, 0), (-1, -1), 'MIDDLE'),
    ]

    # Colorear la última fila (resultado final)
    if len(rows) > 0:
        style_cmds.append(('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#dcfce7')))
        style_cmds.append(('TEXTCOLOR',  (0, -1), (-1, -1), C_GREEN))
        style_cmds.append(('FONTNAME',   (0, -1), (-1, -1), 'Courier-Bold'))

    t.setStyle(TableStyle(style_cmds))
    return t


def generate_pdf(result, plot_b64: str = "", conv_b64: str = "") -> bytes:
    """
    Genera el PDF completo y retorna los bytes del archivo.

    Args:
        result:    MethodResult (Newton, Secante o PuntoFijo)
        plot_b64:  Gráfica de f(x) en base64 (opcional)
        conv_b64:  Gráfica de convergencia en base64 (opcional)
    """
    buf    = io.BytesIO()
    styles = _get_styles()

    doc = SimpleDocTemplate(
        buf, pagesize=letter,
        leftMargin=0.85*inch, rightMargin=0.85*inch,
        topMargin=0.9*inch, bottomMargin=0.8*inch,
    )

    story = []

    # ---- Encabezado ----
    story.append(Paragraph("NumericalSolver", styles['Title']))
    story.append(Paragraph(
        f"Reporte de Resultados — {result.method_name}",
        styles['Subtitle']
    ))
    story.append(Paragraph(
        f"Generado el {datetime.now().strftime('%d/%m/%Y a las %H:%M:%S')}",
        styles['SmallMuted']
    ))
    story.append(HRFlowable(width="100%", thickness=1.5,
                            color=C_PRIMARY, spaceAfter=14))

    # ---- Descripción del método ----
    story.append(Paragraph("Método Utilizado", styles['SectionHeader']))
    formula = _method_formula(result.method_name, getattr(result, 'extra', {}))
    if formula:
        story.append(Paragraph(formula, styles['Formula']))

    descriptions = {
        "Newton-Raphson": (
            "El método de Newton-Raphson utiliza la función y su derivada para generar "
            "aproximaciones sucesivas con convergencia cuadrática. Es uno de los métodos "
            "más rápidos cuando converge, pero requiere que f'(x) ≠ 0 cerca de la raíz."
        ),
        "Método Secante": (
            "El método de la Secante aproxima la derivada usando dos puntos previos, "
            "evitando calcular f'(x) explícitamente. Tiene convergencia superlineal "
            "(orden ≈ 1.618) y solo requiere evaluar f(x)."
        ),
        "Punto Fijo": (
            "El método de Punto Fijo reescribe f(x)=0 como x=g(x) e itera x_(n+1)=g(x_n). "
            "Converge cuando |g'(x)| < 1 en el entorno de la raíz."
        ),
    }
    desc = descriptions.get(result.method_name, "")
    if desc:
        story.append(Paragraph(desc, styles['Body']))
    story.append(Spacer(1, 8))

    # ---- Resumen de resultados ----
    story.append(Paragraph("Resumen de Resultados", styles['SectionHeader']))
    story.append(_build_summary_table(result, styles))
    story.append(Spacer(1, 12))

    # ---- Tabla de iteraciones ----
    story.append(Paragraph(
        f"Iteraciones ({len(result.iterations)} pasos)",
        styles['SectionHeader']
    ))
    story.append(_build_iterations_table(result, styles))
    story.append(Spacer(1, 16))

    # ---- Gráficas ----
    for b64, title in [(plot_b64, "Gráfica de f(x)"), (conv_b64, "Convergencia del Error")]:
        if b64:
            story.append(Paragraph(title, styles['SectionHeader']))
            img_data = base64.b64decode(b64)
            img_buf  = io.BytesIO(img_data)
            img = RLImage(img_buf, width=6.5*inch, height=3.6*inch)
            story.append(img)
            story.append(Spacer(1, 12))

    # ---- Pie de página ----
    story.append(HRFlowable(width="100%", thickness=0.5, color=C_BORDER, spaceBefore=10))
    story.append(Paragraph(
        "NumericalSolver — Métodos Numéricos para resolución de ecuaciones",
        styles['SmallMuted']
    ))

    doc.build(story)
    buf.seek(0)
    return buf.read()
