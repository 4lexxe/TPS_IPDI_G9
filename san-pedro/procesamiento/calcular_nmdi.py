"""Calculate the four NMDI products in the original San Pedro grid."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np
import rasterio
from rasterio.features import geometry_mask
from rasterio.warp import Resampling, reproject
from shapely import get_parts, make_valid, union_all
from shapely.geometry import mapping, shape

CATALOG = "https://earth-search.aws.element84.com/v1/search"
BBOX = (-64.89552688811091, -24.25718384771997, -64.84846538811773, -24.20934692727665)
BANDS = ("nir08", "swir16", "swir22")
NODATA = -9999
SEASONS = ("VERANO", "OTONO", "INVIERNO", "PRIMAVERA")
DATA = Path(__file__).resolve().parents[2] / "docs"


def catalog_scenes():
    args = {
        "collections": "sentinel-2-l2a",
        "bbox": ",".join(map(str, BBOX)),
        "datetime": "2025-01-01T00:00:00Z/2025-12-31T23:59:59Z",
        "query": json.dumps({"eo:cloud_cover": {"lt": 10}}),
        "limit": 100,
    }
    with urlopen(f"{CATALOG}?{urlencode(args)}", timeout=45) as response:
        result = json.load(response)
    if any(link["rel"] == "next" for link in result["links"]):
        raise RuntimeError("La consulta excede las 100 escenas. Revisar el catálogo antes de continuar.")
    return result["features"]


def seasonal_key(day):
    month_day = (day.month, day.day)
    if month_day < (3, 21) or month_day >= (12, 21):
        return "VERANO"
    if month_day < (6, 21):
        return "OTONO"
    if month_day < (9, 21):
        return "INVIERNO"
    return "PRIMAVERA"


def census_geometry(docs):
    source = (docs / "data/locsppoblacion_17.js").read_text(encoding="utf-8-sig")
    features = json.JSONDecoder().raw_decode(source[source.index("{"):])[0]["features"]
    if len(features) != 70:
        raise ValueError("El archivo censal debe contener los 70 radios de San Pedro.")
    polygons = (
        part for feature in features
        for part in get_parts(make_valid(shape(feature["geometry"])))
        if part.geom_type in {"Polygon", "MultiPolygon"}
    )
    return mapping(union_all(list(polygons)))


def aligned_band(asset, profile, categorical=False):
    metadata = asset.get("raster:bands", [{}])[0]
    values = np.full((profile["height"], profile["width"]), np.nan, dtype="float32")
    with rasterio.open(asset["href"]) as source:
        reproject(
            rasterio.band(source, 1), values,
            src_nodata=metadata.get("nodata", source.nodata),
            dst_nodata=np.nan, dst_crs=profile["crs"], dst_transform=profile["transform"],
            resampling=Resampling.nearest,
        )
    if categorical:
        return values
    return values * metadata["scale"]


def nmdi(nir, swir1, swir2, quality, inside):
    difference = swir1 - swir2
    denom = nir + difference
    valid = inside & np.isin(quality, (4, 5, 6)) & (np.abs(denom) > 1e-6)
    valid &= np.isfinite(nir) & np.isfinite(swir1) & np.isfinite(swir2)
    valid &= (nir >= 0) & (swir1 >= 0) & (swir2 >= 0)
    return np.divide(nir - difference, denom, out=np.full_like(nir, np.nan), where=valid)


def scene_index(feature, profile, inside):
    properties = feature["properties"]
    assets = feature["assets"]
    applied = properties["earthsearch:boa_offset_applied"]
    with rasterio.Env(
        GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
        CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif",
        GDAL_HTTP_MAX_RETRY=3, GDAL_HTTP_RETRY_DELAY=1, GDAL_HTTP_TIMEOUT=30,
    ):
        quality = aligned_band(assets["scl"], profile, categorical=True)
        if not np.any(inside & np.isin(quality, (4, 5, 6))):
            return np.full(inside.shape, np.nan, dtype="float32")
        reflectances = []
        for band in BANDS:
            asset = assets[band]
            values = aligned_band(asset, profile)
            if not applied:
                values += asset["raster:bands"][0]["offset"]
            reflectances.append(values)
    return nmdi(*reflectances, quality, inside)


def calculate(output, docs=DATA, scene_file=None, workers=12):
    features = json.loads(scene_file.read_text(encoding="utf8"))["features"] if scene_file else catalog_scenes()
    reference = docs / "geotiff/NDVI_2025/Sentinel2_SanPedro_NDVI_INVIERNO.tif"
    with rasterio.open(reference) as raster:
        grid = raster.profile.copy()
    inside = geometry_mask(
        [census_geometry(docs)], (grid["height"], grid["width"]), grid["transform"], invert=True,
    )

    # Convert UTC to local solar time at the centre of the same search window.
    solar_offset = timedelta(hours=(BBOX[0] + BBOX[2]) / 30)
    groups = defaultdict(list)
    for item in features:
        instant = datetime.fromisoformat(item["properties"]["datetime"])
        day = (instant + solar_offset).date()
        groups[day].append(item)
    expected = {"VERANO": 9, "OTONO": 4, "INVIERNO": 15, "PRIMAVERA": 19}
    dates = Counter(seasonal_key(day) for day in groups)
    if len(features) != 94 or dict(dates) != expected:
        raise RuntimeError(f"El catálogo devolvió otra colección: {len(features)} escenas, {dict(dates)}.")

    daily_sums = {name: np.zeros(inside.shape, dtype="float64") for name in SEASONS}
    daily_counts = {name: np.zeros(inside.shape, dtype="uint16") for name in SEASONS}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        by_day = {}
        for day, items in sorted(groups.items()):
            ordered = sorted(items, key=lambda item: (item["properties"]["eo:cloud_cover"], item["id"]))
            by_day[day] = [pool.submit(scene_index, item, grid, inside) for item in ordered]
        for number, (day, tasks) in enumerate(by_day.items(), 1):
            mosaic = np.full(inside.shape, np.nan, dtype="float32")
            for task in tasks:
                values = task.result()
                np.copyto(mosaic, values, where=~np.isfinite(mosaic) & np.isfinite(values))
            valid = np.isfinite(mosaic)
            season = seasonal_key(day)
            daily_sums[season][valid] += mosaic[valid]
            daily_counts[season][valid] += 1
            print(f"{number:02d}/47  {day}  {season}  {int(valid.sum())} celdas", flush=True)

    output.mkdir(parents=True, exist_ok=True)
    profile = dict(grid, dtype="float32", nodata=NODATA, compress="deflate", predictor=3)
    stats = {}
    with TemporaryDirectory(dir=output) as temporary:
        work = Path(temporary)
        for season in SEASONS:
            total, count = daily_sums[season], daily_counts[season]
            valid = inside & (count > 0)
            if not valid.any():
                raise RuntimeError(f"No quedaron observaciones válidas en {season}.")
            mean = np.divide(total, count, out=np.full(inside.shape, NODATA, dtype='float64'), where=valid).astype("float32")
            name = f"Sentinel2_SanPedro_NMDI_{season}.tif"
            with rasterio.open(work / name, "w", **profile) as raster:
                raster.write(mean, 1)
                raster.set_band_description(1, "NMDI estacional")
                raster.update_tags(
                    index="NMDI", year="2025", season=season, bands="B8A,B11,B12",
                    formula="(B8A - (B11 - B12)) / (B8A + (B11 - B12))",
                    valid_dates=str(expected[season]), quality="SCL 4,5,6; abs(denominator)>1e-6",
                )
            result = mean[valid]
            stats[season] = {
                "fechas": expected[season], "celdas_validas": int(valid.sum()),
                "minimo": float(result.min()), "maximo": float(result.max()),
                "promedio": float(result.mean()),
                "observaciones_min": int(count[valid].min()), "observaciones_max": int(count[valid].max()),
            }
        report = {
            "catalogo": CATALOG, "escenas": sorted(item["id"] for item in features), "fechas_solares": 47,
            "estaciones": stats, "fuente_formula": "https://doi.org/10.1029/2007GL031021",
            "offset": "Se aplica el offset STAC cuando earthsearch:boa_offset_applied es false.",
        }
        (work / "NMDI_2025.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
        for path in work.iterdir():
            path.replace(output / path.name)
    return stats


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("resultados/2025/NMDI_2025"))
    parser.add_argument("--docs", type=Path, default=DATA)
    parser.add_argument("--catalog-snapshot", type=Path)
    parser.add_argument("--workers", type=int, default=12)
    options = parser.parse_args()
    print(calculate(options.output, options.docs, options.catalog_snapshot, options.workers))
