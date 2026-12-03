#!/usr/bin/env python3
"""Genera la sustentación ejecutiva de AgroValle Connect en formato .pptx."""

from pathlib import Path
import tempfile

import qrcode
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.util import Inches, Pt
from lxml import etree
from pptx.oxml.ns import qn

# ---------------------------------------------------------------------------
# Paleta y constantes
# ---------------------------------------------------------------------------
DARK = RGBColor(0x0B, 0x2A, 0x20)
GREEN = RGBColor(0x1F, 0x6B, 0x4A)
MID = RGBColor(0x2E, 0x8B, 0x57)
LIGHT = RGBColor(0xE6, 0xF2, 0xEA)
PALE = RGBColor(0xF6, 0xF8, 0xF4)
AMBER = RGBColor(0xE8, 0x9B, 0x00)
TEXT = RGBColor(0x1F, 0x29, 0x33)
GRAY = RGBColor(0x5C, 0x6B, 0x73)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RED = RGBColor(0xB0, 0x3A, 0x2E)
FONT = "Segoe UI"
URL = "https://agrovalle-connect-mrv2.onrender.com"
HEALTH = URL + "/api/v1/estado"

OUT = Path(__file__).with_name("AgroValle-Connect-Sustentacion.pptx")


def R(text, size=14, bold=False, color=TEXT, italic=False, font=FONT):
    return {
        "text": text,
        "size": size,
        "bold": bold,
        "color": color,
        "italic": italic,
        "font": font,
    }


def P(*runs, align=PP_ALIGN.LEFT, space_after=4, space_before=0, line_spacing=None):
    return {
        "runs": list(runs),
        "align": align,
        "space_after": space_after,
        "space_before": space_before,
        "line_spacing": line_spacing,
    }


def write_paras(tf, paras, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
                margins=(0, 0, 0, 0)):
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(margins[0])
    tf.margin_right = Inches(margins[1])
    tf.margin_top = Inches(margins[2])
    tf.margin_bottom = Inches(margins[3])
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = para.get("align", align)
        p.space_after = Pt(para.get("space_after", 4))
        p.space_before = Pt(para.get("space_before", 0))
        if para.get("line_spacing"):
            p.line_spacing = para["line_spacing"]
        for run_spec in para["runs"]:
            run = p.add_run()
            run.text = run_spec["text"]
            f = run.font
            f.name = run_spec.get("font", FONT)
            f.size = Pt(run_spec.get("size", 14))
            f.bold = run_spec.get("bold", False)
            f.italic = run_spec.get("italic", False)
            f.color.rgb = run_spec.get("color", TEXT)


def add_text(slide, x, y, w, h, paras, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, margins=(0, 0, 0, 0)):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    write_paras(box.text_frame, paras, align=align, anchor=anchor, margins=margins)
    return box


def remove_shadow(shape):
    sp_pr = shape._element.spPr
    for tag in ("a:effectLst", "a:effectDag"):
        for el in sp_pr.findall(qn(tag)):
            sp_pr.remove(el)
    etree.SubElement(sp_pr, qn("a:effectLst"))


def add_shape(slide, x, y, w, h, fill, line=None,
              shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(1)
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            shp.adjustments[0] = radius
        except Exception:
            pass
    remove_shadow(shp)
    shp.text_frame.clear()
    return shp


def shape_text(shp, paras, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE,
               margins=(0.12, 0.08, 0.06, 0.06)):
    write_paras(shp.text_frame, paras, align=align, anchor=anchor, margins=margins)


def add_arrow(slide, x, y, w, h, color=MID, shape=MSO_SHAPE.RIGHT_ARROW):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    remove_shadow(shp)
    return shp


def add_line(slide, x1, y1, x2, y2, color=GRAY, width=1.25):
    conn = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2)
    )
    conn.line.color.rgb = color
    conn.line.width = Pt(width)
    return conn


def add_table(slide, data, x, y, w, h, col_widths=None, font_size=10,
              header_fill=GREEN, header_color=WHITE, body_fill=WHITE,
              alt_fill=LIGHT, first_col_bold=False):
    rows, cols = len(data), len(data[0])
    shape = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(h))
    table = shape.table
    table.first_row = True
    table.horz_banding = False
    if col_widths:
        for i, cw in enumerate(col_widths):
            table.columns[i].width = Inches(cw)
    for r, row in enumerate(data):
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.text = str(value)
            cell.margin_left = Inches(0.07)
            cell.margin_right = Inches(0.07)
            cell.margin_top = Inches(0.035)
            cell.margin_bottom = Inches(0.035)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            if r == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = header_fill
                color = header_color
                bold = True
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = body_fill if r % 2 == 1 else alt_fill
                color = TEXT
                bold = first_col_bold and c == 0
            for p in cell.text_frame.paragraphs:
                p.space_after = Pt(0)
                for run in p.runs:
                    run.font.name = FONT
                    run.font.size = Pt(font_size)
                    run.font.bold = bold
                    run.font.color.rgb = color
    return table


def header(slide, kicker, title, subtitle=None, dark=False):
    title_color = WHITE if dark else TEXT
    kicker_color = AMBER if dark else GREEN
    add_text(slide, 0.7, 0.32, 11.8, 0.28,
             [P(R(kicker.upper(), 10, True, kicker_color))])
    add_text(slide, 0.7, 0.58, 12.0, 0.72,
             [P(R(title, 28, True, title_color))])
    if subtitle:
        add_text(slide, 0.7, 1.25, 11.9, 0.35,
                 [P(R(subtitle, 13, False, GRAY if not dark else LIGHT))])


