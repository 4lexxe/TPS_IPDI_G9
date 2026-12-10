"""Arma la presentación a partir de las tablas y figuras de resultados/."""
from pathlib import Path

import pandas as pd
from pptx.enum.text import MSO_ANCHOR

from estilo_pptx import (ACENTO, ALTO, ANCHO, BLANCO, GRIS, diapositiva, imagen, nueva_presentacion, numero,
                         rectangulo, tabla, texto, vinetas)

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS, FIGURAS = RAIZ / "resultados", RAIZ / "resultados" / "figuras"
PIE = "IPDI · UNJu · Tema 1, Grupo 9 · Segmentación de manzanas urbanas con U-Net"

test = pd.read_csv(RESULTADOS / "metricas_test_san_pedro.csv")
palpala = pd.read_csv(RESULTADOS / "metricas_palpala.csv")
transferencia = pd.read_csv(RESULTADOS / "transferencia_espacial.csv")
zonas = pd.read_csv(RESULTADOS / "errores_por_zona_palpala.csv")
impacto = pd.read_csv(RESULTADOS / "impacto_buffer_rasterizado.csv")
division = pd.read_csv(RESULTADOS / "division_espacial.csv", index_col=0)
validacion = pd.read_csv(RESULTADOS / "metricas_validacion_san_pedro.csv")
escenas = pd.read_csv(RESULTADOS / "escenas.csv").set_index("ciudad")

final = validacion["F1_objeto"].idxmax()
test_final, palpala_final = test.loc[final], palpala.loc[final]


def modelo(fila):
    buffer = "sin buffer" if fila["buffer_m"] == 0 else f"buffer −{fila['buffer_m']:g} m"
    return f"{fila['bandas']} · {buffer}"


def pct(valor, decimales=1):
    return f"{numero(valor, decimales)} %"


presentacion = nueva_presentacion()

# 1. Portada
hoja = presentacion.slides.add_slide(presentacion.slide_layouts[6])
rectangulo(hoja, 0, 0, 5.6, ALTO, ACENTO)
texto(hoja, "Segmentación de manzanas urbanas con U-Net y transferencia espacial", 0.6, 1.5, 4.5, 2.8,
      tamano=32, color=BLANCO, negrita=True)
texto(hoja, ["San Pedro de Jujuy → Palpalá", "Sentinel-2 · 26/09/2026"], 0.6, 4.4, 4.5, 1.0, tamano=18, color=BLANCO)
texto(hoja, ["Alex Gabriel Calatayud y Santiago Balceda", "Introducción al Procesamiento Digital de Imágenes",
             "Universidad Nacional de Jujuy", "Trabajo práctico final · Tema 1, Grupo 9"], 0.6, 5.5, 4.6, 1.6,
      tamano=13, color=BLANCO)
imagen(hoja, FIGURAS / "08_mapa_comparativo_palpala.png", 5.9, 1.9, 7.1, 3.7)
hoja.notes_slide.notes_text_frame.text = (
    "Presentación del trabajo: entrenamos una U-Net en San Pedro de Jujuy para extraer manzanas en imágenes "
    "Sentinel-2 y la aplicamos sin reentrenar en Palpalá.")

# 2. Objetivo y flujo
hoja = diapositiva(presentacion, "Objetivo y flujo de trabajo", PIE,
                   "El objetivo tiene dos partes: segmentar manzanas en una ciudad con etiquetas y medir cuánto se "
                   "sostiene el modelo en otra ciudad. Estos son los cinco pasos del flujo.")
texto(hoja, "Extraer manzanas urbanas de imágenes satelitales y medir cuánto generaliza el modelo de una "
            "localidad a otra.", 0.6, 1.45, 12.1, 0.9, tamano=20, color=GRIS)
pasos = [("1", "Datos", "Sentinel-2 L2A y manzanas derivadas de OpenStreetMap"),
         ("2", "Preparación", "Rasterizado con buffer negativo y recortes de 256 × 256"),
         ("3", "División espacial", "Bloques geográficos disjuntos: train, val y test"),
         ("4", "Modelo", "U-Net con ResNet-34 preentrenada; RGB frente a RGB+NIR+NDVI+NDBI"),
         ("5", "Inferencia", "Predicción en Palpalá y cotejo posterior con OpenStreetMap")]
