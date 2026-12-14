# Trabajo final de IPDI

## Entrega actualizada

La versión final del grupo entrena en Salta y transfiere a San Pedro de Jujuy. El código, los insumos, el informe, la presentación y los complementos están en [Entrega_Salta_San_Pedro](Entrega_Salta_San_Pedro/LEEME.md).

Para comparar en QGIS, descargá [Manzanas.gpkg](Entrega_Salta_San_Pedro/Resultados/San_Pedro/Manzanas.gpkg) junto con [Pancromatica.tif](Entrega_Salta_San_Pedro/Resultados/San_Pedro/Pancromatica.tif). Las geometrías son propuestas pendientes de validación local.

La sección siguiente documenta la versión anterior de San Pedro y Palpalá.

**Tema 1, Grupo 9. Segmentación de manzanas urbanas con U-Net y transferencia espacial**

Alex Gabriel Calatayud y Santiago Balceda

Facultad de Ingeniería, Universidad Nacional de Jujuy

La U-Net se entrena y se evalúa en San Pedro de Jujuy. Después se aplica en Palpalá con los pesos y umbrales elegidos en San Pedro. El trabajo compara RGB con una entrada que añade infrarrojo cercano, NDVI y NDBI.

| Entregable | Archivo |
| --- | --- |
| Notebook | [Cuaderno .ipynb](notebooks/Manzanas_UNet_SanPedro_Palpala.ipynb) · [Abrir en Google Colab](https://colab.research.google.com/drive/1gAYFKa1O431BFd-72w8SqoxO79maQxaM) |
| Informe | [PDF](informe/Informe_Manzanas_UNet_Tema1_Grupo9.pdf) · [Word editable](informe/Informe_Manzanas_UNet_Tema1_Grupo9.docx) |
| Presentación | [PowerPoint](presentacion/Manzanas_UNet_Tema1_Grupo9.pptx) |
| Resultados | [Métricas de transferencia](resultados/transferencia_espacial.csv) · [Figuras](resultados/figuras/) · [Archivos geoespaciales de Palpalá](resultados/palpala/) |
| Insumos | [Descargar ZIP desde GitHub](https://github.com/4lexxe/TPS_IPDI_G9/releases/download/TP_FINAL/insumos_manzanas_colab.zip) · [Descargar desde Drive](https://drive.google.com/file/d/120jV-mj4aMI6Oa8ec2qRZOev7XS7SoOV/view) |

## Ejecutar en Colab

1. Abrí el [cuaderno](https://colab.research.google.com/drive/1gAYFKa1O431BFd-72w8SqoxO79maQxaM) y guardá una copia si querés editarlo.
2. Subí `insumos_manzanas_colab.zip` desde el panel **Archivos** de Colab. El ZIP incluye los recortes Sentinel-2 L2A, la red vial de referencia, cuatro pesos entrenados y el mapa guardado.
3. Elegí **Ejecutar todo**. Con `REENTRENAR = False` se cargan los pesos guardados y se reproducen los resultados. En la sección 7 podés alternar entre las localidades, la predicción y la referencia.

## Resultados del modelo seleccionado

| Evaluación | IoU final | Dice final |
| --- | ---: | ---: |
| San Pedro de Jujuy (testeo) | 0,571 | 0,727 |
| Palpalá (transferencia) | 0,460 | 0,630 |

El [informe](informe/Informe_Manzanas_UNet_Tema1_Grupo9.pdf) muestra un bloque de testeo de San Pedro y cuatro etapas de inferencia sobre un mismo sector de Palpalá. El [mapa HTML](resultados/mapa_san_pedro_palpala.html) también se puede descargar y abrir en el navegador.

## Ejecución local

Con Python 3.12, colocá el ZIP en `TP_FINAL/` y ejecutá desde esa carpeta.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install nbclient
.\.venv\Scripts\python.exe herramientas/construir_notebook.py
```

Los resultados incluyen CSV, GeoPackage, GeoJSON, GeoTIFF y figuras. Las imágenes contienen datos modificados de Copernicus Sentinel-2 de 2026. Referencia vial de © colaboradores de OpenStreetMap, licencia ODbL.
