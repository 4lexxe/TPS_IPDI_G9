"""Create the eight display images for NMDI and NBR from the published GeoTIFF."""
import json
from math import ceil, floor

import numpy as np
from PIL import Image, ImageColor
import rasterio
from rasterio.features import geometry_mask
from rasterio.warp import Resampling, reproject, transform_geom

from calcular_nmdi import DATA, NODATA, SEASONS, census_geometry

NBR_STYLE = {
    "limits": [-1, -0.2, -0.08, 0, 0.1, 0.25, 1],
    "colors": ["#744c3c", "#b38260", "#e0c397", "#d8ddaf", "#98ac77", "#56734b"],
}
NMDI_COLORS = ["#81414b", "#be725a", "#ead391", "#cddda6", "#85b7a2", "#3f786d"]


def geotiff(docs, index, season):
    return docs / "geotiff" / f"{index}_2025" / f"Sentinel2_SanPedro_{index}_{season}.tif"


def nmdi_style(docs):
    lows, highs = [], []
    for season in SEASONS:
        with rasterio.open(geotiff(docs, "NMDI", season)) as raster:
            array = raster.read(1, masked=True)
            lows.append(float(array.min()))
            highs.append(float(array.max()))
    return {
        "limits": [min(0, floor(100 * min(lows)) / 100), .4, .55, .7, .85, 1, max(1.1, ceil(100 * max(highs)) / 100)],
        "colors": NMDI_COLORS,
    }


def build(docs=DATA):
    styles = {"NMDI": nmdi_style(docs), "NBR": NBR_STYLE}
    reference = docs / "data/Sentinel2_SanPedro_NDVI_INVIERNO_9.png"
    with rasterio.open(reference) as record:
        projection, affine, dimensions = record.crs, record.transform, record.shape
    if projection.to_epsg() != 3857:
        raise ValueError("La referencia del visor debe estar en EPSG:3857.")
    mask = geometry_mask([transform_geom("EPSG:4326", projection, census_geometry(docs))],
                         dimensions, affine, invert=True)
    style_file = docs / "data/indices-paletas.js"
    palette = json.JSONDecoder().raw_decode(
        style_file.read_text(encoding="utf8").partition("=")[2].strip()
    )[0]
    palette["styles"].update(styles)

    for index, style in styles.items():
        bounds = np.asarray(style["limits"])
        colors = np.array([ImageColor.getrgb(c) for c in style["colors"]], dtype="uint8")
        for season in SEASONS:
            values = np.full(dimensions, NODATA, dtype="float32")
            source = geotiff(docs,index,season)
            with rasterio.open(source) as raster:
                reproject(
                    rasterio.band(raster, 1), values,
                    dst_crs=projection, dst_transform=affine,
                    dst_nodata=NODATA, resampling=Resampling.nearest,
                )
            valid = mask & np.isfinite(values) & (values != NODATA)
            if not valid.any() or values[valid].min()<bounds[0] or values[valid].max()>bounds[-1]:
                raise ValueError(f"Los valores de {source.name} quedaron fuera de la leyenda.")
            layer = np.zeros((*dimensions, 4), dtype="uint8")
            layer[valid,:3] = colors[np.searchsorted(bounds[1:-1], values[valid], side="right")]
            layer[valid,3] = 255
            target = docs / "data" / source.with_suffix(".png").name
            Image.fromarray(layer).save(target, optimize=True)
            print(target.name, int(valid.sum()), "píxeles visibles")
    style_file.write_text(
        "window.sanPedroPaletas = " + json.dumps(palette, indent=2, ensure_ascii=False) + ";\n",
        encoding="utf8",
    )


if __name__ == "__main__":
    build()