def footer(slide, number):
    add_line(slide, 0.7, 7.08, 12.63, 7.08, color=RGBColor(0xD5, 0xDF, 0xD8), width=0.75)
    add_text(slide, 0.7, 7.14, 9.0, 0.22,
             [P(R("AgroValle Connect · Sustentación ejecutiva", 8, False, GRAY))])
    add_text(slide, 11.9, 7.14, 0.73, 0.22,
             [P(R(str(number), 9, True, GRAY), align=PP_ALIGN.RIGHT)])


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def content_slide(prs, idx, kicker, title, subtitle=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    add_shape(slide, 0, 0, 13.333, 0.07, GREEN, shape=MSO_SHAPE.RECTANGLE)
    header(slide, kicker, title, subtitle)
    footer(slide, idx)
    return slide


def kpi_card(slide, x, y, w, h, value, label, accent=GREEN):
    add_shape(slide, x, y, w, h, WHITE, line=RGBColor(0xD9, 0xE4, 0xDC), radius=0.10)
    add_shape(slide, x, y, 0.07, h, accent, shape=MSO_SHAPE.RECTANGLE)
    add_text(slide, x + 0.25, y + 0.15, w - 0.4, 0.55,
             [P(R(value, 24, True, DARK))])
    add_text(slide, x + 0.25, y + 0.72, w - 0.4, 0.45,
             [P(R(label.upper(), 8.5, True, GRAY), line_spacing=0.95)])


def band(slide, x, y, w, h, text, fill=GREEN, color=WHITE, size=13, bold=True):
    shp = add_shape(slide, x, y, w, h, fill, radius=0.12)
    shape_text(shp, [P(R(text, size, bold, color), align=PP_ALIGN.CENTER)], anchor=MSO_ANCHOR.MIDDLE)
    return shp


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # =====================================================================
    # 1. Portada
    # =====================================================================
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = DARK
    # Decoración
    add_shape(s, 9.2, -1.3, 5.2, 5.2, RGBColor(0x14, 0x3D, 0x2F), shape=MSO_SHAPE.OVAL)
    add_shape(s, 10.1, 0.2, 3.0, 3.0, RGBColor(0x1B, 0x4A, 0x39), shape=MSO_SHAPE.OVAL)
    add_shape(s, 11.1, 1.2, 1.2, 1.2, AMBER, shape=MSO_SHAPE.OVAL)
    add_shape(s, 9.4, 5.8, 2.6, 0.12, AMBER, shape=MSO_SHAPE.RECTANGLE)

    add_text(s, 0.9, 0.9, 8.5, 0.35,
             [P(R("SUSTENTACIÓN EJECUTIVA · INGENIERÍA DE SOFTWARE II", 11, True, AMBER))])
    add_text(s, 0.9, 1.35, 9.0, 1.2,
             [P(R("AgroValle Connect", 50, True, WHITE))])
    add_text(s, 0.9, 2.55, 8.3, 1.1,
             [P(R("Del campo vallecaucano al mercado urbano,\nsin intermediarios innecesarios.", 21, False, LIGHT), line_spacing=1.05)])

    add_text(s, 0.9, 4.15, 4.6, 1.4,
             [P(R("EQUIPO", 9, True, AMBER), space_after=6),
              P(R("Shalom Sofia Vargas Muñoz", 11, False, WHITE), space_after=1),
              P(R("Yeison Andres Cifuentes Reina", 11, False, WHITE), space_after=1),
              P(R("Jadith Milena Saenz Magallanes", 11, False, WHITE), space_after=1),
              P(R("Kevin Andres Balanta Mezu", 11, False, WHITE))])
    add_text(s, 5.9, 4.15, 3.4, 1.4,
             [P(R("PRODUCTO EN VIVO", 9, True, AMBER), space_after=6),
              P(R("Java 17 · Spring Boot 3.5.16", 11, False, WHITE), space_after=2),
              P(R("PostgreSQL · Flyway", 11, False, WHITE), space_after=2),
              P(R("Diciembre de 2026", 11, False, WHITE))])

    pill = add_shape(s, 0.9, 6.15, 7.8, 0.58, RGBColor(0x18, 0x4A, 0x38), line=RGBColor(0x2E, 0x8B, 0x57), radius=0.5)
    shape_text(pill, [P(R("Producción:  ", 11, True, AMBER), R(URL, 11, False, WHITE))], align=PP_ALIGN.LEFT)
    notes(s, "Buenos días. Somos el equipo de AgroValle Connect, una plataforma web que conecta directamente a los productores agrícolas del Valle del Cauca con los compradores de Cali y su área metropolitana. Hoy mostraremos qué problema resolvemos, cómo está construida la solución, qué patrones aplicamos, cómo la desplegamos y qué métricas respaldan su calidad.")

    # =====================================================================
    # 2. Resumen ejecutivo
    # =====================================================================
    s = content_slide(prs, 2, "Resumen ejecutivo", "Una plataforma funcional, trazable y en producción",
                      "Java 17 · Spring Boot 3.5.16 · PostgreSQL · Flyway")
    cards = [
        ("5", "módulos funcionales", GREEN),
        ("15", "historias de usuario", MID),
        ("103", "pruebas automatizadas", GREEN),
        ("93,14 %", "cobertura de instrucciones", MID),
        ("4,0 min", "commit → producción verificado", AMBER),
        ("200 OK", "health check en producción", GREEN),
    ]
    for i, (value, label, accent) in enumerate(cards):
        col, row = i % 3, i // 3
        kpi_card(s, 0.7 + col * 4.12, 1.85 + row * 1.65, 3.78, 1.4, value, label, accent)
    band(s, 0.7, 5.55, 11.93, 0.85,
         "No es un prototipo: es un producto desplegado, medido y automatizado.", GREEN, WHITE, 15)
    notes(s, "En una sola diapositiva: cinco módulos, quince historias de usuario, 103 pruebas, 93,14 % de cobertura, un pipeline que lleva un cambio a producción en cuatro minutos y un health check que hoy responde 200 OK. La calidad no es una promesa: es una medición.")

    # =====================================================================
    # 3. Visión y problema
    # =====================================================================
    s = content_slide(prs, 3, "Visión", "La cadena se rompe entre la finca y la mesa")
    pains = [
        ("01", "Intermediación excesiva", "El productor recibe menos; el comprador paga más."),
        ("02", "Poca visibilidad", "No se sabe en tiempo real qué se está cosechando."),
        ("03", "Logística sin trazabilidad", "El despacho no tiene seguimiento ni acuerdos claros."),
        ("04", "Confianza frágil", "El comprador no conoce el origen ni el estado del pedido."),
    ]
    for i, (num, title, desc) in enumerate(pains):
        y = 1.65 + i * 1.05
        add_shape(s, 0.7, y, 0.55, 0.55, LIGHT, radius=0.5)
        add_text(s, 0.7, y + 0.12, 0.55, 0.3,
                 [P(R(num, 9, True, GREEN), align=PP_ALIGN.CENTER)])
        add_text(s, 1.4, y - 0.02, 4.7, 0.3, [P(R(title, 13, True, DARK))])
        add_text(s, 1.4, y + 0.28, 4.7, 0.45, [P(R(desc, 10, False, GRAY))])

    add_text(s, 6.55, 1.55, 6.1, 0.3,
             [P(R("CADENA TRADICIONAL", 9, True, RED))])
    trad = ["Productor", "Intermediario", "Intermediario", "Plaza", "Comprador"]
    for i, label in enumerate(trad):
        add_shape(s, 6.55 + i * 1.2, 1.95, 1.02, 0.58, RGBColor(0xF8, 0xE8, 0xE5), line=RGBColor(0xE3, 0xB8, 0xB0), radius=0.12)
        add_text(s, 6.55 + i * 1.2, 2.08, 1.02, 0.3,
                 [P(R(label, 7.5, True, RED), align=PP_ALIGN.CENTER)])

    add_text(s, 6.55, 3.0, 6.1, 0.3,
             [P(R("CADENA AGROVALLE", 9, True, GREEN))])
    for i, label in enumerate(["Productor", "AgroValle Connect", "Comprador"]):
        add_shape(s, 6.55 + i * 2.0, 3.4, 1.7, 0.62, LIGHT, line=RGBColor(0xA9, 0xCF, 0xB9), radius=0.12)
        add_text(s, 6.55 + i * 2.0, 3.53, 1.7, 0.3,
                 [P(R(label, 8.5, True, GREEN), align=PP_ALIGN.CENTER)])
        if i < 2:
            add_arrow(s, 8.28 + i * 2.0, 3.58, 0.22, 0.28, MID, MSO_SHAPE.RIGHT_ARROW)

    add_text(s, 6.55, 4.45, 6.1, 0.8,
             [P(R("Menos eslabones. Más margen para el productor,\nmejor precio para el comprador.", 12, False, GRAY), line_spacing=1.05)])
    band(s, 0.7, 5.9, 11.93, 0.85,
         "Visión: convertir la oferta dispersa del Valle en una cadena directa, justa y trazable.",
         LIGHT, DARK, 14)
    notes(s, "El Valle es una despensa agrícola, pero la cadena tradicional tiene demasiados intermediarios, poca visibilidad y ninguna trazabilidad. El productor recibe menos, el comprador paga más y ambos pierden confianza. Nuestra visión es conectar directamente la oferta de la finca con la demanda urbana, con precio justo y trazabilidad.")

    # =====================================================================
    # 4. Propuesta de valor y alcance
    # =====================================================================
    s = content_slide(prs, 4, "Producto", "Cinco módulos que cubren el ciclo completo")
    modules = [
        ("01", "Productores y ofertas", "Registro de fincas y publicación de cosechas."),
        ("02", "Catálogo y búsqueda", "Filtros por municipio, categoría y disponibilidad."),
        ("03", "Pedidos y stock", "Carrito, orden de compra y descuento de inventario."),
        ("04", "Logística y trazabilidad", "Flete por zona y seguimiento del estado del pedido."),
        ("05", "Panel del agricultor", "Publicaciones, pedidos recibidos y ventas acumuladas."),
    ]
    positions = [(0.7, 1.65), (4.55, 1.65), (8.4, 1.65), (2.62, 3.55), (6.47, 3.55)]
    for (num, title, desc), (x, y) in zip(modules, positions):
        add_shape(s, x, y, 3.55, 1.6, WHITE, line=RGBColor(0xD9, 0xE4, 0xDC), radius=0.10)
        add_text(s, x + 0.22, y + 0.18, 0.6, 0.3, [P(R(num, 9, True, AMBER))])
        add_text(s, x + 0.22, y + 0.48, 3.1, 0.35, [P(R(title, 13, True, DARK))])
        add_text(s, x + 0.22, y + 0.88, 3.1, 0.55, [P(R(desc, 10, False, GRAY))])

    stats = [("15", "HUs priorizadas"), ("5", "páginas web"), ("3", "roles"), ("28", "mapeos REST")]
    for i, (value, label) in enumerate(stats):
        x = 0.7 + i * 3.02
        add_text(s, x, 5.55, 2.7, 0.45, [P(R(value, 20, True, GREEN), align=PP_ALIGN.CENTER)])
        add_text(s, x, 5.98, 2.7, 0.28, [P(R(label.upper(), 8, True, GRAY), align=PP_ALIGN.CENTER)])
    band(s, 0.7, 6.4, 11.93, 0.42,
         "El comprador descubre, cotiza, pide y sigue. El productor publica, vende y gestiona.",
         PALE, DARK, 11.5, False)
    notes(s, "La solución cubre el ciclo completo: el productor registra su finca y publica su cosecha; el comprador busca por municipio, categoría y disponibilidad; puede contactar, agregar al carrito, pedir con flete calculado y seguir el estado. El sistema descuenta stock, registra el pago simulado y genera notificaciones. El agricultor tiene su panel de publicaciones, pedidos y ventas. Son quince historias priorizadas, cinco páginas y tres roles.")

    # =====================================================================
    # 5. Arquitectura MVC 4 capas
    # =====================================================================
    s = content_slide(prs, 5, "Arquitectura", "MVC en 4 capas: cada capa con una responsabilidad")
    layers = [
        ("1. Vista", "HTML/JS · Postman · cliente HTTP", LIGHT, GREEN),
        ("2. Controlador", "@RestController · DTO · @Valid", RGBColor(0xDD, 0xF0, 0xE4), GREEN),
        ("3. Servicio", "@Service · reglas · @Transactional", RGBColor(0xD3, 0xEA, 0xDD), GREEN),
        ("4. Modelo y persistencia", "@Repository · @Entity", RGBColor(0xC8, 0xE4, 0xD4), GREEN),
        ("PostgreSQL", "Flyway · ddl-auto=validate", DARK, WHITE),
    ]
    y = 1.55
    for i, (title, desc, fill, color) in enumerate(layers):
        shp = add_shape(s, 0.7, y, 4.9, 0.68, fill, radius=0.12)
        shape_text(shp, [P(R(title, 12, True, color), space_after=0),
                         P(R(desc, 8.5, False, color if color == WHITE else GRAY))])
        if i < len(layers) - 1:
            add_arrow(s, 2.95, y + 0.7, 0.28, 0.2, MID, MSO_SHAPE.DOWN_ARROW)
        y += 0.95

    add_shape(s, 5.85, 1.55, 1.15, 0.42, PALE, line=RGBColor(0xD9, 0xE4, 0xDC), radius=0.2)
    add_text(s, 5.85, 1.64, 1.15, 0.22, [P(R("JWT", 8, True, GREEN), align=PP_ALIGN.CENTER)])
    add_shape(s, 5.85, 2.05, 1.15, 0.42, PALE, line=RGBColor(0xD9, 0xE4, 0xDC), radius=0.2)
    add_text(s, 5.85, 2.14, 1.15, 0.22, [P(R("Errores", 8, True, GREEN), align=PP_ALIGN.CENTER)])
    add_line(s, 5.85, 1.9, 5.6, 1.9, color=RGBColor(0xA9, 0xCF, 0xB9), width=0.75)
    add_line(s, 5.85, 2.26, 5.6, 2.26, color=RGBColor(0xA9, 0xCF, 0xB9), width=0.75)

    table = [
        ["Capa", "Responsabilidad", "Evidencia"],
        ["Vista", "Mostrar y capturar acciones", "5 páginas HTML/JS"],
        ["Controlador", "Validar, delegar y responder HTTP", "11 @RestController"],
        ["Servicio", "Reglas de negocio y transacciones", "11 @Service"],
        ["Modelo", "Entidades y acceso a datos", "10 @Entity · 8 repos"],
    ]
    add_table(s, table, 7.2, 1.55, 5.4, 3.55, col_widths=[1.0, 2.5, 1.9], font_size=8.8)
    band(s, 0.7, 6.35, 11.93, 0.45,
         "El controlador nunca accede al repositorio y las entidades no se exponen en la API.",
         PALE, DARK, 10.5, False)
    notes(s, "La arquitectura es una adaptación de MVC para API REST en cuatro capas. La vista es el cliente; el controlador recibe, valida el DTO y delega; el servicio concentra reglas y transacciones; y la capa de modelo y persistencia tiene entidades JPA y repositorios. La regla es estricta: cada capa solo conoce a la siguiente. Eso permite probar la lógica sin base de datos y cambiar la interfaz sin tocar el dominio.")

    # =====================================================================
    # 6. Flujo real POST /api/v1/pedidos
    # =====================================================================
    s = content_slide(prs, 6, "Arquitectura en acción", "Una petición, una transacción, varias reglas",
                      "POST /api/v1/pedidos")
    steps = [
        ("Controlador", ["@Valid + JWT", "Delega en el servicio"]),
        ("Servicio", ["Valida stock y pago", "Calcula flete (Strategy)"]),
        ("Repositorios", ["Consulta productos", "Guarda pedido y notificación"]),
        ("PostgreSQL", ["Stock actualizado", "Pedido + pago atómicos"]),
    ]
    for i, (title, bullets) in enumerate(steps):
        x = 0.7 + i * 3.15
        shp = add_shape(s, x, 1.65, 2.75, 0.78, GREEN if i < 3 else DARK, radius=0.12)
        shape_text(shp, [P(R(title, 12, True, WHITE), align=PP_ALIGN.CENTER)])
        add_text(s, x + 0.05, 2.6, 2.65, 0.9,
                 [P(R("• " + bullets[0], 9.5, False, TEXT), space_after=3),
                  P(R("• " + bullets[1], 9.5, False, TEXT))])
        if i < 3:
            add_arrow(s, x + 2.82, 1.9, 0.22, 0.28, MID, MSO_SHAPE.RIGHT_ARROW)

    flow = [
        ("01", "Valida DTO + JWT"),
        ("02", "Verifica stock y medio de pago"),
        ("03", "Calcula flete con Strategy"),
        ("04", "Descuenta stock"),
        ("05", "Guarda pedido + pago + notificación"),
    ]
    for i, (num, text) in enumerate(flow):
        x = 0.7 + i * 2.42
        add_shape(s, x, 3.55, 2.2, 1.25, PALE, line=RGBColor(0xD9, 0xE4, 0xDC), radius=0.12)
        add_text(s, x + 0.15, 3.68, 0.4, 0.25, [P(R(num, 8, True, AMBER))])
        add_text(s, x + 0.15, 3.96, 1.9, 0.65, [P(R(text, 9, True, DARK))])

    band(s, 0.7, 5.3, 11.93, 0.55,
         "@Transactional: si falla un paso, no queda un pedido a medias.",
         GREEN, WHITE, 13)
    add_text(s, 0.7, 6.05, 11.9, 0.3,
             [P(R("La complejidad vive en el servicio; el controlador queda delgado y la transacción es atómica.", 10, False, GRAY))])
    notes(s, "Veamos una petición real. El comprador envía un pedido; el controlador valida el JSON y extrae el usuario del token. El servicio verifica el medio de pago, valida stock, calcula subtotales y llama al servicio de fletes, que aplica la estrategia de la zona. Descuenta stock, registra pago, guarda pedido y notificación. Todo en una transacción: si falla un paso, no queda un pedido inconsistente.")

    # =====================================================================
    # 7. Patrones GoF
    # =====================================================================
    s = content_slide(prs, 7, "Diseño", "Patrones donde aportan valor real")
    # Strategy diagram
    strategy = add_shape(s, 0.9, 1.55, 2.6, 0.68, LIGHT, line=RGBColor(0xA9, 0xCF, 0xB9), radius=0.12)
    shape_text(strategy,
               [P(R("EstrategiaFlete", 10, True, GREEN), align=PP_ALIGN.CENTER),
                P(R("<<interface>>", 7, False, GRAY), align=PP_ALIGN.CENTER)])
    strategy_boxes = [
        ("FleteZonaCercana", 0.7, 3.0),
        ("FleteZonaIntermedia", 2.35, 3.0),
        ("FleteZonaLejana", 4.0, 3.0),
    ]
    for label, x, y in strategy_boxes:
        add_shape(s, x, y, 1.45, 0.55, WHITE, line=RGBColor(0xA9, 0xCF, 0xB9), radius=0.10)
        add_text(s, x, y + 0.14, 1.45, 0.3,
                 [P(R(label.replace("FleteZona", ""), 8, True, GREEN), align=PP_ALIGN.CENTER)])
        add_line(s, x + 0.72, 2.25, x + 0.72, 3.0, color=RGBColor(0xA9, 0xCF, 0xB9), width=0.9)
    service = add_shape(s, 0.9, 4.15, 3.6, 0.62, RGBColor(0xDD, 0xF0, 0xE4), line=RGBColor(0xA9, 0xCF, 0xB9), radius=0.12)
    shape_text(service,
               [P(R("FleteService", 10, True, GREEN), align=PP_ALIGN.CENTER),
                P(R("elige la estrategia por municipio", 7.5, False, GRAY), align=PP_ALIGN.CENTER)])
    # El servicio usa la interfaz: conector en codo por el lado izquierdo.
    add_line(s, 0.9, 1.89, 0.48, 1.89, color=RGBColor(0xA9, 0xCF, 0xB9), width=1.0)
    add_line(s, 0.48, 1.89, 0.48, 4.46, color=RGBColor(0xA9, 0xCF, 0xB9), width=1.0)
    add_line(s, 0.48, 4.46, 0.9, 4.46, color=RGBColor(0xA9, 0xCF, 0xB9), width=1.0)
    add_text(s, 0.7, 4.95, 4.5, 0.6,
             [P(R("Agregar una zona = nueva clase @Component.\nFleteService no se modifica.", 9, False, GRAY))])

    patterns = [
        ("Strategy", "Comportamiento", "Fletes por zona", "Agregar zona sin tocar el servicio"),
        ("Builder", "Creacional", "Usuario.builder()", "Construcción legible y segura"),
        ("Singleton", "Creacional", "Beans de Spring", "Una instancia por componente"),
        ("Facade", "Estructural", "PedidoService", "Controlador delgado; servicio coordina"),
    ]
    for i, (name, cat, where, benefit) in enumerate(patterns):
        y = 1.55 + i * 1.18
        add_shape(s, 7.05, y, 5.55, 1.0, WHITE, line=RGBColor(0xD9, 0xE4, 0xDC), radius=0.10)
        add_text(s, 7.22, y + 0.12, 1.65, 0.3, [P(R(name, 12, True, GREEN))])
        add_text(s, 8.9, y + 0.14, 1.3, 0.25, [P(R(cat, 7.5, True, AMBER))])
        add_text(s, 7.22, y + 0.48, 2.3, 0.3, [P(R(where, 8.5, True, DARK))])
        add_text(s, 9.6, y + 0.48, 2.8, 0.3, [P(R(benefit, 8.5, False, GRAY))])
    band(s, 0.7, 6.35, 11.93, 0.45,
         "Observer no está implementado como GoF: las notificaciones se persisten en el servicio. Es evolución, no promesa.",
         PALE, DARK, 9.5, False)
    notes(s, "No aplicamos patrones por moda. El más visible es Strategy en fletes: una interfaz y tres estrategias de zona; FleteService elige la que aplica. Si agregamos un municipio, creamos una clase y no tocamos el servicio. También usamos Builder de Lombok para entidades legibles, Singleton a través de los beans de Spring y Facade en la capa de servicio, donde PedidoService coordina repositorios, fletes, pagos y notificaciones. Observer no está implementado: sería la siguiente evolución con eventos.")

    # =====================================================================
    # 8. Seguridad y datos
    # =====================================================================
    s = content_slide(prs, 8, "Seguridad y datos", "Seguridad e integridad desde el diseño")
    sec_steps = ["Login", "JWT HS256", "Filtro", "Rol/Propiedad", "Recurso"]
    for i, label in enumerate(sec_steps):
        x = 0.7 + i * 2.45
        add_shape(s, x, 1.6, 2.0, 0.62, LIGHT if i < 4 else GREEN, line=RGBColor(0xA9, 0xCF, 0xB9), radius=0.12)
        add_text(s, x, 1.75, 2.0, 0.3, [P(R(label, 9, True, GREEN if i < 4 else WHITE), align=PP_ALIGN.CENTER)])
        if i < 4:
            add_arrow(s, x + 2.02, 1.78, 0.25, 0.25, MID, MSO_SHAPE.RIGHT_ARROW)

    add_shape(s, 0.7, 2.65, 5.7, 3.25, WHITE, line=RGBColor(0xD9, 0xE4, 0xDC), radius=0.10)
    add_text(s, 0.95, 2.82, 5.2, 0.3, [P(R("SEGURIDAD", 9, True, GREEN))])
    sec_bullets = [
        "JWT HS256 stateless con Spring Security.",
        "BCrypt para contraseñas; nunca en texto plano.",
        "Roles: ADMIN, AGRICULTOR, COMPRADOR.",
        "Autorización por rol y por propiedad.",
        "DTOs: password_hash no sale de la API.",
        "Validación Jakarta y errores JSON uniformes.",
    ]
    for i, text in enumerate(sec_bullets):
        add_text(s, 0.95, 3.2 + i * 0.42, 5.2, 0.35,
                 [P(R("•  ", 10, True, GREEN), R(text, 9.5, False, TEXT))])

    add_shape(s, 6.7, 2.65, 5.9, 3.25, WHITE, line=RGBColor(0xD9, 0xE4, 0xDC), radius=0.10)
    add_text(s, 6.95, 2.82, 5.4, 0.3, [P(R("DATOS", 9, True, GREEN))])
    data_bullets = [
        "PostgreSQL en Producción; H2 en desarrollo y pruebas.",
        "Flyway versiona el esquema con V1__schema_inicial.sql.",
        "ddl-auto=validate: Hibernate valida, no improvisa.",
        "baseline-on-migrate para bases existentes.",
        "Credenciales por variables de entorno.",
        "Transacciones para pedidos y stock.",
    ]
    for i, text in enumerate(data_bullets):
        add_text(s, 6.95, 3.2 + i * 0.42, 5.4, 0.35,
                 [P(R("•  ", 10, True, GREEN), R(text, 9.5, False, TEXT))])
    band(s, 0.7, 6.25, 11.93, 0.5,
         "La seguridad y la integridad no son un módulo aparte: son propiedades de toda la arquitectura.",
         PALE, DARK, 10.5, False)
    notes(s, "En seguridad usamos JWT HS256, sesiones stateless, BCrypt y tres roles. La autorización también valida propiedad: un agricultor no edita el producto de otro. Los DTOs evitan exponer entidades y datos sensibles. En datos, PostgreSQL es la fuente de verdad, Flyway versiona el esquema y Hibernate solo valida. Las credenciales viven en variables de entorno, no en el repositorio.")

    # =====================================================================
    # 9. CI/CD
    # =====================================================================
    s = content_slide(prs, 9, "Entrega continua", "De un push a Producción, con evidencia")
    pipeline = [
        ("Push / PR", "main · develop"),
        ("CI", "Checkstyle · 103 tests\nJaCoCo ≥ 60 %"),
        ("CD", "Valida secretos"),
        ("Render", "Deploy hook"),
        ("Smoke test", "/api/v1/estado"),
        ("Producción", "Render + Neon"),
    ]
    for i, (title, desc) in enumerate(pipeline):
        x = 0.55 + i * 2.12
        fill = GREEN if i < 5 else DARK
        step = add_shape(s, x, 1.6, 1.85, 0.9, fill, radius=0.12)
        shape_text(step,
                   [P(R(title, 9.5, True, WHITE), align=PP_ALIGN.CENTER),
                    P(R(desc, 7, False, LIGHT), align=PP_ALIGN.CENTER)])
        if i < 5:
            add_arrow(s, x + 1.88, 1.93, 0.2, 0.24, MID, MSO_SHAPE.RIGHT_ARROW)

    evidence = [
        ("0,8 min", "CI: Checkstyle + 103 tests + JaCoCo"),
        ("4,0 min", "CD: commit → Producción verificado"),
        ("200 OK", "Producción: perfil production + PostgreSQL"),
    ]
    for i, (value, label) in enumerate(evidence):
        x = 0.7 + i * 4.1
        add_shape(s, x, 3.05, 3.75, 1.35, WHITE, line=RGBColor(0xD9, 0xE4, 0xDC), radius=0.10)
        add_text(s, x + 0.22, 3.2, 3.3, 0.5, [P(R(value, 22, True, GREEN))])
        add_text(s, x + 0.22, 3.75, 3.3, 0.45, [P(R(label, 8.5, False, GRAY))])

    gates = [
        ["Puerta", "Criterio"],
        ["Calidad", "Checkstyle 0 · 103 tests · JaCoCo ≥ 60 %"],
        ["Despliegue", "Secretos válidos · deploy hook OK"],
        ["Smoke test", "estado=OK · entorno=produccion"],
    ]
    add_table(s, gates, 0.7, 4.75, 7.4, 1.55, col_widths=[1.5, 5.9], font_size=9)
    add_text(s, 8.45, 4.8, 4.1, 1.1,
             [P(R("El smoke test no se conforma con un 200:", 9.5, True, DARK), space_after=3),
              P(R("exige evidencia de que el build desplegado es el correcto.", 9.5, False, GRAY))])
    band(s, 0.7, 6.45, 11.93, 0.38,
         "Cada cambio en main llega a Producción con calidad verificada y una prueba real.",
         GREEN, WHITE, 10.5)
    notes(s, "El pipeline tiene dos workflows. CI se ejecuta en push y pull request a main y develop: Checkstyle, 103 pruebas y JaCoCo. CD se ejecuta en main: repite los quality gates, valida secretos, dispara el deploy hook de Render y hace un smoke test contra /api/v1/estado. Ese smoke test exige estado OK y entorno produccion, así sabemos que no estamos viendo una versión vieja. En el último run funcional, CI tardó 0,8 minutos y el commit a producción verificado, 4,0 minutos.")

    # =====================================================================
    # 10. Métricas
    # =====================================================================
    s = content_slide(prs, 10, "Métricas", "La calidad se mide; no se declara",
                      "Corte: 3 de diciembre de 2026 · ./mvnw clean verify en verde")
    kpis = [("103", "pruebas"), ("93,14 %", "instrucciones"), ("69,17 %", "ramas"), ("0", "Checkstyle")]
    for i, (value, label) in enumerate(kpis):
        kpi_card(s, 0.7 + i * 3.02, 1.72, 2.72, 1.2, value, label, GREEN if i % 2 == 0 else MID)

    metrics = [
        ["Dimensión", "Métrica", "Resultado"],
        ["Cobertura", "Líneas", "93,30 % (808 / 866)"],
        ["Escala", "Archivos Java de producción", "87 (~2.900 líneas)"],
        ["API", "Mapeos REST / controladores", "28 / 11"],
        ["Datos", "Entidades / repositorios", "10 / 8"],
        ["CI", "Duración", "0,8 min"],
        ["CD", "Commit → Producción verificado", "4,0 min"],
        ["Operación", "Health check", "200 OK · PostgreSQL"],
    ]
    add_table(s, metrics, 0.7, 3.2, 11.93, 2.9, col_widths=[1.7, 5.1, 5.1], font_size=9.2)
    add_text(s, 0.7, 6.25, 11.9, 0.55,
             [P(R("Transparencia: Velocity, CFD y Lead Time no se reportan porque el historial del tablero no está exportado. No se inventan cifras.", 9, False, GRAY))])
    notes(s, "Estas son las métricas del corte. 103 pruebas, cero fallos. 93,14 % de instrucciones, 69,17 % de ramas y 93,30 % de líneas, muy por encima del mínimo de 60 %. Cero violaciones de Checkstyle. La API tiene 28 mapeos sobre 11 controladores, 10 entidades y 8 repositorios. CI tarda 0,8 minutos y el commit a producción verificado, 4 minutos. Lo que no voy a hacer es inventar Velocity o Lead Time: requieren el historial del tablero y no está exportado.")

    # =====================================================================
    # 11. Riesgos y mitigaciones
    # =====================================================================
    s = content_slide(prs, 11, "Riesgos", "Conocemos los límites y tenemos ruta")
    risks = [
        ("Cold start de Render", "30–60 s en la primera visita", "Warm-up, monitoreo y plan pago si se exige SLA."),
        ("Secretos duplicados", "GitHub + Render", "Rotación documentada y mínimo privilegio."),
        ("Sin rollback automático", "Volver atrás toma tiempo", "Redeploy del tag anterior; evolucionar a blue-green."),
        ("Concurrencia de stock", "Riesgo de sobreventa en picos", "Transacción actual; siguiente: bloqueo optimista."),
        ("Observabilidad limitada", "Diagnóstico lento", "Health check hoy; siguiente: Actuator y alertas."),
        ("Pago simulado", "No cobra de verdad", "Integrar pasarela real en la siguiente iteración."),
    ]
    for i, (risk, impact, mitigation) in enumerate(risks):
        col, row = i % 3, i // 3
        x, y = 0.7 + col * 4.05, 1.7 + row * 1.85
        add_shape(s, x, y, 3.8, 1.6, WHITE, line=RGBColor(0xD9, 0xE4, 0xDC), radius=0.10)
        add_text(s, x + 0.18, y + 0.13, 3.4, 0.35, [P(R(risk, 11, True, DARK))])
        add_text(s, x + 0.18, y + 0.5, 3.4, 0.25, [P(R(impact, 8, True, RED))])
        add_text(s, x + 0.18, y + 0.82, 3.4, 0.65, [P(R("Mitigación: " + mitigation, 8.3, False, GRAY))])
    band(s, 0.7, 5.55, 11.93, 0.55,
         "Un producto serio no oculta sus límites: los prioriza y los convierte en roadmap.",
         PALE, DARK, 11.5, False)
    notes(s, "También sabemos qué nos falta. Render en capa gratuita tiene cold start; si el SLA importa, hay que pasar a un plan pago o hacer warm-up. Los secretos están en GitHub y Render y requieren rotación. No tenemos rollback automático: hoy se resuelve redesplegando el tag anterior; el siguiente paso es blue-green. La concurrencia de stock está cubierta por transacción, pero falta bloqueo optimista. La observabilidad se limita al health check. Y el pago es simulado: la pasarela real está en el roadmap.")

    # =====================================================================
    # 12. Roadmap
    # =====================================================================
    s = content_slide(prs, 12, "Roadmap", "De producto académico a plataforma escalable")
    columns = [
        ("CORTO PLAZO", "1–2 iteraciones", GREEN, [
            "Bloqueo optimista y pruebas de concurrencia.",
            "Paginación de catálogo y pedidos.",
            "Actuator, métricas y alertas.",
            "Testcontainers para integración PostgreSQL.",
        ]),
        ("MEDIANO PLAZO", "3–6 meses", MID, [
            "Pasarela de pagos real.",
            "Refresh tokens y permisos granulares.",
            "Notificaciones por eventos (Observer).",
            "Analítica para el productor.",
        ]),
        ("LARGO PLAZO", "6–12+ meses", DARK, [
            "Expansión a otras regionales.",
            "SLA y plan de continuidad.",
            "Analítica de demanda y precios.",
            "Plataforma multi-región.",
        ]),
    ]
    for i, (title, horizon, color, bullets) in enumerate(columns):
        x = 0.7 + i * 4.1
        add_shape(s, x, 1.6, 3.8, 0.7, color, radius=0.10)
        add_text(s, x + 0.2, 1.72, 3.4, 0.28, [P(R(title, 9, True, WHITE))])
        add_text(s, x + 0.2, 1.98, 3.4, 0.22, [P(R(horizon, 8, False, LIGHT))])
        add_shape(s, x, 2.3, 3.8, 3.55, WHITE, line=RGBColor(0xD9, 0xE4, 0xDC), radius=0.10)
        for j, bullet in enumerate(bullets):
            add_text(s, x + 0.2, 2.5 + j * 0.72, 3.4, 0.6,
                     [P(R("•  ", 10, True, color), R(bullet, 9.5, False, TEXT))])
    add_line(s, 0.7, 6.25, 12.6, 6.25, color=MID, width=2.5)
    for label, x in [("Hoy", 0.7), ("1–2 iteraciones", 4.4), ("6 meses", 8.1), ("12+ meses", 11.4)]:
        add_shape(s, x, 6.12, 0.18, 0.25, AMBER, shape=MSO_SHAPE.OVAL)
        add_text(s, x - 0.2, 6.42, 1.6, 0.25, [P(R(label, 8, True, GRAY))])
    notes(s, "El roadmap tiene tres horizontes. Corto plazo: concurrencia, paginación, observabilidad y Testcontainers. Mediano: pasarela de pagos real, refresh tokens, notificaciones por eventos y analítica para el productor. Largo: expansión regional, SLA y analítica de demanda. La arquitectura por capas y el pipeline permiten crecer sin reescribir el núcleo.")

    # =====================================================================
    # 13. Cierre
    # =====================================================================
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = DARK
    add_shape(s, 9.8, -1.0, 4.8, 4.8, RGBColor(0x14, 0x3D, 0x2F), shape=MSO_SHAPE.OVAL)
    add_text(s, 0.7, 0.55, 3.0, 0.28, [P(R("CIERRE", 10, True, AMBER))])
    add_text(s, 0.7, 0.8, 8.5, 0.7, [P(R("Tres ideas para llevarse", 32, True, WHITE))])

    ideas = [
        ("01", "Visión", "Comercio directo, justo y trazable entre el campo y la ciudad."),
        ("02", "Arquitectura", "MVC en 4 capas, patrones con criterio y seguridad desde el diseño."),
        ("03", "Entrega", "CI/CD automatizado, métricas verificables y producción funcionando."),
    ]
    for i, (num, title, desc) in enumerate(ideas):
        x = 0.7 + i * 3.3
        add_shape(s, x, 1.9, 3.0, 2.05, RGBColor(0x14, 0x3D, 0x2F), line=RGBColor(0x2E, 0x8B, 0x57), radius=0.10)
        add_text(s, x + 0.22, 2.05, 0.6, 0.3, [P(R(num, 10, True, AMBER))])
        add_text(s, x + 0.22, 2.38, 2.5, 0.4, [P(R(title, 15, True, WHITE))])
        add_text(s, x + 0.22, 2.88, 2.5, 0.95, [P(R(desc, 9.5, False, LIGHT))])

    # QR
    qr_path = Path(tempfile.gettempdir()) / "agrovalle_qr.png"
    qr = qrcode.QRCode(version=2, box_size=10, border=1)
    qr.add_data(URL)
    qr.make(fit=True)
    qr.make_image(fill_color="#0B2A20", back_color="white").save(qr_path)
    s.shapes.add_picture(str(qr_path), Inches(10.55), Inches(1.85), width=Inches(2.1), height=Inches(2.1))
    add_text(s, 10.45, 4.05, 2.3, 0.5,
             [P(R("Escanea y abre Producción", 8.5, True, LIGHT), align=PP_ALIGN.CENTER)])

    add_text(s, 0.7, 4.35, 9.2, 0.35, [P(R("Demo en vivo", 10, True, AMBER))])
    demo = "Catálogo y búsqueda  →  Pedido con flete  →  Panel del agricultor  →  /api/v1/estado"
    add_text(s, 0.7, 4.7, 9.3, 0.5, [P(R(demo, 10.5, False, WHITE))])
    add_text(s, 0.7, 5.45, 9.5, 0.4, [P(R("Gracias. ¿Preguntas?", 24, True, WHITE))])
    add_text(s, 0.7, 6.1, 10.5, 0.3, [P(R(URL, 9, False, LIGHT))])
    notes(s, "Para cerrar, tres ideas. Primero, una visión clara: comercio directo, justo y trazable. Segundo, una arquitectura que no es solo académica: cuatro capas, patrones aplicados con criterio y seguridad desde el diseño. Tercero, una entrega real: CI/CD, métricas verificables y producción funcionando. Ahora hacemos una demo corta y quedamos atentos a sus preguntas.")

    # =====================================================================
    # 14. Anexo: Evidencias
    # =====================================================================
    s = content_slide(prs, 14, "Anexo · Evidencias", "Enlaces y comandos de verificación")
    evidence = [
        ["Evidencia", "Enlace / valor"],
        ["Repositorio", "github.com/kbalantamezu-ops/AgroValle-Connect"],
        ["Producción", URL],
        ["Health check", HEALTH],
        ["CI (run funcional)", "github.com/kbalantamezu-ops/AgroValle-Connect/actions/runs/46500206001"],
        ["CD (run funcional)", "github.com/kbalantamezu-ops/AgroValle-Connect/actions/runs/46500206109"],
        ["Tag final", "v3.0.0-final"],
        ["ADR de despliegue", "docs/architecture-decisions/ADR-001-despliegue-produccion-paas.md"],
    ]
    add_table(s, evidence, 0.7, 1.55, 11.93, 3.2, col_widths=[2.2, 9.7], font_size=9)
    add_shape(s, 0.7, 5.0, 11.93, 1.35, PALE, line=RGBColor(0xD9, 0xE4, 0xDC), radius=0.10)
    add_text(s, 0.95, 5.15, 11.3, 1.1,
             [P(R("Comandos de verificación", 9, True, GREEN), space_after=4),
              P(R("./mvnw clean verify", 10, True, DARK), space_after=2),
              P(R("curl -i " + HEALTH, 10, True, DARK))])
    notes(s, "Anexo de evidencias. Aquí están el repositorio, la URL de producción, el health check, los runs de CI y CD, el tag y el ADR. Si el jurado pide reproducibilidad, estos son los comandos.")

    # =====================================================================
    # 15. Anexo: Preguntas frecuentes
    # =====================================================================
    s = content_slide(prs, 15, "Anexo · Preguntas", "Preguntas esperadas y respuestas cortas")
    qa = [
        ("¿Por qué Spring Boot?", "Java 17 LTS, seguridad, JPA, validación y pruebas en un ecosistema maduro."),
        ("¿Por qué MVC 4 capas?", "Separa responsabilidades, permite probar sin base y cambiar la interfaz sin tocar el dominio."),
        ("¿Cómo evitan que el código se degrade?", "Checkstyle, 103 pruebas y JaCoCo ≥ 60 % en cada push; el CD no despliega si falla."),
        ("¿Qué pasa si Render se cae?", "Health check para detectarlo; app stateless; redeploy del tag v3.0.0-final. Falta rollback automático."),
        ("¿Cómo escalan la base?", "PostgreSQL con índices y consultas filtradas; siguiente: paginación y bloqueo optimista."),
        ("¿Por qué no hay Velocity?", "El historial del tablero no está exportado. No inventamos cifras; las métricas de ingeniería sí están verificadas."),
    ]
    for i, (q, a) in enumerate(qa):
        col, row = i % 2, i // 2
        x, y = 0.7 + col * 6.1, 1.55 + row * 1.62
        add_shape(s, x, y, 5.85, 1.3, WHITE, line=RGBColor(0xD9, 0xE4, 0xDC), radius=0.10)
        add_text(s, x + 0.18, y + 0.12, 5.5, 0.3, [P(R(q, 9.5, True, GREEN))])
        add_text(s, x + 0.18, y + 0.48, 5.5, 0.75, [P(R(a, 8.8, False, TEXT))])
    notes(s, "Anexo de preguntas. Las respuestas están pensadas para ser cortas y defendibles; si una pregunta requiere más detalle, se puede profundizar en la arquitectura o en el pipeline.")

    # =====================================================================
    # 16. Anexo: Checklist
    # =====================================================================
    s = content_slide(prs, 16, "Anexo · Checklist", "Antes de presentar")
    checks = [
        "Abrir Producción y verificar 200 OK.",
        "Tener a mano /api/v1/estado con perfil production.",
        "Probar catálogo, pedido y panel.",
        "Abrir el run de CD en GitHub Actions.",
        "Abrir el reporte JaCoCo en target/site/jacoco.",
        "Verificar que la demo no dependa de datos borrados.",
        "Calentar Render 2 minutos antes si está dormido.",
        "Tener el tag v3.0.0-final como respaldo.",
    ]
    for i, text in enumerate(checks):
        col, row = i % 2, i // 2
        x, y = 0.7 + col * 6.1, 1.55 + row * 0.78
        add_text(s, x, y, 0.35, 0.35, [P(R("□", 14, True, GREEN))])
        add_text(s, x + 0.38, y + 0.03, 5.4, 0.5, [P(R(text, 10, False, TEXT))])
    add_shape(s, 0.7, 5.15, 11.93, 0.8, PALE, line=RGBColor(0xD9, 0xE4, 0xDC), radius=0.10)
    add_text(s, 0.95, 5.27, 11.3, 0.6,
             [P(R("Plan B", 9, True, AMBER), space_after=3),
              P(R("Si la demo falla: mostrar /api/v1/estado, el run de CD en verde y el reporte JaCoCo. La evidencia queda, aunque la red falle.", 9.5, False, TEXT))])
    notes(s, "Checklist final. Verificar producción, tener el health check a mano, probar los flujos, abrir el run de CD y el reporte de cobertura. Si Render está dormido, calentarlo dos minutos antes. Si la demo falla, el plan B es mostrar el health check, el pipeline y el reporte JaCoCo.")

    prs.save(OUT)
    print(f"OK: {OUT}")
    print(f"Slides: {len(prs.slides)}")


if __name__ == "__main__":
    build()
