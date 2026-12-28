from medir import *
from scipy.stats import rankdata
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.metrics import mean_absolute_error

rng = np.random.default_rng(12)
data = list(csv.DictReader((out / "observaciones.csv").open(encoding="utf-8-sig")))
assert len(data) == 196
years = np.arange(2013, 2027)
pre = years < 2019
post = years > 2019


def gap(rows, k):
    return np.array([float(r[k] or "nan") for r in rows])


def compare(z):
    a = z[pre]
    b = z[post]
    a = a[np.isfinite(a)]
    b = b[np.isfinite(b)]
    boot = rng.choice(b, (10000, len(b))).mean(1) - rng.choice(a, (10000, len(a))).mean(
        1
    )
    return [
        round(float(x), 3)
        for x in [
            a.mean(),
            b.mean(),
            b.mean() - a.mean(),
            *np.percentile(boot, [2.5, 97.5]),
        ]
    ]


summary = []
annual = []
for site in dict.fromkeys(r["sitio"] for r in data):
    rows = [r for r in data if r["sitio"] == site]
    t = gap(rows, "brecha").reshape(-1, 2)
    z = t.mean(1)
    alt = gap(rows, "alternativa").reshape(-1, 2).mean(1)
    v = (gap(rows, "ndvi") - gap(rows, "ndvi_ref")).reshape(-1, 2).mean(1)
    print(site, compare(z), compare(alt)[2], compare(v)[2], np.isfinite(z).sum())
    summary.append(
        dict(
            zip(
                [
                    "sitio",
                    "antes",
                    "despues",
                    "cambio",
                    "p025",
                    "p975",
                    "anillo_lejano",
                    "solo_mayo",
                    "solo_junio",
                    "cambio_NDVI",
                    "previa_C_anual",
                    "sin_2020",
                    "anios",
                ],
                [
                    site,
                    *compare(z),
                    compare(alt)[2],
                    compare(t[:, 0])[2],
                    compare(t[:, 1])[2],
                    compare(v)[2],
                    round(np.polyfit(years[pre], z[pre], 1)[0], 3),
                    round(np.nanmean(z[years > 2020]) - np.nanmean(z[pre]), 3),
                    np.isfinite(z).sum(),
                ],
            )
        )
    )
    for y, b, n in zip(years, z, v):
        annual.append(
            dict(sitio=site, anio=y, brecha=round(b, 3), ndvi_relativo=round(n, 4))
        )
save("comparacion", summary)
save("anual", annual)
D = np.load(out / "serie.npz")
T, V, B = D["L"], D["V"], D["built"]
assert len(T) == 28
# Reference per image, within the same fixed urban mask
urban = B >= 0.5
H = T - np.nanmedian(T[:, urban], axis=1)[:, None, None]
recent = H[-8:]
valid = urban & (np.isfinite(recent).sum(0) >= 7)
heat = np.nanmedian(recent, 0)
green = np.nanmedian(V[-8:], 0)
persistent = np.nanmean(np.where(np.isfinite(recent), recent > 0, np.nan), 0)


def pct(a):
    p = np.full(a.shape, np.nan)
    p[valid] = rankdata(a[valid]) / valid.sum()
    return p


score = 100 * (0.6 * pct(heat) + 0.3 * pct(-green) + 0.1 * persistent)
candidates = (
    valid & (heat > 0) & (persistent >= 0.75) & (pct(green) < 0.5) & (pct(heat) >= 0.75)
)
j, i = np.meshgrid(np.arange(100), np.arange(100))
X, Y = M * (10 * j + 5, 10 * i + 5)
lng, lat = np.array(transform(crs, geo, X.ravel(), Y.ravel())).reshape(2, 100, 100)
selected = []
table = []
features = []
for k in np.argsort(-np.nan_to_num(score, nan=-1).ravel()):
    a, b = divmod(int(k), 100)
    if not valid[a, b]:
        continue
    chosen = (
        candidates[a, b]
        and len(selected) < 10
        and all(np.hypot(a - x, b - y) >= 5 for x, y in selected)
    )
    if chosen:
        selected.append((a, b))
    line = dict(
        id=f"H{a:02}{b:02}",
        prioridad=len(selected) if chosen else "",
        fila=a,
        col=b,
        lat=round(lat[a, b], 6),
        lon=round(lng[a, b], 6),
        anomalia=round(heat[a, b], 2),
        ndvi=round(green[a, b], 3),
        persistencia=round(persistent[a, b], 3),
        construido=round(float(B[a, b]), 3),
        indice=round(score[a, b], 2),
        candidata=int(candidates[a, b]),
    )
    table.append(line)
    if chosen:
        print(line["id"], line["lat"], line["lon"], line["anomalia"])
    xx, yy = transform(
        crs,
        geo,
        [X[a, b] + dx for dx in [-150, 150, 150, -150, -150]],
        [Y[a, b] + dy for dy in [150, 150, -150, -150, 150]],
    )
    features.append(
        dict(
            type="Feature",
            properties=line,
            geometry=dict(type="Polygon", coordinates=[list(zip(xx, yy))]),
        )
    )
save("cuadricula", table)
(out / "cuadricula.geojson").write_text(
    json.dumps(dict(type="FeatureCollection", features=features))
)
print("urban", valid.sum(), candidates.sum())
# Spatial testing of recent anomaly from contemporaneous vegetation and built fraction
idx = valid
F = np.column_stack([green[idx], B[idx]])
target = heat[idx]
groups = (i[idx] // 10) * 10 + j[idx] // 10
pred = np.zeros_like(target)
basepred = pred.copy()
for tr, te in GroupKFold(5).split(F, target, groups):
    pred[te] = (
        RandomForestRegressor(n_estimators=100, min_samples_leaf=12, random_state=12)
        .fit(F[tr], target[tr])
        .predict(F[te])
    )
    basepred[te] = np.median(target[tr])
mae = [round(mean_absolute_error(target, p), 3) for p in (pred, basepred)]
print(mae)
(out / "modelo.json").write_text(
    json.dumps(
        dict(
            mae_rf=mae[0],
            mae_mediana=mae[1],
            n=int(valid.sum()),
            candidatas=int(candidates.sum()),
        )
    )
)
