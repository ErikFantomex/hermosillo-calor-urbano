"""Run from repo root. Inputs: narration.wav, results/serie.npz, ffmpeg on PATH."""

from PIL import Image, ImageDraw, ImageFont
import numpy as np, csv, subprocess, sys, os
from pathlib import Path
from functools import lru_cache

D = np.load("results/serie.npz")


def csvdata(n):
    return list(csv.DictReader(open("results/" + n + ".csv", encoding="utf-8-sig")))


cells = csvdata("cuadricula")
routes = [z for z in csvdata("recorridos") if z["revisar"] == "1"]
annual = [float(r["brecha"]) for r in csvdata("anual") if r["sitio"] == "Yáñez"]
W, H = 1080, 1920
ink = "#0c2828"
white = "#fffbeb"
mint = "#92e8bd"
orange = "#ff945b"
grey = "#aec7bc"


@lru_cache(None)
def font(sz, weight):
    return ImageFont.truetype(
        os.getenv("FONT_DIR", "C:/Windows/Fonts/")
        + ["arial.ttf", "arialbd.ttf", "georgia.ttf"][weight],
        sz,
    )


def label(x, y, s, size=48, c=white, w=1, anchor="la"):
    while d.textlength(s, font=font(size, w)) > 960:
        size -= 1
    d.text((x, y), s, fill=c, font=font(size, w), anchor=anchor)


def smooth(x):
    return 1 - (1 - min(1, max(0, x))) ** 3


def field(v, lo, hi):
    z = np.nan_to_num(v, nan=lo)
    p = np.array(
        [[13, 54, 61], [35, 117, 117], [241, 201, 116], [235, 94, 54], [123, 24, 54]]
    )
    return Image.fromarray(
        np.stack([np.interp(z, np.linspace(lo, hi, 5), col) for col in p.T], -1).astype(
            "uint8"
        )
    )


l = D["L"][-1]
raw = field(l, 52, 70).resize((1050, 1050), 0)


def city(points):
    im = Image.new("RGB", (900, 900), "#143636")
    g = ImageDraw.Draw(im)
    for r in cells:
        a, b = int(r["col"]) * 9, int(r["fila"]) * 9
        co = orange if r["candidata"] == "1" else "#38726a"
        g.rectangle((a, b, a + 8, b + 8), fill=co)
    if points:
        for r in routes:
            a, b = int(r["col"]) * 9 + 4, int(r["fila"]) * 9 + 4
            g.ellipse(
                (a - 13, b - 13, a + 13, b + 13), fill=white, outline=ink, width=4
            )
    return im


maps = [city(False), city(True)]
times = [0, 5, 12, 20, 29, 37, 45, 52, 58]
titles = [
    ("¿Se puede enfriar", "Hermosillo?"),
    ("14 años vistos", "desde el espacio"),
    ("El bosque creció", "en verdor"),
    ("La diferencia", "se mantuvo"),
    ("¿Y la sombra", "al caminar?"),
    ("Calor persistente,", "poco verdor"),
    ("Ocho zonas para", "recorrer a pie"),
    ("Explora el mapa", "de Hermosillo"),
]
titles[2] = ("Más verdor", "en el panteón")
notes = [
    ("Una pregunta sobre los árboles", "y el calor en Sonora."),
    ("28 imágenes Landsat de mayo y junio.", "Cada barra es un año de observación."),
    ("El índice de vegetación aumentó.", "También influyen hierbas y arbustos."),
    (
        "La brecha térmica media con el entorno",
        "fue igual al redondear ambos periodos.",
    ),
    ("Un píxel térmico abarca unos 100 m.", "Un andador ocupa solo una fracción."),
    ("En naranja, las zonas candidatas.", "Cada celda mide 300 × 300 metros."),
    ("Falta verificar sombra, flujo peatonal,", "agua y espacio para las raíces."),
    ("Consulta los datos y el código.", "Estudio independiente · Horacio Araiza"),
]