for i, (numero_paso, nombre, detalle) in enumerate(pasos):
    x = 0.6 + i * 2.47
    rectangulo(hoja, x, 2.75, 2.27, 0.7, ACENTO)
    texto(hoja, f"{numero_paso}. {nombre}", x + 0.12, 2.75, 2.1, 0.7, tamano=16, color=BLANCO, negrita=True,
          ancla=MSO_ANCHOR.MIDDLE)
    texto(hoja, detalle, x + 0.05, 3.65, 2.17, 2.0, tamano=16)
texto(hoja, "Entregables: código reproducible, IoU, Dice y matriz de confusión por píxel, y mapa comparativo "
            "vectorial y ráster de la inferencia en Palpalá.", 0.6, 5.75, 12.1, 0.9, tamano=18, color=GRIS)

# 3. Datos
hoja = diapositiva(presentacion, "Datos: Sentinel-2 y manzanas de OpenStreetMap", PIE,
                   "Las dos ciudades salen de la misma pasada del satélite, así comparten fecha e iluminación. "
                   "La referencia se deriva de la red vial de OpenStreetMap. Las omisiones de calles o límites "
                   "pueden afectar la comparación entre la referencia y la predicción.")
imagen(hoja, FIGURAS / "01_areas_de_estudio.png", 0.5, 1.4, 8.2, 5.4)
vinetas(hoja, [f"Sentinel-2 L2A del 26/09/2026. Nubes en Palpalá: {pct(escenas.loc['Palpalá', 'nubes_pct'], 3)}",
               "Bandas nativas de 10 y 20 m, alineadas en una grilla de 5 m",
               "Manzanas construidas a partir de la red vial de OpenStreetMap",
               "Cada cara se contrae 6 m para aproximar el borde de la calle",
               "Palpalá se incorpora como referencia después de la inferencia"], 8.95, 1.6, 3.9, 5.0, tamano=15)

# 4. Buffer negativo
hoja = diapositiva(presentacion, "Rasterizado: impacto del buffer negativo", PIE,
                   "El buffer negativo contrae cada polígono antes de rasterizar y ensancha la calle en la máscara. "
                   "En la grilla nativa de 10 m, sin buffer, la mitad de las manzanas queda pegada a una vecina. "
                   "En 5 m todas quedan separadas. El costo del buffer es superficie: con 5 m se pierde un cuarto.")
imagen(hoja, FIGURAS / "02_buffer_negativo.png", 0.5, 1.35, 12.3, 3.0)
tabla(hoja, ["Buffer", "Calle mínima", "Superficie conservada", "Individualizadas en 5 m", "Individualizadas en 10 m"],
      [["Sin buffer" if f["buffer_m"] == 0 else f"−{f['buffer_m']:g} m".replace(".", ","), f"{f['calle_minima_m']:g} m", pct(f["superficie_pct"]),
        pct(f["individualizadas_5m_pct"]), pct(f["individualizadas_10m_pct"])] for _, f in impacto.head(4).iterrows()],
      0.6, 4.55, 8.3, alto_fila=0.4, tamano=13)
vinetas(hoja, ["En 10 m, sin buffer, la mitad de las manzanas se une a una vecina",
               "En 5 m la etiqueta ya separa todas",
               "Se entrenó sin buffer y con −5 m"], 9.2, 4.55, 3.7, 2.2, tamano=15)

# 5. División espacial
hoja = diapositiva(presentacion, "División espacial por bloques geográficos", PIE,
                   "Para evitar fuga de información espacial, cada bloque de 1,28 km va entero a un conjunto. "
                   "En entrenamiento sumamos recortes desplazados medio bloque, pero solo si todos los bloques que "
                   "tocan son de entrenamiento. Se excluyen de la evaluación las manzanas que atraviesan límites entre conjuntos.")
imagen(hoja, FIGURAS / "03_division_espacial.png", 0.5, 1.4, 7.6, 5.4)
vinetas(hoja, ["Bloques de 1,28 km (256 píxeles de 5 m)",
               "Asignación aleatoria estratificada por proporción de manzana",
               "Recortes solapados solo dentro de entrenamiento",
               f"Se excluyeron {int(division.loc['val', 'manzanas_excluidas_evaluacion'])} manzanas en validación "
               f"y {int(division.loc['test', 'manzanas_excluidas_evaluacion'])} en testeo por cruzar conjuntos"],
        8.4, 1.5, 4.5, 2.8, tamano=15)
