"""Run with python tests/english.py. Requires Node for the script syntax check."""
from pathlib import Path
from html.parser import HTMLParser
import base64, json, re, subprocess
from urllib.parse import urlsplit
DOCS=Path(__file__).resolve().parents[1]/'docs'
def track(source):
    return base64.b64decode(source.split(',',1)[1]).decode('utf8').replace('\r\n','\n')
class Verify(HTMLParser):
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        for k in ('href','poster','src'):
            s=a.get(k,'')
            if s and not s.startswith('#') and not urlsplit(s).scheme:
                assert (page.parent/urlsplit(s).path).is_file(),(page,s)
        if tag=='track' and a.get('srclang')=='en':
            assert 'default' in a
            assert track(a['src'])==(page.parent/('es.vtt' if page.name=='index.html' else 'fase2.vtt')).read_text(encoding='utf8')
for name in ['index.html','naturalista.html','difusion/index.html']:
    for lang in ['','en']:
        page=DOCS/lang/name
        html=page.read_text(encoding='utf8')
        Verify().feed(html)
        assert 'hreflang="en"' in html and 'hreflang="es"' in html and "postMessage('hmo/" in html
        for script in re.findall('<script>(.*?)</script>',html,re.S):
            subprocess.run(['node','--check'],input=script.encode(),check=True)
        if name.startswith('difusion'):
            data=json.loads(re.search(r'const datos=(.*)',html)[1])
            assert len(data['videos'])==13 and len(data['salon'])==4
            assert sum(len(r['archivos']) for r in data['laminas'])==63
            for entry in data['videos']+data['laminas']:
                for f in [entry['portada']]+entry['archivos']:
                    assert (page.parent/f).is_file(),f
                if entry['video'] and lang:
                    file={'sombrita':'../es.vtt','primos':'../fase2.vtt'}.get(entry['id'],'reels/'+entry['id']+'.vtt')
                    assert track(entry['subtitulos'])==(page.parent/file).read_text(encoding='utf8')
        print(page.relative_to(DOCS),'OK')
captions=list((DOCS/'en').rglob('*.vtt'))
assert len(captions)==13
for caption in captions:
    read=lambda p:re.findall('^.*-->.*$',p.read_text(encoding='utf8'),re.M)
    assert read(caption)==read(DOCS/caption.relative_to(DOCS/'en'))
print('13 English caption tracks match all Spanish cue timings.')

