# Trabajo final · Grupo 9

**Segmentación de manzanas urbanas con U-Net y transferencia espacial**  
Alex Gabriel Calatayud y Santiago Balceda  
Introducción al Procesamiento Digital de Imágenes · Facultad de Ingeniería · UNJu

## Recorrido de la entrega

La presentación actualizada para proyectar es [Defensa_mapas.pptx](Defensa_mapas.pptx), también disponible en [PDF](Defensa_mapas.pdf). Incluye la vista de las franjas de Salta en la portada y el mapa general de San Pedro en la diapositiva 25. El [guion con preguntas](Guion_preguntas.pdf) corresponde a la presentación previa a ese cambio de mapas.

Para comparar las propuestas en QGIS, cargá [Pancromatica.tif](Resultados/San_Pedro/Pancromatica.tif) y encima [Manzanas.gpkg](Resultados/San_Pedro/Manzanas.gpkg), con relleno transparente. Los contornos representan propuestas del modelo, sin referencia local validada. El archivo [Manzanas.geojson](Resultados/San_Pedro/Manzanas.geojson) ofrece las geometrías en EPSG 4326.

1. Leé **Informe_tecnico.pdf** para ver los datos, el método y los resultados en cinco páginas.
2. Abrí **Defensa.pptx** en vista del moderador para consultar las explicaciones y fuentes de cada diapositiva. **Defensa.pdf** conserva la versión para proyectar sin PowerPoint.
3. Abrí [Mapa.html](Resultados/San_Pedro/Mapa.html) en un navegador después de extraer el ZIP. El visor funciona sin conexión. Probá Centro, Cauce, Grandes cubiertas y Borde oeste. Alterná Puntuación, Clases y Contornos. La variante principal usa 0,45.
4. Abrí [Guia_de_ejecucion_y_defensa.pdf](Guia_de_ejecucion_y_defensa.pdf). La guía tiene 52 páginas. En la página 3 se puede elegir una pregunta para saltar directamente a la explicación.

## Para ensayar la exposición

- Páginas 4 a 9. Consigna, inicio, insumos del modelo y cambio a CBERS.
- Páginas 10 a 18. JSON del INPE, resolución, alineación, división espacial, máscaras y buffer.
- Páginas 19 a 27. Comparación de bandas, estructura de U-Net, pérdida, curvas y evaluación de Salta sur.
- Páginas 28 a 31. Ensayo en Salta norte con y sin Watershed. Justificación de 60 m.
- Páginas 32 a 34. Carga, ejecución y comprobación de la transferencia en Google Colab.
- Páginas 35 a 43. Interior, borde, fondo y seguimiento del píxel de fila 1160 y columna 1500 hasta el polígono 367.
- Páginas 44 a 48. Descarga, visor, otra localidad y posibles errores de San Pedro.
- Páginas 49 a 52. Inventario, comprobación en QGIS, resolución de problemas y fuentes.

## Complementos de la guía

- [Comparación de Watershed](Complementos/Watershed_Salta/Comparar_Watershed.ipynb). Para repetir las seis variantes en Colab, subí el cuaderno y cuando lo pida seleccioná [Validacion_Watershed.npz](Complementos/Watershed_Salta/Validacion_Watershed.npz). El archivo contiene matrices obtenidas de la misma predicción de Salta norte. Se incluyen la [tabla](Complementos/Watershed_Salta/Distancias_Salta.csv), la [comparación de recortes](Complementos/Watershed_Salta/Comparacion_Watershed.png) y el [gráfico](Complementos/Watershed_Salta/Sensibilidad.png).
- [Visor de 18 etapas](Complementos/Metodos/Explorar_San_Pedro.html). Abrilo en un navegador después de extraer la entrega. Podés señalar píxeles, avanzar con las flechas y comparar las vistas. La carpeta Metodos también contiene siete láminas y las 18 imágenes individuales.
- El experimento de distancias es una comprobación adicional en validación. Para ver las métricas de prueba, consultá la fila V3 de Resultados/Salta/Prueba_y_control.csv. En San Pedro se muestran propuestas sin etiquetas locales.

## Cuadernos

En [Colab](https://colab.research.google.com/) subí el cuaderno elegido. En una sesión nueva cargá los insumos en el panel Archivos, esperá a que finalicen las subidas y elegí Ejecutar todo. También podés iniciar con Ejecutar todo y seleccionar juntos los archivos cuando el cuaderno los pida. Elegí una sola forma de carga.

- **02_San_Pedro.ipynb** requiere solo San_Pedro.tif y UNet_Salta_v3.pt. Es la demostración de transferencia sin etiquetas, ejes ni otro mapa local. Genera salidas/San_Pedro.zip.
- **01_Salta.ipynb** requiere Salta.zip sin extraer, RGB.pt, RGB_NIR.pt, UNet_Salta_v2.pt y UNet_Salta_v3.pt. Por defecto reconstruye los pares, calcula la inferencia y mide las predicciones. Las curvas de entrenamiento se recuperan de la corrida guardada. Genera Salta_resultados.zip.
- **00_Recorte_opcional.ipynb** documenta la descarga desde INPE. El recorte original ya está en Insumos. Para reproducir las mediciones usá ese TIFF.

Para volver a entrenar, en 01 activá REPETIR_BANDAS para los controles binarios con ImageNet o REENTRENAR para ajustar V3 desde V2. Se recomienda GPU. Los dos controles son independientes. La comparación de bandas requiere conexión al iniciar desde ImageNet. Las métricas pueden cambiar entre equipos.

Para ejecución local se usó Python 3.12.4. Instalá las versiones de requirements.txt en un entorno propio con Jupyter y abrí los cuadernos desde esta carpeta. Las sesiones escriben en sus carpetas de trabajo y conservan los insumos originales. SHA256SUMS.txt registra la integridad de cada archivo de la entrega excepto la lista misma.

## Archivos de resultados

- [Comparación RGB y RGB + B4](Resultados/Salta/Comparacion_bandas.csv), [buffer](Resultados/Salta/buffer.csv), [validación de configuraciones](Resultados/Salta/Validacion.csv) y [prueba final de Salta](Resultados/Salta/Prueba_y_control.csv). V3 es la fila principal.
- [Mapa general](Resultados/San_Pedro/Vista_general.png), [proceso de segmentación](Resultados/San_Pedro/Proceso.png) y [sectores comparados](Resultados/San_Pedro/Sectores.csv).
- Manzanas.gpkg contiene las propuestas de V3 en EPSG 32720. Regiones.tif identifica cada región. Mascara.tif separa manzana y fondo. Manzanas.geojson usa EPSG 4326. V3_conservadora.gpkg permite inspeccionar el umbral 0,70.
- Para superponer en QGIS cargá Pancromatica.tif y encima Manzanas.gpkg, con relleno transparente. Las áreas están en metros cuadrados. Las regiones con en_borde pueden estar incompletas.

En Salta se mide la coincidencia con SIGSA. En San Pedro se muestran hipótesis para revisar. La cantidad de regiones no representa un conteo verificado de manzanas. Las escenas son de INPE, CBERS-4A WPM. Las fuentes y los límites de reproducción se detallan en la guía.
