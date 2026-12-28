from medir import *
import itertools

D = np.load(out / "serie.npz")
A = D["L"]
V = D["V"]
B = D["built"]
r = list(csv.DictReader((out / "observaciones.csv").open(encoding="utf-8-sig")))[:]
r = [x for x in r if x["sitio"] == "Yáñez"]
T = np.array([float(x["sitio_C"]) for x in r])
N = np.array([float(x["ndvi"]) for x in r])
i, j = np.indices(B.shape)
X, Y = M * (10 * j + 5, 10 * i + 5)
m = list(masks())


def ctr(z):
    p, q = np.where(z)
    return M * (q.mean() + 0.5, p.mean() + 0.5)


ok = np.isfinite(A).all(0)
for _, z, *_ in m:
    x, y = ctr(z)
    ok &= np.hypot(X - x, Y - y) > 1500
x, y = ctr(m[0][1])
ok &= np.hypot(X - x, Y - y) < 8500
# Match exclusively on pre-2017 observations
dist = np.sqrt(
    np.mean(
        ((T[:8, None, None] - A[:8]) / 1.5) ** 2
        + ((N[:8, None, None] - V[:8]) / 0.04) ** 2,
        axis=0,
    )
)
chosen = []
rows = []
for k in np.argsort(np.where(ok, dist, np.inf).ravel()):
    a, b = divmod(int(k), 100)
    if not ok[a, b]:
        break
    if all(np.hypot(a - c, b - d) >= 3 for c, d in chosen):
        chosen.append((a, b))
        lon, lat = transform(crs, geo, [X[a, b]], [Y[a, b]])
        rows.append(
            dict(
                id=f"H{a:02}{b:02}",
                lon=lon[0],
                lat=lat[0],
                distancia=round(dist[a, b], 4),
                construido_2021=round(float(B[a, b]), 3),
            )
        )
    if len(chosen) == 20:
        break
save("referencias", rows)
series = []
for count in [5, 10, 20]:
    y = (
        (T - np.mean([A[:, a, b] for a, b in chosen[:count]], axis=0))
        .reshape(-1, 2)
        .mean(1)
    )
    print(
        count,
        np.round(
            [y[:4].mean(), y[4:6].mean(), y[7:].mean(), y[7:].mean() - y[:6].mean()], 3
        ),
    )
    for year, z in enumerate(y, 2013):
        series.append(dict(n=count, anio=year, brecha=round(z, 4)))
save("contraste", series)
z = m[0][1]
a, b = np.where(z)
R = np.arange(1000)[:, None]
north = z & (R < (a.min() + a.max()) / 2)
south = z & ~north
rows = []
for path in sorted(Path("datos").glob("20*.npz")):
    d = np.load(path)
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
    for label, sector in [("Norte", north), ("Sur", south)]:
        assert ok[sector].mean() >= 0.8
        rows.append(
            dict(
                mitad=label,
                periodo=path.stem,
                brecha=np.median(t[sector & ok]) - np.median(t[m[0][2] & ok]),
                ndvi=np.median(nd[sector & ok]),
            )
        )
save("mitades", rows)
for j in [0, 1]:
    a = np.array([[r["brecha"], r["ndvi"]] for r in rows[j::2]])
    print(j, a[:12].mean(0), a[14:].mean(0))
