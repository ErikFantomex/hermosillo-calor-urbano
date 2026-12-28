"""Run from repo root. Inputs: narration.wav, results/serie.npz, ffmpeg on PATH."""

from PIL import Image, ImageDraw, ImageFont
import numpy as np, csv, subprocess, sys, os
from pathlib import Path
from functools import lru_cache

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


import math,json
data=json.loads(Path('results/bio_mapa.json').read_text())
script=json.loads(Path('video/guion.json').read_text(encoding='utf8'))
times=[0,6,14,22,30,38,46,55,63]
titles=[('¿Qué tienen','en común?'),('Dos sitios,','un inventario'),('¿Más especies','en Yáñez?'),('Las mismas','seis jornadas¹'),('Las zonas','más frescas'),('Visitantes','de las flores'),('Dos días cambian','la lectura'),('Cuatro puntos','para recorrer')]
titles[3]=('Al igualar','el esfuerzo')
notes=[('Cerro Johnson y Panteón Yáñez','Hermosillo, Sonora'),('1,959 registros elegibles.','39 especies aparecen en ambos sitios.'),('También aumentaron las visitas.','De 6 a 44 jornadas de observación.'),('Seis jornadas por periodo, por mes','comparable. La muestra es pequeña.'),('Coincidencia espacial. Sin registros','allí en mayo o junio, meses de Landsat.'),('Verlos no demuestra recuperación','ni confirma una visita a una flor.'),('Julio de 2024 · Cerro Johnson','Más registros no implican expansión.'),('Sombra y vegetación por verificar.','Explora el estudio en horaciodot.dev')]
notes[3]=('Seis jornadas en cada periodo,','ajustadas por mes del año.')
def butterfly(cx,cy,t,size=1):
    w=(.64+.35*math.sin(t*5))*size
    for sign in (-1,1):
        def pts(arr):return [(cx+sign*x*w,cy+y*size) for x,y in arr]
        for wing in [[(0,0),(50,-138),(253,-245),(319,-236),(303,-84),(237,-8),(104,34)],[(0,10),(212,-6),(251,110),(169,208),(84,196),(26,115)]]:
            d.polygon(pts(wing),fill=orange,outline=ink,width=15)
            for point in wing[1:]:d.line(pts([(0,0),point]),ink,6)
        for x,y in [(260,-179),(275,-129),(230,-153),(187,137),(136,158),(105,162)]:
            u,v=pts([(x,y)])[0];d.ellipse((u-10,v-10,u+10,v+10),fill=white)
        d.line(pts([(0,0),(12,-98),(72,-179)]),mint,5)
    d.rounded_rectangle((cx-13,cy-99*size,cx+13,cy+130*size),13,fill=ink,outline=mint,width=4)
