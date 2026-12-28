import sys, json, os

import xml.etree.ElementTree as ET
import requests, certifi, numpy as np, rasterio as rio
from rasterio.warp import transform
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def get(url, **kw):
    with requests.Session() as s:
        s.trust_env = False
        r = s.get(url, timeout=45, **kw)
        r.raise_for_status()
        return r


base = "https://planetarycomputer.microsoft.com/api/"
lon, lat = -110.96, 29.08
Path("datos").mkdir(exist_ok=True)


def download(pair):
    year, month = pair
    out = Path(f"datos/{year}_{month}.npz")
    if out.exists():
        return
    a = get(
        base + "stac/v1/search",
        params=dict(
            collections="landsat-c2-l2",
            bbox="-110.99,29.08,-110.94,29.13",
            datetime=f"{year}-{month}-01T00:00:00Z/{year}-{month}-30T23:59:59Z",
            limit=50,
        ),
    ).json()
    scenes = sorted(
        [
            f
            for f in a["features"]
            if "_L2SP_035040_" in f["id"]
            and f["id"].startswith(("LC08", "LC09"))
            and f["id"].endswith("T1")
        ],
        key=lambda f: f["properties"]["eo:cloud_cover"],
    )
    Path(f"datos/{year}_{month}.json").write_text(
        json.dumps(
            [
                [
                    f["id"],
                    f["properties"]["datetime"],
                    f["properties"]["eo:cloud_cover"],
                ]
                for f in scenes
            ],
            indent=2,
        )
    )
    f = scenes[1 if pair == (2022, "05") else 0]
    print(f["id"])

    def read(k):
        h = f["assets"][k]["href"]
        url = get(base + "sas/v1/sign", params={"href": h}).json()["href"]
        with rio.Env(
            GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
            CURL_CA_BUNDLE=certifi.where(),
            GDAL_HTTP_MAX_RETRY="2",
            GDAL_HTTP_TIMEOUT="35",
        ):
            with rio.open(url) as src:
                assert "zone=12 " in src.crs.to_proj4() and src.res == (30, 30)
                x, y = transform("+proj=longlat +datum=WGS84", src.crs, [lon], [lat])
                i, j = src.index(x[0], y[0])
                win = rio.windows.Window(j - 500, i - 500, 1000, 1000)
                return k, src.read(1, window=win), tuple(src.window_transform(win))[:6]

    with ThreadPoolExecutor(6) as pool:
        data = list(
            pool.map(read, "red nir08 lwir11 qa_pixel qa_radsat cdist qa".split())
        )
    if len(set(t for k, v, t in data)) != 1:
        raise ValueError("grid")
    np.savez_compressed(
        out, affine=data[0][2], scene=f["id"], **{k: v for k, v, t in data}
    )
    print("OK", year)


def job(pair):
    try:
        download(pair)
    except Exception as e:
        print(pair, type(e).__name__)


with ThreadPoolExecutor(3) as pool:
    list(
        pool.map(
            job,
            [
                (year, m)
                for m in ("06", "05")
                for year in [
                    2013,
                    2026,
                    2018,
                    2025,
                    2015,
                    2022,
                    2017,
                    2024,
                    2014,
                    2020,
                    2016,
                    2021,
                    2023,
                    2019,
                ]
            ],
        )
    )
