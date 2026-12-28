from serie_base import *
from affine import Affine
from rasterio.features import geometry_mask
from scipy.ndimage import distance_transform_edt
import csv, warnings

warnings.filterwarnings("ignore", message="All-NaN slice encountered")
warnings.filterwarnings("ignore", message="Mean of empty slice")
out = Path("results")
out.mkdir(exist_ok=True)


def save(name, rows):
    with (out / (name + ".csv")).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)


U = np.load("datos/urbano.npz")
M = Affine(*U["affine"])
crs = "+proj=utm +zone=12 +datum=WGS84"
geo = "+proj=longlat +datum=WGS84"


def masks():
    R, C = np.indices((1000, 1000))
    for f in json.loads(Path("data/areas.geojson").read_text(encoding="utf8"))[
        "features"
    ]:
        g = f["geometry"]
        p = f["properties"]
        a = g["coordinates"]
        if g["type"] == "Polygon":
            x, y = transform(geo, crs, *zip(*a[0]))
            z = geometry_mask(
                [dict(type="Polygon", coordinates=[list(zip(x, y))])],
                R.shape,
                M,
                invert=True,
            )
        else:
            x, y = transform(geo, crs, [a[0]], [a[1]])
            j, i = ~M * (x[0], y[0])
            z = np.hypot(R + 0.5 - i, C + 0.5 - j) <= 5
        dist = distance_transform_edt(~z) * 30
        yield (
            p["nombre"],
            z,
            (dist >= 300) & (dist <= 900),
            (dist >= 900) & (dist <= 1500),
        )


def block(a):
    z = a.reshape(100, 10, 100, 10)
    return np.where(
        np.isfinite(z).sum(axis=(1, 3)) >= 80, np.nanmean(z, axis=(1, 3)), np.nan
    )


def run():
    sites = list(masks())
    rows = []
    L = []
    V = []
    dates = []
    for path in sorted(Path("datos").glob("20*.npz")):
        d = np.load(path)
        assert tuple(d["affine"]) == tuple(U["affine"])
        date = next(
            t[:10]
            for key, t, cloud in json.loads(path.with_suffix(".json").read_text())
            if key == str(d["scene"])
        )
        r, n = [d[k] * 0.0000275 - 0.2 for k in ("red", "nir08")]
        nd = (n - r) / np.maximum(n + r, 0.00001)
        t = d["lwir11"] * 0.00341802 - 124.15
        ok = (
            ((d["qa_pixel"] & 191) == 0)
            & (d["qa_radsat"] == 0)
            & (d["cdist"] >= 100)
            & (d["cdist"] <= 24000)
            & (d["lwir11"] > 0)
            & (r > 0)
            & (n > 0)
            & (d["qa"] <= 500)
        )
        t[~ok] = np.nan
        nd[~ok] = np.nan
        dates.append(date)
        L.append(block(t))
        V.append(block(nd))
        for name, a, b, c in sites:
            cover = [ok[z].mean() for z in (a, b, c)]

            def med(x, z):
                return round(float(np.nanmedian(x[z])), 4)

            A, B, C = map(lambda z: med(t, z), (a, b, c))
            rows.append(
                dict(
                    sitio=name,
                    fecha=date,
                    escena=str(d["scene"]),
                    pixeles=int(a.sum()),
                    cobertura=round(cover[0], 4),
                    cobertura_ref=round(cover[1], 4),
                    sitio_C=A,
                    anillo_C=B,
                    brecha=round(A - B, 4) if min(cover[:2]) >= 0.8 else "",
                    alternativa=round(A - C, 4)
                    if min(cover[0], cover[2]) >= 0.8
                    else "",
                    ndvi=med(nd, a),
                    ndvi_ref=med(nd, b),
                )
            )
            if name == "Yáñez":
                print(date, rows[-1]["brecha"], round(ok.mean(), 2))
    save("observaciones", rows)
    np.savez_compressed(
        out / "serie.npz",
        L=L,
        V=V,
        dates=dates,
        built=block(U["built"]),
        affine=U["affine"],
    )


if __name__ == "__main__":
    run()