tabla(hoja, ["Conjunto", "Bloques", "Recortes", "Manzana"],
      [[nombre, int(f["bloques"]), int(f["tiles"]), pct(f["manzana_pct"])] for nombre, f in division.iterrows()],
      8.4, 4.5, 4.4, alto_fila=0.42, tamano=14)

# 6. Modelo
hoja = diapositiva(presentacion, "Modelo y entrenamiento", PIE,
                   "Usamos una U-Net con encoder ResNet-34 preentrenado. Comparamos dos entradas y dos tipos de "
                   "etiqueta, cuatro modelos en total. Las curvas corresponden al entrenamiento guardado. "
                   "Las métricas que siguen se recalcularon sobre manzanas que no cruzan conjuntos.")
vinetas(hoja, ["U-Net con encoder ResNet-34 preentrenado en ImageNet",
               "Entradas: RGB (3 canales) y RGB+NIR+NDVI+NDBI (6 canales)",
               "Etiquetas: sin buffer y con buffer de −5 m → 4 modelos",
               "Pérdida BCE + Dice, AdamW, 60 épocas, lotes de 8",
               "Aumentación: rotaciones de 90° y espejados",
               "Se conserva la época con mejor IoU de validación"], 0.6, 1.5, 4.7, 5.0, tamano=15)
imagen(hoja, FIGURAS / "04_entrenamiento.png", 5.4, 1.7, 7.5, 4.4)

# 7. Métricas por píxel
hoja = diapositiva(presentacion, "San Pedro, testeo: métricas por píxel", PIE,
                   "IoU, Dice y matriz de confusión por píxel al umbral 0,5. Cada modelo se compara con su variante "
                   "de etiqueta. La comparación con una referencia común aparece en los resultados finales.")
tabla(hoja, ["Modelo", "IoU", "Dice", "Precisión", "Recall", "Exactitud"],
      [[modelo(f), numero(f["IoU"]), numero(f["Dice"]), numero(f["precision"]), numero(f["recall"]),
        numero(f["exactitud"])] for _, f in test.iterrows()],
      0.6, 1.45, 12.1, alto_fila=0.42, tamano=14, anchos=[3.2, 1, 1, 1, 1, 1])
imagen(hoja, FIGURAS / "05_matrices_de_confusion.png", 0.6, 3.75, 12.1, 3.1)

# 8. Separación de manzanas
hoja = diapositiva(presentacion, "Posprocesamiento: separar las manzanas", PIE,
                   "Con el umbral 0,5 la red devuelve una mancha urbana continua. La probabilidad baja en las calles "
                   "pero no se corta. Usamos un umbral doble: núcleos de probabilidad alta que crecen por watershed "
                   "hasta 0,5 sin unirse. El umbral de núcleo se elige en validación. Con buffer, la separación "
                   "aparece con umbrales más bajos.")
vinetas(hoja, ["Con umbral 0,5 las manzanas vecinas quedan unidas",
               "Núcleos: píxeles con probabilidad alta, uno por manzana",
               "Cada núcleo crece por watershed hasta 0,5 sin unirse al vecino",
               "Se restituye el buffer y se descartan polígonos < 500 m²",
               "Umbral de núcleo elegido en validación por F1 de objeto"], 0.6, 1.45, 12.1, 2.4, tamano=15)
imagen(hoja, FIGURAS / "06_umbral_de_nucleo.png", 0.6, 3.75, 12.1, 3.1)

# 9. Resultados por objeto
hoja = diapositiva(presentacion, "San Pedro, testeo: manzanas individualizadas", PIE,
                   "El IoU y el Dice de esta tabla comparan los cuatro modelos con la misma referencia sin buffer. "
                   "Contamos una manzana como individualizada si el polígono principal cubre al menos la mitad "
                   "y se asigna a una sola manzana según ese criterio.")
tabla(hoja, ["Modelo", "Umbral", "IoU final", "Dice final", "Individualizadas", "F1 de objeto"],
      [[modelo(f), numero(f["umbral_nucleo"], 2), numero(f["IoU_restituido"]), numero(f["Dice_final"]),
        pct(f["individualizadas_pct"]), numero(f["F1_objeto"], 2)] for _, f in test.iterrows()],
      0.6, 1.4, 12.1, alto_fila=0.38, tamano=14, anchos=[3.2, 1.0, 1.1, 1.1, 1.4, 1.1], resaltar=final)
