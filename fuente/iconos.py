"""Exporta icono.svg a los tamaños que piden los sistemas. Uso: python iconos.py CARPETA (pip install cairosvg)"""
import sys, pathlib, cairosvg
svg = (pathlib.Path(__file__).parent / 'icono.svg').read_text()
sal = pathlib.Path(sys.argv[1]); sal.mkdir(exist_ok=True)
lleno = svg.replace(' rx="112"', '')   # iOS y Android recortan la forma: el color llega hasta el borde
# Android puede dejar solo el círculo central, del 80 % del ancho: la nevera tiene que caber dentro
seguro = lleno.replace('<g id="nevera">', '<g id="nevera" transform="translate(256 256) scale(.78) translate(-256 -256)">')
assert svg != lleno != seguro
for nombre, s, lado in (('icono-192', svg, 192), ('icono-512', svg, 512), ('recortable-192', seguro, 192), ('recortable-512', seguro, 512), ('apple-touch-icon', lleno, 180)):
    cairosvg.svg2png(s.encode(), write_to=str(sal / f'{nombre}.png'), output_width=lado, output_height=lado)