def frame(t):
    global d
    k = max(i for i, v in enumerate(times[:-1]) if t >= v)
    a = t - times[k]
    p = smooth(a / 1.2)
    im = Image.new("RGB", (W, H), ink)
    d = ImageDraw.Draw(im)
    label(70, 93, "HERMOSILLO   /   SONORA", 34, mint)
    label(1000, 93, f"{k + 1:02}   /   08", 34, mint, 1, "ra")
    d.line((70, 165, 1010, 165), fill="#3d635a", width=3)
    d.line((70, 165, 70 + 940 * t / 58, 165), fill=orange, width=6)
    for j, line in enumerate(titles[k]):
        label(65, 215 + j * 116 + int((1 - p) * 25), line, 103, white, 2)
    if k in [0, 5, 6, 7]:
        pic = raw if not k else maps[int(k != 5)]
        size = int(870 + 36 * a / (times[k + 1] - times[k]))
        im.paste(pic.resize((size, size), 0), ((W - size) // 2, 490))
        if k == 0:
            label(90, 1410, "Temperatura superficial   /   24 JUN 2026", 39)
            label(90, 1470, "52 °C     ·     Landsat 8     ·     70 °C", 37, mint)
        elif k in [5, 6]:
            label(72, 1410, "180 áreas" if k == 5 else "8 recorridos", 78, orange)
            label(
                74,
                1510,
                "1,499 celdas urbanizadas analizadas"
                if k == 5
                else "Puntos blancos   /   selección residencial",
                38,
                mint,
            )
        else:
            label(72, 1420, "horaciodot.dev", 89, mint)
    if k == 1:
        label(68, 545, "2013 — 2026", 95, orange)
        label(70, 724, "Yáñez menos entorno  /  °C", 40, mint)
        for j, b in enumerate(annual):
            x = 78 + 66 * j
            z = smooth((a - 0.14 * j) / 0.8)
            d.rectangle(
                (x, 1350 - b * 156 * z, x + 45, 1350), fill=orange if j == 6 else mint
            )
            label(x + 20, 1375, str(j + 13), 29, grey, 1, "ma")
        label(75, 1480, "2019   /   Año de transición", 42, orange)
    if k in [2, 3]:
        label(70, 557, "BOSQUE MEMORIAL YÁÑEZ", 40, mint)
        label(
            70,
            650,
            "Vegetación · NDVI" if k == 2 else "Temperatura superficial relativa",
            53,
        )
        for j, v in enumerate(([0.117, 0.149] if k == 2 else [2.35, 2.35])):
            y = 820 + j * 355
            q = smooth((a - 1 - j * 1.6) / 1.2)
            label(70, y, "2013 — 2018" if not j else "2020 — 2026", 46, grey)
            label(
                70, y + 72, f"{v:.3f}" if k == 2 else "+2.35 °C", 125, [orange, mint][j]
            )
            d.rectangle(
                (70, y + 248, 70 + 920 * q * v / (0.16 if k == 2 else 2.6), y + 288),
                fill=[orange, mint][j],
            )
    if k == 4:
        label(70, 580, "100 m", 85, orange)
        for j in range(10):
            for i in range(10):
                x, y = 155 + i * 77, 728 + j * 77
                d.rectangle((x, y, x + 73, y + 73), fill="#345752")
        d.rectangle((155, 1070, 921, 1104), fill="#d8bc8c")
        for j in range(7):
            x = 218 + 104 * j
            r = 33 * smooth((a - 0.25 * j) / 1.5)
            d.ellipse((x - r, 1080 - r, x + r, 1080 + r), fill=mint)
        label(70, 1530, "Esquema ilustrativo de escala", 36, grey)
    for j, s in enumerate(notes[k]):
        label(68, 1622 + 59 * j, s, 45, white, 0)
    label(70, 1800, "HORACIO ARAIZA     /     DATOS URBANOS", 33, mint)
    label(
        70,
        1852,
        "USGS Landsat  ·  ESA WorldCover 2021  ·  © OpenStreetMap",
        28,
        grey,
        0,
    )
    return im


if __name__ == "__main__":
    fps = 24
    frame(3).save("docs/portada.jpg", quality=92)
    proc = subprocess.Popen(
        [
            os.getenv("FFMPEG", "ffmpeg"),
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "1080x1920",
            "-r",
            str(fps),
            "-i",
            "-",
            "-i",
            sys.argv[1],
            "-c:v",
            "libx264",
            "-threads",
            "5",
            "-preset",
            "veryfast",
            "-crf",
            "19",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-movflags",
            "+faststart",
            "docs/hermosillo.mp4",
        ],
        stdin=subprocess.PIPE,
    )
    for i in range(58 * fps):
        proc.stdin.write(frame(i / fps).tobytes())
    proc.stdin.close()
    assert proc.wait() == 0