imagen(hoja, FIGURAS / "07_predicciones_test.png", 0.6, 3.4, 12.1, 3.55)

# 10. Transferencia
hoja = diapositiva(presentacion, "Transferencia espacial: de San Pedro a Palpalá", PIE,
                   "Se comparan recortes sin solape, con umbral 0,5 y sin posprocesamiento. La inferencia se fija "
                   "antes de construir la referencia de Palpalá. La salida final del mapa se evalúa por separado.")
tabla(hoja, ["Modelo", "IoU San Pedro (test)", "IoU Palpalá", "Caída", "Dice San Pedro", "Dice Palpalá"],
      [[modelo(f), numero(f["IoU_test_san_pedro"]), numero(f["IoU_palpala"]), numero(f["caida_IoU"]),
        numero(f["Dice_test_san_pedro"]), numero(f["Dice_palpala"])] for _, f in transferencia.iterrows()],
      0.6, 1.5, 12.1, alto_fila=0.45, tamano=14, anchos=[3.2, 1.4, 1.1, 1, 1.2, 1.2])
vinetas(hoja, ["Tabla: recortes sin solape y umbral 0,5 en las dos ciudades",
               "La referencia de Palpalá se incorpora después de fijar las predicciones",
               f"Polígonos finales del modelo elegido ({modelo(palpala_final)}): precisión "
               f"{numero(palpala_final['precision'], 2)}, recall {numero(palpala_final['recall'], 2)}, "
               f"IoU {numero(palpala_final['IoU'])}, Dice {numero(palpala_final['Dice'])}",
               f"{numero(palpala_final['poligonos'], 0)} polígonos frente a {numero(palpala_final['manzanas_referencia'], 0)} "
               f"manzanas de referencia; {pct(palpala_final['individualizadas_pct'])} individualizadas"],
        0.6, 4.1, 12.1, 2.7, tamano=16)

# 11. Mapa comparativo
hoja = diapositiva(presentacion, "Palpalá: mapa comparativo de la inferencia", PIE,
                   "A la izquierda, los polígonos vectorizados. A la derecha, la comparación con la referencia. "
                   "Dominan los falsos negativos: el modelo es conservador en la ciudad nueva. Casi no hay falsos "
                   "positivos fuera de la mancha urbana.")
imagen(hoja, FIGURAS / "08_mapa_comparativo_palpala.png", 0.5, 1.35, 12.3, 5.55)

# 12. Errores por zona
hoja = diapositiva(presentacion, "Errores periurbanos e industriales en Palpalá", PIE,
                   "Los falsos positivos y negativos de esta lámina se calculan respecto de OpenStreetMap. "
                   "Los recortes muestran ejemplos periurbanos e industriales de alta discrepancia.")
tabla(hoja, ["Zona", "Referencia (ha)", "FP (ha)", "FN (ha)", "FP del fondo", "FN de la referencia", "IoU"],
      [[f["zona"], numero(f["referencia_ha"], 0), numero(f["FP_ha"], 1), numero(f["FN_ha"], 1),
        pct(f["FP_pct_del_fondo"]), pct(f["FN_pct_de_la_referencia"]) if f["referencia_ha"] else "—",
        numero(f["IoU"], 2) if f["referencia_ha"] else "—"] for _, f in zonas.iterrows()],
      0.6, 1.45, 6.6, alto_fila=0.5, tamano=12, anchos=[2.1, 1.2, 0.9, 0.9, 1.1, 1.3, 0.8])
zonas_por_nombre = zonas.set_index("zona")
vinetas(hoja, [f"El {pct(zonas_por_nombre.loc['Periurbano', 'FN_pct_de_la_referencia'])} de la referencia periurbana quedó sin detectar.",
               f"El {pct(zonas_por_nombre.loc['Industrial', 'FN_pct_de_la_referencia'])} de la referencia industrial quedó sin detectar."],
        0.6, 3.36, 6.6, 2.5, tamano=15)
imagen(hoja, FIGURAS / "09_errores_periurbano_industrial.png", 7.4, 1.4, 5.5, 5.4)

