"""Une plantilla.html y los fotogramas en un solo HTML. Uso: python montar.py CARPETA_DE_FOTOGRAMAS SALIDA.html"""
import sys, io, json, base64, pathlib, urllib.parse
from PIL import Image
k = pathlib.Path(sys.argv[1]); aqui = pathlib.Path(__file__).parent
def uri(im, q):
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, alpha_quality=90, method=6); print(im.size, len(b.getvalue()) // 1024, 'KB')
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
ab = lambda n: Image.open(next(k.glob(f'{n}.*')))
p = ab('panel').convert('RGB'); w, h = p.size
panel = p.crop((round(.421 * w), round(.159 * h), round(.579 * w), round(.36 * h))).resize((160, 226))
s = (aqui / 'plantilla.html').read_text()
g = sorted(int(f.stem) for f in k.iterdir() if f.stem.isdigit())[1:-1]
icono = 'data:image/svg+xml,' + urllib.parse.quote((aqui / 'icono.svg').read_text().replace('\n', ''), safe=" =:/'()#,").replace('#', '%23')
for a, b in {'%%ICONO%%': icono, '%%TRYSTERO%%': (aqui / 'trystero.min.js').read_text(), '%%MP4%%': (aqui / 'mp4-muxer.min.js').read_text(), '%%K0%%': uri(ab(0).convert('RGB'), 84), '%%K112%%': uri(ab(112), 84), '%%PANEL%%': uri(panel, 80),
             '%%FRAMES%%': json.dumps([[a, uri(ab(a), 70)] for a in g])}.items(): s = s.replace(a, b)
pathlib.Path(sys.argv[2]).write_text(s); print(len(s) // 1024, 'KB en total')
