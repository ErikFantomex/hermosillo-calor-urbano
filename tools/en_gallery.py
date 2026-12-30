"""Build the English campaign from the public Spanish snapshot and translations."""
import base64
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / 'docs'
SRC = DOCS / 'difusion/index.html'
OUT = DOCS / 'en/difusion'
SITE = 'https://horaciodot.dev/calor-y-biodiversidad-en-hermosillo/#en'
BASE = 'https://erikfantomex.github.io/hermosillo-calor-urbano/'
CLASSES = [
    ('A bag full of cousins', 'If you find more, does that mean there are more?', [
        'Fill a bag with 60 beans, buttons or tokens of about 15 different types.',
        'Draw six items one at a time. Put each one back before the next draw. Record how many different types you saw.',
        'Repeat with 44 draws. How many types did you find this time?'],
        'The contents stayed the same. You looked more often. The same thing can happen when we count wildlife.'),
    ('Your block in one color', 'Why can’t the satellite see your tree?', [
        'Draw your block on a ten-by-ten grid. Include rooftops, the street, bare soil and a tree.',
        'Count the squares covered by the tree.',
        'Fill the entire block with the most common color. Where did the tree go?'],
        'A Landsat thermal pixel covers roughly 100 meters on each side. A single temperature represents that whole area.'),
    ('Twenty steps in the shade', 'How much of the schoolyard is shaded?', [
        'Before 9 a.m., take water and a cap and walk 20 steps in a straight line.',
        'Count how many steps were in shade and multiply by five to get the percentage.',
        'Try again on another day at the same time. What changed?'],
        'Shadows move as the sun crosses the sky. That’s why we always write down the time.'),
    ('Freeze like a lizard', 'How does a lizard cool off?', [
        'In the classroom, act out three poses. Start flat, then raise your chest, then lift your whole body.',
        'When someone says “It’s getting hotter,” switch to the next pose.',
        'Rest your hand on the desk, then lift it up. When can you feel more air?'],
        'Lifting its body gets the lizard off the hot ground and lets air circulate underneath.')
]