# 13. RGB frente a multiespectral
hoja = diapositiva(presentacion, "RGB frente a RGB+NIR+NDVI+NDBI", PIE,
                   "El mapa distingue dónde coinciden las predicciones finales y dónde aparece una detección "
                   "en una sola configuración. La comparación de transferencia se hizo con un solo entrenamiento por variante.")
imagen(hoja, FIGURAS / "10_rgb_frente_a_multiespectral_palpala.png", 0.5, 1.4, 6.9, 5.45)
sin_buffer = transferencia[transferencia["buffer_m"] == 0].set_index("bandas")
vinetas(hoja, [f"San Pedro (test, sin buffer): IoU {numero(sin_buffer.loc['RGB', 'IoU_test_san_pedro'])} con RGB y "
               f"{numero(sin_buffer.loc['RGB+NIR+NDVI+NDBI', 'IoU_test_san_pedro'])} con seis canales",
               f"Palpalá: IoU {numero(sin_buffer.loc['RGB', 'IoU_palpala'])} con RGB y "
               f"{numero(sin_buffer.loc['RGB+NIR+NDVI+NDBI', 'IoU_palpala'])} con seis canales",
               f"Caída al cambiar de ciudad: {numero(sin_buffer.loc['RGB', 'caida_IoU'], 2)} con RGB y "
               f"{numero(sin_buffer.loc['RGB+NIR+NDVI+NDBI', 'caida_IoU'], 2)} con seis canales",
               "Diferencias chicas y un solo entrenamiento por configuración: no son concluyentes"],
        7.7, 1.6, 5.2, 5.0, tamano=18)

# 14. Conclusiones
hoja = diapositiva(presentacion, "Conclusiones y limitaciones", PIE,
                   "Cierre: el flujo completo funciona y las métricas por píxel son razonables para 10 m. La "
                   "separación de manzanas es parcial y está limitada por la resolución. Las limitaciones principales "
                   "son la referencia derivada de OpenStreetMap y el tamaño chico de validación y testeo.")
texto(hoja, "Conclusiones", 0.6, 1.4, 6.0, 0.4, tamano=18, color=ACENTO, negrita=True)
vinetas(hoja, [f"{modelo(test_final)} individualiza {pct(test_final['individualizadas_pct'])} de las manzanas de testeo",
               f"Máscara final en San Pedro: IoU {numero(test_final['IoU_restituido'])} y Dice {numero(test_final['Dice_final'])}",
               f"Máscara final en Palpalá: IoU {numero(palpala_final['IoU'])} y Dice {numero(palpala_final['Dice'])}",
               "Las mayores omisiones en superficie aparecen en la franja periurbana"],
        0.6, 1.95, 6.0, 4.8, tamano=17)
texto(hoja, "Limitaciones", 7.0, 1.4, 5.8, 0.4, tamano=18, color=ACENTO, negrita=True)
vinetas(hoja, ["La referencia vial de OpenStreetMap puede omitir manzanas",
               "Las calles angostas se representan con pocos píxeles de las bandas nativas",
               f"Testeo en seis bloques, con {int(test_final['manzanas_referencia'])} manzanas evaluables",
               "Una fecha y una semilla por configuración"], 7.0, 1.95, 5.8, 4.8, tamano=17)

# 15. Entregables
hoja = diapositiva(presentacion, "Entregables y reproducibilidad", PIE,
                   "Todo el flujo está en un notebook que descarga los datos, entrena y genera las salidas. Los "
                   "resultados de Palpalá están en formato vectorial y ráster para abrir en QGIS.")
vinetas(hoja, ["Notebook ejecutado: notebooks/Manzanas_UNet_SanPedro_Palpala.ipynb",
               "Métricas en CSV: IoU, Dice y matriz de confusión por píxel de cada modelo",
               "Palpalá en vectorial: manzanas_palpala.gpkg (predichas, referencia y zonas) y GeoJSON",
               "Palpalá en ráster: mapa_comparativo.tif y probabilidad_manzana_pct.tif",
               "Recortes pareados de 256 × 256 en datos/tiles, con su índice y conjunto",
               "Semilla fija, versiones en requirements.txt y datos de entrada guardados en datos/"],
        0.6, 1.7, 12.1, 5.0, tamano=20)

salida = RAIZ / "presentacion" / "Manzanas_UNet_Tema1_Grupo9.pptx"
salida.parent.mkdir(exist_ok=True)
presentacion.save(salida)
print(salida)
