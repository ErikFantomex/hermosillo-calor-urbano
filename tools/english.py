"""Rebuild and verify both locales from the frozen release and English assets."""
from pathlib import Path
import re, runpy


ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs'
BASE='https://erikfantomex.github.io/hermosillo-calor-urbano/'
REPO='https://github.com/ErikFantomex/hermosillo-calor-urbano'
PAGES=('index.html','naturalista.html','difusion/index.html')
# The portfolio shell supplies the links between views. Standalone pages
# (including shared GitHub Pages links) still need their own navigation.
EMBED = """<!-- locale-start --><script>
if (window.parent !== window && (document.referrer.startsWith('https://horaciodot.dev/') ||
    location.ancestorOrigins?.[0] === 'https://horaciodot.dev')) {
  document.documentElement.classList.add('portfolio-embed');
}
</script>
<style>
.portfolio-embed header nav{display:none}
.portfolio-embed header .bar{height:auto;padding-block:10px}
.portfolio-embed header .marco{padding-top:clamp(24px,4vw,50px)}
</style><!-- locale-end -->
"""
# WordPress only needs the active view, never a visitor ID, position or search.
def strip_extras(html):
    return re.sub(r'<!-- locale-start -->.*?<!-- locale-end -->\n?', '',html,flags=re.S)

def build():
    for name in PAGES:
        p=DOCS/name
        text=p.read_text(encoding='utf8')
        if strip_extras(text)!=text:
            p.write_text(strip_extras(text),encoding='utf8',newline='\n')
    for name in ('heat','bio','gallery'):
        runpy.run_path(str(ROOT/'tools'/f'en_{name}.py'),run_name='__main__')
    for lang,slugs in [('es',('calor','biodiversidad','reels')),('en',('en','en-biodiversity','en-reels'))]:
        for name,slug in zip(PAGES,slugs):
            p=DOCS/('en' if lang=='en' else '')/name
            h=p.read_text(encoding='utf8')
            if lang=='en':
                h=h.replace('poster="../','poster="').replace(BASE+'compartir/', BASE+'en/compartir/')
                h=h.replace('below the Spanish title','below the title')
                h=h.replace(REPO+'"',REPO+'/blob/main/README.en.md"').replace(REPO+'/tree/main/research"',REPO+'/tree/main/research/en"')
                h=h.replace('<a href="https://','<a target="_blank" rel="noopener" href="https://')
            path='' if name=='index.html' else name
            meta=f'<!-- locale-start --><link rel="alternate" hreflang="es" href="{BASE}{path}"><link rel="alternate" hreflang="en" href="{BASE}en/{path}"><!-- locale-end -->\n'
            sync="""<!-- locale-start --><script>if(window.parent!==window)window.parent.postMessage('hmo/%s','https://horaciodot.dev')</script><!-- locale-end -->\n""" % slug
            h=h.replace('</head>',meta+EMBED+'</head>').replace('</body>',sync+'</body>')
            p.write_text(h,encoding='utf8',newline='\n')
if __name__=='__main__':
    build()