def build():
    html = SRC.read_text(encoding='utf8')
    link = '<a lang="en" hreflang="en" href="../en/difusion/index.html">English</a>'
    if link not in html:
        html = html.replace('Mapa de biodiversidad</a>', 'Mapa de biodiversidad</a>'+link)
        SRC.write_text(html,encoding='utf8')
    before, data = html.split('const datos=')
    data, after = data.split('\n',1)
    d = json.loads(data)
    d.update(enlace=SITE, etiquetas='#StickToTheShade #Hermosillo #Sonora',
        creditos='Horacio Araiza · Independent research · 2013–2026. Data from USGS Landsat, Naturalista (iNaturalist Mexico), ESA WorldCover 2021 v200 (CC BY 4.0) and © OpenStreetMap contributors (ODbL). Original music, sound effects and illustrations.',
        salud='For a walk, head out before 9 a.m. with water and a hat. If someone becomes confused, faints or has very hot skin, call 911.')
    for s,(title,question,steps,end) in zip(d['salon'],CLASSES,strict=True):
        s.update(titulo=title,pregunta=question,pasos=steps,cierre=end)
    for key,file in [('videos','en_videos.json'),('laminas','en_slides.json')]:
        translations=json.loads((HERE/file).read_text(encoding='utf-8-sig'))
        assert set(translations)=={p['id'] for p in d[key]}
        for p in d[key]:
            p.update(translations[p['id']])
            if p['video']:
                vtt={'sombrita':'../es.vtt','primos':'../fase2.vtt'}.get(p['id'],f"reels/{p['id']}.vtt")
                p['subtitulos']='data:text/vtt;base64,'+base64.b64encode((OUT/vtt).read_bytes()).decode()
                p['archivos']=['../../difusion/'+a if not a.startswith('../') else '../'+a for a in p['archivos']]
            else:
                assert len(p['alt'])==len(p['archivos'])
                p['alt']=[s.replace('horaciodot.dev/calor.', 'horaciodot.dev/calor#en.') for s in p['alt']]
            for path in [p['portada'],*p['archivos']]:
                assert (OUT/path).is_file(),path
    before=re.sub('<h1 .*?</h1>','<h1 aria-label="Stick to the shade"><span aria-hidden="true">Stick to the</span><span class="grande" aria-hidden="true">shade</span></h1>',before)
    replacements={
        'lang="es-MX"':'lang="en"', 'es_MX':'en_US',
        BASE:BASE+'en/',
        link:'<a lang="es" hreflang="es" href="../../difusion/index.html">Español</a>',
        'Letrero «Vete por la sombrita» sobre una calle de Hermosillo, con vecinos y una cachora con gorra a la sombra.':'Neighbors and a lizard in a cap stand under a sign reading “Stick to the shade” in Hermosillo.',
        'Vete por la sombrita':'Stick to the shade',
        'En Hermosillo no es un decir.':'In Hermosillo, we mean it.',
        'Videos, carruseles e imágenes para entender el calor de la ciudad y conocer a quienes viven en ella.':'Explore urban heat and meet the wildlife of Hermosillo through short films, slides and illustrations.',
        'Míralos, descárgalos y mándalos.':'Watch, download and share. Videos have Spanish audio and English captions.',
        'url(fuentes/':'url(../../difusion/fuentes/',
        'Tableros':'Dashboards','Mapa del calor':'Urban heat map','Mapa de biodiversidad':'Biodiversity map',
        'src="cachora.png"':'src="../../difusion/cachora.png"',
        'Una cachora arenera con gorra descansa a la sombra.':'A zebra-tailed lizard in a cap rests in the shade.',
        'Tema':'Topic','#todo">Todo':'#all">All','#calor">Calor':'#heat">Heat','#biodiversidad">Biodiversidad':'#biodiversity">Biodiversity',
        'Para el salón':'In the classroom','Cuatro actividades sin aparatos, cada una con su video.':'Four screen-free activities, each with a companion video.',
        'Estudio independiente, sin partido ni aval de ninguna organización.':'Independent study with no party affiliation or organizational endorsement.',
        '← Anterior':'← Previous','Siguiente →':'Next →','Cerrar':'Close',
        'Texto para publicar':'Shareable text','Para Facebook e Instagram':'Facebook and Instagram','Para WhatsApp':'WhatsApp',
        'Comentario con la fuente':'Source note','Copiar texto':'Copy text','Abrir WhatsApp':'Open WhatsApp',
        'Este video lleva voz sintética. Al publicarlo en Instagram o Facebook, activa la etiqueta de IA.':'This video uses a synthetic voice. Turn on the AI label if posting it on Instagram or Facebook.',
        'Activa JavaScript para ver los materiales.':'Enable JavaScript to explore the collection.',
    }
    for src,dst in replacements.items():
        before=before.replace(src,dst)
    before=re.sub(r'(<meta property="og:image:alt" content=")[^"]+',r'\1Neighbors and a lizard in a cap beneath a Stick to the shade sign in Hermosillo.',before)
    for src,dst in [
        ("'Películas'","'Short films'"),('Las dos preguntas grandes, en menos de un minuto.','Two big questions, each in under a minute.'),
        ('Una sola idea en cada uno.','One idea per reel.'),('Carruseles','Slideshows'),('Para leer con calma. Publica las imágenes en orden.','Read at your own pace. Share the slides in order.'),
        ("'Historias','Historias'","'Historias','Stories'"),('Para historias y Estados de WhatsApp.','For stories and WhatsApp status updates.'),
        ('Para reenviar','Share with friends'),('Se entienden solas en cualquier grupo.','These images and stickers speak for themselves.'),
        ("'Para imprimir','Para imprimir'","'Para imprimir','Printables'"),('Para la tienda, la escuela o la parada. Pide permiso antes de pegar.','For shops, schools and bus stops. Ask before putting up a poster.'),
        ("'todo'","'all'"),("1 hoja","1 sheet"),(" imágenes'"," images'"),('Ver el video','Watch the video'),
        ("{calor:'calor',biodiversidad:'vida'}","{heat:'calor',biodiversity:'vida'}"),("['calor','biodiversidad']","['heat','biodiversity']"),
        ("+' de '+n","+' of '+n"),('Descargar video','Download video'),("'Portada'","'Cover'"),('Subtítulos','English captions'),
        ('Guardar esta imagen','Save image'),('Guardar para imprimir','Save for printing'),('Texto copiado','Copied'),('Texto seleccionado: usa Copiar','Text selected. Use Copy.'),
        ("label:'Español',srclang:'es'","label:'English',srclang:'en',default:true"),
        ("video.replaceChildren(t)","video.replaceChildren(t); t.track.mode='showing'"),
        ("nombre,clase","nombre,clase"),("p.id+'.vtt'","p.id+'.en.vtt'"),
        ("{src:p.portada,alt:''","{src:p.portada,alt:p.video?p.alt:p.alt[0]"),
        ("const id=decodeURIComponent(location.hash.slice(1)), p=porId[id]","const id=location.hash.slice(1), p=Object.hasOwn(porId,id)?porId[id]:null")
    ]:
        after=after.replace(src,dst)
    result=before+'const datos='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n'+after
    (OUT/'index.html').write_text(result,encoding='utf8')
    print('English gallery verified',len(d['videos']),sum(len(i['archivos']) for i in d['laminas']),len(d['salon']))

if __name__=='__main__':
    build()