def maps(k,t):
    for l,site in enumerate(['johnson','yanez']):
        rows=data[site]['cells']
        x0=min(r['col'] for r in rows);y0=min(r['row'] for r in rows)
        width=max(r['col'] for r in rows)-x0+1
        h=max(r['row'] for r in rows)-y0+1
        step=min(468//width,640//h)
        mid=287+501*l
        label(mid,606,['CERRO JOHNSON','PANTEÓN YÁÑEZ'][l],34,grey,1,'ma')
        for r in rows:
            x=mid+(r['col']-x0-width/2)*step;y=975+(r['row']-y0-h/2)*step
            v=smooth((t-.06*(r['row']-y0))/1.1)
            co=('#365657' if not r['cool'] else mint) if k==4 else (['#20565b','#45947e','#d2ac69','#e47642','#bd422d'][max(0,min(4,int(r['temp']+2)))])
            if v>.1:d.rectangle((x,y,x+(step-3)*v,y+(step-3)*v),fill=co)
            if k==7 and r['code'] and t>1.6:
                u=x+step/2;b=y+step/2
                d.ellipse((u-22,b-22,u+22,b+22),fill=white)
                label(u,b,r['code'],24,ink,1,'mm')
        label(mid,1360,(['34 especies','7 especies'] if k==4 else ['3 recorridos','1 recorrido'])[l],49,mint,1,'ma')
    label(540,1480,'Celdas de 120 m   /   Escalas distintas',33,grey,0,'ma')
def frame(t):
    global d
    k=max(i for i,a in enumerate(times[:-1]) if t>=a)
    a=t-times[k];p=smooth(a/1.4)
    im=Image.new('RGB',(W,H),ink);d=ImageDraw.Draw(im)
    label(72,104,'HERMOSILLO    /    FASE 02',34,mint)
    label(1005,104,f'{k+1:02}   /   08',34,grey,1,'ra')
    d.line((72,172,1006,172),'#34615a',4);d.line((72,172,72+934*t/63,172),orange,6)
    for l,v in enumerate(titles[k]):label(68,227+113*l+int(32*(1-p)),v,100,white,2)
    if k==0:
        for i in range(8):
            r=110+i*52+int(17*math.sin(t+i))
            d.ellipse((540-r,955-r,540+r,955+r),outline='#194642',width=4)
        butterfly(540,949+36*math.cos(t*2),t,1.4)
        label(540,1460,'NATURALISTA  ×  LANDSAT',44,mint,1,'ma')
    elif k==1:
        label(540,515,str(round(363*p)),223,mint,1,'ma')
        label(540,784,'especies distintas',55,white,2,'ma')
        for j in range(363):
            x=105+(j%33)*27;y=964+(j//33)*39
            if j<363*smooth((a-.4)/3):
                d.ellipse((x,y,x+16,y+16),fill=orange if j<39 else mint)
        label(540,1450,'2013 — 2026',49,grey,1,'ma')
    elif k in [2,3]:
        label(74,566,'PANTEÓN YÁÑEZ    /    ESPECIES'+(' ESPERADAS' if k==3 else ''),35,grey)
        for j,v in enumerate([9,50] if k==2 else [9,12.6]):
            y=727+389*j;co=[mint,orange][j]
            label(75,y,['2020 – 2022','2023 – 2025'][j],48,white)
            label(75,y+67,str(v),133,co)
            d.rectangle((75,y+238,1005,y+300),fill='#214941')
            d.rectangle((75,y+238,75+930*smooth((a-j*1.4)/1.5)*v/(50 if k==2 else 15),y+300),fill=co)
    elif k in (4,7):maps(k,a)
    elif k==5:
        butterfly(540+80*math.sin(t*1.6),845+50*math.cos(t*2),t)
        label(540,1160,'Polinizadores potenciales',54,white,2,'ma')
        for j,v in enumerate(['Johnson     22 especies','Yáñez           4 especies']):label(540,1290+j*100,v,63,[mint,orange][j],1,'ma')
    else:
        label(75,556,'ZACATE BUFFEL  /  CERRO JOHNSON',37,grey)
        for j in range(96):
            x=100+75*(j%12);y=739+73*(j//12)
            if j<96*smooth(a/1.4):
                d.rounded_rectangle((x,y,x+55,y+55),9,fill=orange if j<71*smooth((a-2)/2) else '#46867c')
        label(540,1373,'71 de 96 registros',80,orange,1,'ma')
    for i,txt in enumerate(notes[k]):label(70,1594+i*62,txt,48,white,0)
    label(70,1777,'HORACIO ARAIZA    /    DATOS URBANOS',33,mint)
    label(70,1838,'Naturalista  ·  USGS Landsat  ·  © OpenStreetMap',30,grey,0)
    return im

if __name__ == "__main__":
    fps = 24
    frame(3).save("docs/fase2.jpg", quality=92)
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
            "docs/fase2.mp4",
        ],
        stdin=subprocess.PIPE,
    )
    for i in range(63 * fps):
        proc.stdin.write(frame(i / fps).tobytes())
    proc.stdin.close()
    assert proc.wait() == 0

