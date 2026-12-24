"""Une plantilla.html y los fotogramas en un solo HTML. Uso: python montar.py CARPETA_DE_FOTOGRAMAS SALIDA.html"""
import sys, io, json, base64, pathlib, urllib.parse
from PIL import Image, ImageDraw, ImageFilter
k = pathlib.Path(sys.argv[1]); aqui = pathlib.Path(__file__).parent
def uri(im, q):
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, alpha_quality=90, method=6); print(im.size, len(b.getvalue()) // 1024, 'KB')
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
ab = lambda n: Image.open(next(k.glob(f'{n}.*')))
p = ab('panel').convert('RGB'); w, h = p.size
panel = p.crop((round(.421 * w), round(.159 * h), round(.579 * w), round(.36 * h))).resize((160, 226))
def limpia(f):   # recorta el trozo sin nota y difumina el borde para que no se note la unión
    im = Image.open(f).convert('RGBA'); W, H = im.size; x, y, x2, y2 = im.getchannel('A').getbbox(); im = im.crop((x, y, x2, y2)); w, h = im.size
    d = round(W / 260); a = Image.new('L', (w, h)); ImageDraw.Draw(a).rectangle((d, d, w - d - 1, h - d - 1), fill=255); im.putalpha(a.filter(ImageFilter.BoxBlur(d - 1)))
    return [int(f.stem), *(round(v, 5) for v in (x / W, y / H, w / W, h / H)), uri(im, 84)]
limpias = [limpia(f) for f in sorted((k / 'sin-nota').iterdir(), key=lambda f: int(f.stem))]
s = (aqui / 'plantilla.html').read_text()
g = sorted(int(f.stem) for f in k.iterdir() if f.stem.isdigit())[1:-1]
icono = 'data:image/svg+xml,' + urllib.parse.quote((aqui / 'icono.svg').read_text().replace('\n', ''), safe=" =:/'()#,").replace('#', '%23')
for a, b in {'%%ICONO%%': icono, '%%TRYSTERO%%': (aqui / 'trystero.min.js').read_text(), '%%MP4%%': (aqui / 'mp4-muxer.min.js').read_text(), '%%K0%%': uri(ab(0).convert('RGB'), 84), '%%K112%%': uri(ab(112), 84), '%%PANEL%%': uri(panel, 80),
             '%%LIMPIA%%': json.dumps(limpias), '%%FRAMES%%': json.dumps([[a, uri(ab(a), 70)] for a in g])}.items(): s = s.replace(a, b)
pathlib.Path(sys.argv[2]).write_text(s); print(len(s) // 1024, 'KB en total')
