"""Funciones auxiliares para armar las diapositivas con python-pptx."""
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ANCHO, ALTO = 13.333, 7.5
TINTA = RGBColor(0x1F, 0x2A, 0x33)
ACENTO = RGBColor(0x12, 0x6D, 0x78)
GRIS = RGBColor(0x5B, 0x66, 0x70)
CLARO = RGBColor(0xEE, 0xF3, 0xF4)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
FUENTE = "Calibri"


def nueva_presentacion():
    presentacion = Presentation()
    presentacion.slide_width, presentacion.slide_height = Inches(ANCHO), Inches(ALTO)
    return presentacion


def texto(diapositiva, contenido, x, y, ancho, alto, tamano=18, color=TINTA, negrita=False,
          alineacion=PP_ALIGN.LEFT, ancla=MSO_ANCHOR.TOP):
    caja = diapositiva.shapes.add_textbox(Inches(x), Inches(y), Inches(ancho), Inches(alto))
    marco = caja.text_frame
    marco.word_wrap = True
    marco.vertical_anchor = ancla
    for margen in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(marco, margen, 0)
    lineas = contenido if isinstance(contenido, list) else [contenido]
    for i, linea in enumerate(lineas):
        parrafo = marco.paragraphs[0] if i == 0 else marco.add_paragraph()
        parrafo.alignment = alineacion
        parrafo.space_after = Pt(tamano * 0.5)
        tramo = parrafo.add_run()
        tramo.text = linea
        tramo.font.size, tramo.font.bold, tramo.font.name = Pt(tamano), negrita, FUENTE
        tramo.font.color.rgb = color
    return caja


def rectangulo(diapositiva, x, y, ancho, alto, color):
    forma = diapositiva.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(ancho), Inches(alto))
    forma.fill.solid()
    forma.fill.fore_color.rgb = color
    forma.line.fill.background()
    forma.shadow.inherit = False
    return forma


def diapositiva(presentacion, titulo, pie, notas=""):
    hoja = presentacion.slides.add_slide(presentacion.slide_layouts[6])
    rectangulo(hoja, 0, 0, 0.22, ALTO, ACENTO)
    texto(hoja, titulo, 0.6, 0.38, ANCHO - 1.2, 0.9, tamano=30, negrita=True, ancla=MSO_ANCHOR.MIDDLE)
    texto(hoja, pie, 0.6, ALTO - 0.45, ANCHO - 2.2, 0.3, tamano=11, color=GRIS)
    texto(hoja, str(len(presentacion.slides)), ANCHO - 1.2, ALTO - 0.45, 0.6, 0.3, tamano=11, color=GRIS,
          alineacion=PP_ALIGN.RIGHT)
    if notas:
        hoja.notes_slide.notes_text_frame.text = notas
    return hoja


def vinetas(hoja, elementos, x, y, ancho, alto, tamano=18):
    return texto(hoja, [f"•  {elemento}" for elemento in elementos], x, y, ancho, alto, tamano=tamano)


def imagen(hoja, archivo, x, y, ancho, alto):
    """Ubica la imagen centrada dentro de la caja, sin deformarla."""
    with Image.open(archivo) as figura:
        proporcion = figura.width / figura.height
    if ancho / alto > proporcion:
        nuevo_ancho, nuevo_alto = alto * proporcion, alto
    else:
        nuevo_ancho, nuevo_alto = ancho, ancho / proporcion
    return hoja.shapes.add_picture(str(archivo), Inches(x + (ancho - nuevo_ancho) / 2),
                                   Inches(y + (alto - nuevo_alto) / 2), Inches(nuevo_ancho), Inches(nuevo_alto))


def tabla(hoja, encabezados, filas, x, y, ancho, alto_fila=0.42, tamano=13, anchos=None, resaltar=None):
    marco = hoja.shapes.add_table(len(filas) + 1, len(encabezados), Inches(x), Inches(y), Inches(ancho),
                                  Inches(alto_fila * (len(filas) + 1)))
    cuadro = marco.table
    anchos = anchos or [1] * len(encabezados)
    for j, peso in enumerate(anchos):
        cuadro.columns[j].width = Inches(ancho * peso / sum(anchos))
    for i, fila in enumerate([encabezados, *filas]):
        cuadro.rows[i].height = Inches(alto_fila)
        for j, valor in enumerate(fila):
            celda = cuadro.cell(i, j)
            celda.text = str(valor)
            celda.vertical_anchor = MSO_ANCHOR.MIDDLE
            celda.margin_left = celda.margin_right = Inches(0.08)
            celda.fill.solid()
            destacada = resaltar is not None and i - 1 == resaltar
            celda.fill.fore_color.rgb = ACENTO if i == 0 else (CLARO if destacada else BLANCO)
            parrafo = celda.text_frame.paragraphs[0]
            parrafo.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            tramo = parrafo.runs[0]
            tramo.font.size, tramo.font.name = Pt(tamano), FUENTE
            tramo.font.bold = i == 0 or destacada
            tramo.font.color.rgb = BLANCO if i == 0 else TINTA
    return marco


def numero(valor, decimales=3):
    return f"{valor:,.{decimales}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
