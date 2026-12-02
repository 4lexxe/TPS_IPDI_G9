# San Pedro de Jujuy

Visor del Grupo 9 para comparar índices de Sentinel‑2 de 2025 y consultar la población por radio censal.

- [Abrir el visor](https://4lexxe.github.io/TPS_IPDI_G9/)
- [Descargar los GeoTIFF recortados](https://4lexxe.github.io/TPS_IPDI_G9/descargas.html)
- [Ver el notebook ejecutado](procesamiento/san-pedro-2025.ipynb)
- [Descargar la presentación numerada en PDF](presentacion/san-pedro-de-jujuy.pdf)
- [Descargar la presentación numerada en modo oscuro](presentacion/san-pedro-de-jujuy-modo-oscuro.pdf)

## Visor

El mapa abre con el NDVI de invierno. El selector permite activar 16 capas de NDVI, SAVI, NDMI y NDBI, distribuidas en cuatro estaciones, además de los radios censales. Al hacer clic en un radio se abre el total de población y el histograma por edad. La leyenda se actualiza según el índice visible.

Los recursos de Leaflet, los PNG y la capa censal están en [`docs/`](../docs/). El fondo Google Satélite y Chart.js se cargan por HTTPS. Para probar el visor con un servidor local, ejecutá este comando desde la raíz.

```sh
python -m http.server 8000 --directory docs
```

Abrí `http://localhost:8000/`.

## Notebook y archivos GIS

- [`procesamiento/`](procesamiento/) reúne el notebook ejecutado, las dependencias, el shapefile de los radios y los reportes de la ejecución.
- [`docs/geotiff/`](../docs/geotiff/) incluye 28 GeoTIFF de **NDVI, SAVI, NDMI, NDBI, NBR, LST y SMI**, recortados por los radios. Conservan valores numéricos en EPSG:4326 y usan `-9999` como NoData.
- Para trabajar en QGIS, abrí [el shapefile](procesamiento/insumos/) y uno de los GeoTIFF de la estación que quieras comparar. Los PNG se usan para la visualización web.
- LST y SMI son indicadores relativos del notebook. NMDI queda pendiente.

Para repetir el procesamiento, iniciá Jupyter desde `san-pedro/procesamiento`. El notebook consulta Sentinel‑2 L2A en Earth Search y escribe los resultados debajo de `resultados/`. Las celdas de cálculo escriben 28 GeoTIFF; la última sección del notebook recorta los cuatro NDVI. La carpeta publicada de GeoTIFF incluye el recorte de los siete productos.

```sh
cd san-pedro/procesamiento
python -m pip install -r requirements.txt
python -m jupyter lab san-pedro-2025.ipynb
```

El procesamiento requiere conexión y puede tardar según la cantidad de escenas y los recursos de la computadora.
