"""Escena 3D de VideoNevera (Blender/Cycles, `pip install bpy`).
Uso: python nevera3d.py SALIDA.png --ang 112 --w 1400 --spp 64 [--panel]
--panel deja visible la pared del fondo; sin él, ese hueco sale transparente para el video."""
import bpy, math, random, argparse
from math import sin, cos, pi, radians
from mathutils import Vector
ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('--ang', type=float, default=0); ap.add_argument('--w', type=int, default=700)
ap.add_argument('--spp', type=int, default=32); ap.add_argument('--panel', action='store_true')
ap.add_argument('--nota', action='store_true'); ap.add_argument('--sin-nota', action='store_true'); ap.add_argument('--fuente'); ap.add_argument('--mano')
A = ap.parse_args()
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
col = S.collection

# ---------- materiales ----------
def mat(name, c=(.8, .8, .8), rough=.4, metal=0, trans=0, ior=1.45, coat=0, sss=0, emit=0, bump=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; i = b.inputs
    i['Base Color'].default_value = (*c, 1); i['Roughness'].default_value = rough; i['Metallic'].default_value = metal
    i['Transmission Weight'].default_value = trans; i['IOR'].default_value = ior; i['Coat Weight'].default_value = coat
    i['Coat Roughness'].default_value = .04; i['Subsurface Weight'].default_value = sss; i['Subsurface Radius'].default_value = (.02, .01, .005)
    if emit: i['Emission Color'].default_value = (*c, 1); i['Emission Strength'].default_value = emit
    if bump:
        scale, stre, dist = bump; n = m.node_tree.nodes; l = m.node_tree.links
        t = n.new('ShaderNodeTexCoord'); x = n.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = 4
        bm = n.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = stre; bm.inputs['Distance'].default_value = dist
        l.new(t.outputs['Object'], x.inputs['Vector']); l.new(x.outputs[0], bm.inputs['Height']); l.new(bm.outputs[0], i['Normal'])
    if trans:   # sombra clara bajo el vidrio en vez de negra
        n = m.node_tree.nodes; l = m.node_tree.links
        lp = n.new('ShaderNodeLightPath'); tr = n.new('ShaderNodeBsdfTransparent'); mx = n.new('ShaderNodeMixShader')
        tr.inputs[0].default_value = tuple(.35 + .6 * v for v in c) + (1,)
        l.new(lp.outputs['Is Shadow Ray'], mx.inputs[0]); l.new(b.outputs[0], mx.inputs[1]); l.new(tr.outputs[0], mx.inputs[2])
        l.new(mx.outputs[0], n['Material Output'].inputs['Surface'])
    return m

def ramp(m, fac, stops, to='Base Color'):
    n = m.node_tree.nodes; r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for k, (p, c) in zip(e, stops): k.position = p; k.color = (*c, 1)
    m.node_tree.links.new(fac, r.inputs[0]); m.node_tree.links.new(r.outputs[0], n['Principled BSDF'].inputs[to]); return r

def wood(name, stops, axis, rough=.38):
    m = mat(name, rough=rough); n = m.node_tree.nodes; l = m.node_tree.links
    t = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); s = [22, 22, 22]; s[axis] = 1.3; mp.inputs['Scale'].default_value = s
    x = n.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = 1.6; x.inputs['Detail'].default_value = 9; x.inputs['Distortion'].default_value = .5
    l.new(t.outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], x.inputs['Vector']); ramp(m, x.outputs[0], stops)
    bm = n.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = .15; bm.inputs['Distance'].default_value = .002
    l.new(x.outputs[0], bm.inputs['Height']); l.new(bm.outputs[0], n['Principled BSDF'].inputs['Normal']); return m

ROJO = mat('rojo', (.44, .016, .011), .22, coat=1, bump=(9, .03, .004))
BLANCO = mat('liner', (.86, .88, .88), .28)
GOMA = mat('goma', (.62, .64, .64), .6)
CROMO = mat('cromo', (.86, .87, .88), .07, metal=1)
LATON = mat('laton', (.75, .52, .22), .25, metal=1)
VIDRIO = mat('vidrio', (.97, 1, .99), .0, trans=1)
VERDE = mat('verde', (.10, .32, .10), .02, trans=1, ior=1.5)
ACRIL = mat('acrilico', (.90, .97, .98), .10, trans=1, ior=1.2)
LECHE = mat('leche', (.90, .88, .83), .25, coat=1)
MERM = mat('mermelada', (.22, .004, .008), .25, coat=1)
TOM = mat('tomate', (.42, .010, .005), .18, coat=.6)
HOJA = mat('hoja', (.07, .20, .03), .5, bump=(60, .4, .004))
PIMI = mat('pimiento', (.05, .20, .012), .22, coat=.5)
HUEVO = mat('huevo', (.55, .27, .14), .48, sss=.12, bump=(260, .12, .0006))
PULPA = mat('pulpa', (.30, .32, .33), .95, bump=(170, .9, .003))
PAPEL = mat('papel', (.88, .85, .76), .8)
NARANJA = mat('naranja', (.72, .14, .003), .42, bump=(190, .35, .0015))
LIMON = mat('limon', (.74, .44, .008), .38, bump=(150, .3, .0015))
ZANA = mat('zanahoria', (.62, .11, .006), .5, bump=(80, .4, .002))
MOST = mat('mostaza', (.66, .32, .01), .25, coat=1); KETCH = mat('ketchup', (.48, .02, .01), .28)
ZUMO = mat('zumo', (.80, .24, .01), .25, coat=1); NEGRO = mat('negro', (.015, .015, .017), .4)
LOZA = mat('loza', (.80, .78, .72), .16, coat=.5); LOZA2 = mat('loza2', (.10, .20, .26), .18, coat=.6)
MUEBLE = mat('mueble', (.66, .63, .56), .42, bump=(40, .05, .001))
QUESO = mat('queso', (.80, .50, .10), .42, sss=.2)
ROBLE = wood('roble', [(.3, (.20, .095, .036)), (.52, (.40, .215, .092)), (.72, (.52, .31, .15))], 0)
TINTA = mat('tinta', (.02, .05, .12), .7)

# ---------- geometría ----------
def obj(name, me, m, par=None):
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    if m: me.materials.append(m)
    if par: o.parent = par
    return o
def smooth(me, a=40):
    me.shade_smooth(); me.set_sharp_from_angle(angle=radians(a))
def rr(w, h, rt, rb, inset, n=14):
    w, h = w - 2 * inset, h - 2 * inset; p = []
    for cx, cz, a0, r in ((1, 1, 0, rt), (-1, 1, 90, rt), (-1, -1, 180, rb), (1, -1, 270, rb)):
        r = max(.003, r - inset); 
        for k in range(n + 1):
            a = radians(a0 + 90 * k / n); p.append((cx * (w / 2 - r) + r * cos(a), cz * (h / 2 - r) + r * sin(a)))
    return p
def loft(name, w, h, rt, rb, prof, m, x=0, z=0, caps=(False, True), par=None, y=0):
    """Anillos rectangulares redondeados unidos a lo largo de Y."""
    v, f = [], []
    for ins, yy in prof: v += [(px, yy, pz) for px, pz in rr(w, h, rt, rb, ins)]
    n = len(v) // len(prof)
    for i in range(len(prof) - 1):
        for k in range(n): f.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
    if caps[0]: f.append(tuple(range(n)))
    if caps[1]: f.append(tuple(range(len(v) - n, len(v)))[::-1])
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); 
    import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    smooth(me); o = obj(name, me, m, par); o.location = (x, y, z); return o
def arc(i0, y0, i1, y1, n=6, conv=True):
    return [(i0 + (i1 - i0) * (1 - cos(k / n * pi / 2)), y0 + (y1 - y0) * sin(k / n * pi / 2)) if conv else
            (i0 + (i1 - i0) * sin(k / n * pi / 2), y0 + (y1 - y0) * (1 - cos(k / n * pi / 2))) for k in range(n + 1)]
def box(name, x0, x1, y0, y1, z0, z1, m, bev=.004, par=None):
    me = bpy.data.meshes.new(name); c = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    me.from_pydata(c, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    o = obj(name, me, m, par)
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3
    me.shade_smooth(); me.set_sharp_from_angle(angle=radians(80)) if not bev else me.shade_flat(); return o
def lathe(name, prof, m, loc, par=None, seg=64, lob=0, a=50):
    v, f = [], []; n = len(prof)
    for k in range(seg):
        t = 2 * pi * k / seg; q = 1 - lob * abs(sin(t * 2.5)) ** 8 if lob else 1
        v += [(r * q * cos(t), r * q * sin(t), z) for r, z in prof]
    for k in range(seg):
        for i in range(n - 1): a0, b0 = k * n + i, ((k + 1) % seg) * n + i; f.append((a0, b0, b0 + 1, a0 + 1))
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f)
    import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    smooth(me, a); o = obj(name, me, m, par); o.location = loc; return o
def suave(pts, n=6):
    """Catmull-Rom para perfiles de botella y fruta."""
    o = []; P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(n):
            t = k / n; o.append(tuple(max(0 if j == 0 else -9, .5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3)) for j in (0, 1)))
    return o + [pts[-1]]
def tubo(pts, r, m, par=None, cyc=False):
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 8; c.resolution_u = 16; c.use_fill_caps = True
    s = c.splines.new('BEZIER'); s.bezier_points.add(len(pts) - 1)
    for b, p in zip(s.bezier_points, pts): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
    return obj('tubo', c, m, par)
def texto(t, size, m, loc, rot=(90, 0, 0), ext=0, bev=0, par=None, font=None, al='CENTER'):
    c = bpy.data.curves.new('txt', 'FONT'); c.body = t; c.size = size; c.extrude = ext; c.bevel_depth = bev; c.bevel_resolution = 3; c.align_x = al; c.align_y = 'CENTER'; c.space_line = .82
    if font: c.font = bpy.data.fonts.load(font)
    o = obj('txt', c, m, par); o.location = loc; o.rotation_euler = [radians(a) for a in rot]; return o

# botella con pared de vidrio y líquido
def botella(perf, m, liq, nivel, loc, par=None):
    e = suave(perf); lathe('vid', [(0, e[0][1])] + e + [(max(0, r - .0025), z) for r, z in e[::-1] if z > .004] + [(0, .004)], m, loc, par)
    if liq:
        q = [(r + .0002, z) for r, z in e if .0005 < z < nivel and r > .004]
        lathe('liq', [(0, .0006)] + q + [(q[-1][0], nivel), (0, nivel)], liq, loc, par)
def etiqueta(r, z0, z1, m, loc, par=None): lathe('etq', [(r, z0), (r + .0006, z0), (r + .0006, z1), (r, z1)], m, loc, par)
def tapa(r, z0, z1, m, loc, par=None): lathe('tapa', [(0, z0), (r, z0), (r, z1 - .003), (r - .003, z1), (0, z1)], m, loc, par, a=30)
def fruta(r, m, loc, esc=1, tallo=True, lob=.05, par=None):
    p = [(max(0, r * sin(t) * (1 if t < 2.6 else 1)), r * esc * (1 - cos(t)) - (.16 * r * math.exp(-((pi - t) / .32) ** 2))) for t in [pi * k / 32 for k in range(33)]]
    o = lathe('fruta', p, m, loc, par, lob=lob, a=180); o.rotation_euler = (random.uniform(-.12, .12), random.uniform(-.12, .12), random.random() * 6)
    if tallo:
        top = r * esc * 2 - .13 * r; v = [(0, 0, top + .003)]; f = []
        for k in range(5):
            a = 2 * pi * k / 5; i = len(v)
            v += [(.18 * r * cos(a - .5), .18 * r * sin(a - .5), top + .004), (.42 * r * cos(a - .2), .42 * r * sin(a - .2), top + .008), (.75 * r * cos(a), .75 * r * sin(a), top - .002), (.42 * r * cos(a + .2), .42 * r * sin(a + .2), top + .008), (.18 * r * cos(a + .5), .18 * r * sin(a + .5), top + .004)]
            f.append((0, i, i + 1, i + 2, i + 3, i + 4))
        me = bpy.data.meshes.new('cal'); me.from_pydata(v, [], f); c = obj('cal', me, HOJA, par); c.location = loc; c.rotation_euler = o.rotation_euler; s = c.modifiers.new('s', 'SOLIDIFY'); s.thickness = .0015
        t = lathe('tallo', [(0, top), (.0025, top), (.002, top + .016), (0, top + .016)], HOJA, loc, par); t.rotation_euler = o.rotation_euler

# ---------- nevera ----------
W, H, Z0 = .74, 1.50, .045; ZC = Z0 + H / 2; F = .36   # F: profundidad del panel de video
loft('cuerpo', W, H, .10, .06, [(0, .58)] + [(i, y) for i, y in arc(0, .014, .014, 0)] + [(.034, 0)], ROJO, z=ZC, caps=(True, False))
loft('marco', W, H, .10, .06, [(.034, 0), (.040, .001), (.046, .008), (.050, F - .02)] + arc(.050, F - .02, .068, F), BLANCO, z=ZC, caps=(False, True))
for x in (-.27, .27): lathe('pata', [(0, 0), (.026, 0), (.026, .02), (.016, .03), (.016, .06), (0, .06)], NEGRO, (x, .06, 0)); lathe('pata', [(0, 0), (.026, 0), (.026, .06), (0, .06)], NEGRO, (x, .5, 0))
# panel del fondo: hueco transparente para la cámara, blanco para el resto de rayos
PZ0, PZ1 = .60, 1.455
pan = mat('panel', (.84, .87, .88), .35)
if not A.panel:
    n = pan.node_tree.nodes; l = pan.node_tree.links; lp = n.new('ShaderNodeLightPath'); ho = n.new('ShaderNodeHoldout'); mx = n.new('ShaderNodeMixShader')
    l.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); l.new(n['Principled BSDF'].outputs[0], mx.inputs[1]); l.new(ho.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], n['Material Output'].inputs['Surface'])
loft('panel', .592, PZ1 - PZ0, .045, .012, [(0, F - .002), (0, F - .004)], pan, z=(PZ0 + PZ1) / 2)
loft('bisel', .604, PZ1 - PZ0 + .012, .05, .016, [(0, F), (0, F - .007), (.002, F - .009), (.006, F - .009), (.007, F - .003)], CROMO, z=(PZ0 + PZ1) / 2, caps=(False, False))
# luz interior
box('plafon', -.17, .17, .09, .20, 1.468, 1.492, BLANCO, .006)
on = min(1, A.ang / 14)
if on:
    box('difusor', -.155, .155, .10, .19, 1.462, 1.469, mat('led', (1, .97, .92), emit=9 * on), .002)
    def area(name, loc, sx, sy, power, c, rot):
        d = bpy.data.lights.new(name, 'AREA'); d.shape = 'RECTANGLE'; d.size = sx; d.size_y = sy; d.energy = power; d.color = c
        o = bpy.data.objects.new(name, d); col.objects.link(o); o.location = loc; o.rotation_euler = [radians(a) for a in rot]; o.visible_camera = o.visible_transmission = o.visible_glossy = False; return o
    area('L1', (0, .14, 1.455), .32, .10, 4.4 * on, (1, .96, .90), (14, 0, 0))
    area('L2', (0, .05, .575), .5, .04, 1.5 * on, (1, .97, .92), (15, 0, 0))
    area('L3', (0, .03, 1.44), .5, .05, 3.6 * on, (1, .97, .93), (28, 0, 0))      # rellena la comida por delante
    area('L4', (0, .035, .375), .5, .04, 1.6 * on, (1, .97, .92), (15, 0, 0))   # cajón de abajo
    area('L5', (0, -.02, .95), .5, 1.1, 6 * on, (1, .96, .90), (-78, 0, 0))     # luz que sale a la cocina
# balda de vidrio y cajones
BZ = .585
box('balda', -.318, .318, .015, F - .012, BZ - .007, BZ, VIDRIO, .002); box('canto', -.320, .320, .006, .016, BZ - .012, BZ + .004, CROMO, .003)
box('balda2', -.318, .318, .03, F - .012, .385 - .007, .385, VIDRIO, .002)
for s in (-1, 1):
    x = s * .158
    for zz, hh in ((.475, .165), (.235, .25)):
        loft('cajon', .306, hh, .014, .028, [(.004, .25), (0, .03), (0, .024), (.003, .020), (.010, .019)], ACRIL, x=x, z=zz, caps=(False, True))
        loft('asa', .15, .022, .011, .011, [(0, .019), (0, .010), (.003, .006)], BLANCO, x=x, z=zz + hh / 2 - .03)
def monton(m, r, x0, x1, z, n, esc=1):
    for k in range(n): fruta(r * random.uniform(.92, 1.06), m, (x0 + (x1 - x0) * k / max(1, n - 1), .10 + .05 * (k % 2), z), esc, False, 0)
monton(NARANJA, .038, -.27, -.05, .395, 4); monton(LIMON, .031, .05, .27, .395, 5, 1.1)
for k in range(7):
    o = lathe('zan', suave([(0, 0), (.006, .01), (.013, .09), (.018, .17), (.012, .185), (0, .187)]), ZANA, (-.285 + .010 * (k % 3), .065 + .03 * (k % 2), .137 + .024 * k), a=180); o.rotation_euler = (0, radians(90) + random.uniform(-.07, .07), random.uniform(-.12, .12)); o.scale = (1.25, 1.25, 1.3)
for k in range(5): fruta(.044, PIMI, (.055 + .052 * k, .12 + .03 * (k % 2), .125 + .03 * (k % 2)), 1.1, True, .12)
monton(TOM, .036, .06, .26, .20, 4)
# comida en la balda
fy = .15
P = (-.262, fy, BZ); botella([(.030, 0), (.036, .004), (.037, .03), (.037, .12), (.030, .155), (.018, .185), (.0165, .205), (.020, .215), (.020, .225)], VIDRIO, LECHE, .19, P); tapa(.0215, .218, .235, mat('tapaAzul', (.03, .12, .36), .35), P)
P = (-.160, fy - .03, BZ); botella([(.032, 0), (.038, .005), (.039, .03), (.039, .075), (.034, .088), (.033, .096)], VIDRIO, MERM, .082, P); tapa(.036, .088, .106, LATON, P); etiqueta(.0394, .022, .064, PAPEL, P); texto('Fresa', .022, MERM, (P[0], P[1] - .0405, BZ + .043), font=A.mano)
loft('huevera', .215, .046, .010, .014, [(0, fy + .05), (.002, fy - .055), (.006, fy - .06)], PULPA, x=.0, z=BZ + .023, caps=(True, True))
for k in range(4):
    for j in range(2): o = lathe('huevo', [(.0225 * sin(t) * (1 - .13 * -cos(t)), .029 * (1 - cos(t))) for t in [pi * q / 24 for q in range(25)]], HUEVO, (-.078 + .052 * k, fy - .03 + .05 * j, BZ + .026), a=180); o.rotation_euler = (random.uniform(-.1, .1), random.uniform(-.1, .1), 0)
fruta(.036, TOM, (.158, fy - .035, BZ), .84); fruta(.034, TOM, (.196, fy + .045, BZ), .86)
P = (.262, fy, BZ); botella([(.032, 0), (.037, .004), (.0375, .03), (.0375, .15), (.030, .185), (.0145, .215), (.0135, .265), (.0155, .27), (.0155, .28)], VERDE, None, 0, P); lathe('vino', [(0, .006), (.034, .006), (.034, .14), (0, .14)], mat('vino', (.03, .06, .01), .1), P); tapa(.0165, .235, .285, LATON, P); etiqueta(.0378, .05, .125, PAPEL, P)

# ---------- puerta ----------
hx, hy = -W / 2 + .012, -.012
D = bpy.data.objects.new('puerta', None); col.objects.link(D); D.location = (hx, hy, 0); D.rotation_euler = (0, 0, -radians(A.ang))
ox, oy = -hx, -hy
Y = lambda y: y + oy
bulge = [(.05, -.0835), (.09, -.0875), (.15, -.0915), (.22, -.094), (.30, -.095)]
loft('pfuera', W, H, .10, .06, [(.012, -.008), (.003, -.010), (0, -.014), (0, -.046)] + arc(0, -.046, .034, -.081, 10) + bulge, ROJO, x=ox, y=oy, z=ZC, par=D)
loft('goma', W, H, .10, .06, [(.012, -.008), (.013, -.002), (.032, -.002), (.034, -.008)], GOMA, x=ox, y=oy, z=ZC, caps=(False, False), par=D)
loft('pdentro', W, H, .10, .06, [(.012, -.0085), (.050, -.0085), (.054, .010), (.060, .016), (.082, .016), (.090, .010), (.094, -.018), (.105, -.026)], BLANCO, x=ox, y=oy, z=ZC, par=D)
bx0, bx1 = ox - .262, ox + .262
for i, bz in enumerate((.19, .62, 1.05)):
    box('estante', bx0, bx1, Y(-.024), Y(.082), bz, bz + .012, BLANCO, .004, D)
    box('frente', bx0, bx1, Y(.076), Y(.081), bz + .008, bz + .10, ACRIL, .002, D); box('borde', bx0, bx1, Y(.073), Y(.084), bz + .096, bz + .106, BLANCO, .003, D)
    for x in (bx0, bx1 - .008): box('lat', x, x + .008, Y(-.024), Y(.080), bz, bz + .10, BLANCO, .003, D)
def pb(x, z, *a): botella(*a, (ox + x, Y(.030), z + .0125), D)
def pt(x, z, r, a, b, m): tapa(r, a, b, m, (ox + x, Y(.030), z + .0125), D)
def pe(x, z, r, a, b, m): etiqueta(r, a, b, m, (ox + x, Y(.030), z + .0125), D)
alta = [(.030, 0), (.035, .004), (.0355, .04), (.0355, .16), (.026, .20), (.0145, .235), (.0145, .27)]
exp = [(.022, 0), (.029, .004), (.030, .05), (.029, .13), (.020, .155), (.016, .165)]
tarro = [(.030, 0), (.036, .005), (.037, .03), (.037, .08), (.032, .092), (.031, .10)]
pb(-.20, .19, alta, VIDRIO, ZUMO, .20); pt(-.20, .19, .0165, .262, .285, BLANCO); pb(-.115, .19, alta, VERDE, None, 0); pt(-.115, .19, .0165, .262, .285, NEGRO); pe(-.115, .19, .0358, .05, .13, PAPEL)
pb(.0, .19, alta, VIDRIO, LECHE, .19); pt(.0, .19, .0165, .262, .285, LATON); pb(.13, .19, tarro, VIDRIO, MOST, .08); pt(.13, .19, .034, .094, .112, NEGRO)
for x, m, c in ((-.19, KETCH, BLANCO), (-.11, MOST, KETCH), (.16, LECHE, LOZA2)):
    lathe('exp', [(0, 0)] + suave(exp) + [(0, .165)], m, (ox + x, Y(.030), .6325), D); lathe('boq', [(.018, .16), (.018, .172), (.006, .20), (.004, .212), (0, .212)], c, (ox + x, Y(.030), .6325), D); pe(x, .62, .0302, .05, .10, PAPEL)
pb(.03, .62, tarro, VIDRIO, MERM, .08); pt(.03, .62, .034, .094, .112, LATON); pe(.03, .62, .0373, .025, .065, PAPEL)
pb(-.18, 1.05, tarro, VIDRIO, HOJA, .075); pt(-.18, 1.05, .034, .094, .112, LATON); pb(-.08, 1.05, tarro, VIDRIO, ZUMO, .08); pt(-.08, 1.05, .034, .094, .112, BLANCO); pe(-.08, 1.05, .0373, .025, .065, PAPEL)
box('mant', ox + .03, ox + .19, Y(-.01), Y(.055), 1.063, 1.115, mat('mantequilla', (.85, .68, .28), .4), .006, D)
# tirador cromado
tx = ox + .292
tubo([(tx, Y(-.080), .74), (tx, Y(-.122), .775), (tx, Y(-.130), .91), (tx, Y(-.122), 1.045), (tx, Y(-.080), 1.08)], .0125, CROMO, D)
for z in (.738, 1.082): loft('placa', .040, .062, .018, .018, [(0, -.070), (0, -.086), (.004, -.090)], CROMO, x=tx, y=oy, z=z, par=D)
# imanes
def plast(i): return mat('iman%d' % i, [(.85, .50, .02), (.80, .80, .78), (.03, .42, .36), (.75, .16, .30), (.06, .24, .62)][i % 5], .28, coat=.4)
PL = [plast(i) for i in range(5)]
for pal, z, xs, k0 in (('Video', 1.325, (-.150, -.074, -.004, .073, .148), 0), ('Nevera', 1.170, (-.192, -.106, -.028, .048, .116, .186), 2)):
    for i, (l, x) in enumerate(zip(pal, xs)):
        texto(l, .150, PL[(i + k0) % 5], (ox + x, Y(-.0985), z + (.006 if i % 2 else -.004)), (90, [-7, 5, -3, 8, -5, 4][i], 0), .005, .0022, D, A.fuente)
# nota con curvatura de papel
nx, nz, nw, nh = ox - .085, .80, .30, .20
N = 24; v = []; f = []
for j in range(N + 1):
    for i in range(N + 1):
        u, w_ = i / N - .5, j / N - .5; v.append((u * nw, -.004 - .006 * max(0, .12 - w_) ** 1.4 * (1 + .8 * u), w_ * nh))
for j in range(N):
    for i in range(N): a = j * (N + 1) + i; f.append((a, a + 1, a + N + 2, a + N + 1))
me = bpy.data.meshes.new('nota'); me.from_pydata(v, [], f); me.shade_smooth(); nota = obj('nota', me, PAPEL, D); nota.location = (nx, Y(-.0935), nz); nota.rotation_euler = (0, radians(3), 0)
t = texto('Abre la puerta\ny se encenderán\nla luz y tu cámara', .058, TINTA, (0, -.0115, -.016), par=nota, font=A.mano)
o = lathe('imanr', [(0, 0), (.016, 0), (.017, .004), (.014, .009), (0, .011)], PL[0], (0, -.004, .082), nota); o.rotation_euler = (radians(90), 0, 0)

# ---------- cocina ----------
m = mat('azulejo', rough=.12, coat=.5); n = m.node_tree.nodes; l = m.node_tree.links
tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (radians(90), 0, 0); br = n.new('ShaderNodeTexBrick'); br.offset = 0
for k, q in {'Scale': 1, 'Brick Width': .125, 'Row Height': .125, 'Mortar Size': .0028, 'Mortar Smooth': .25, 'Bias': 0}.items(): br.inputs[k].default_value = q
br.inputs['Color1'].default_value = (.016, .085, .098, 1); br.inputs['Color2'].default_value = (.040, .155, .165, 1); br.inputs['Mortar'].default_value = (.30, .30, .27, 1)
no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 9; bu = n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .35; bu.inputs['Distance'].default_value = .006
b2 = n.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = .8; b2.inputs['Distance'].default_value = .002; b2.invert = True
l.new(tc.outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], br.inputs['Vector']); l.new(br.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
l.new(tc.outputs['Object'], no.inputs['Vector']); l.new(no.outputs[0], bu.inputs['Height']); l.new(br.outputs['Fac'], b2.inputs['Height']); l.new(bu.outputs[0], b2.inputs['Normal']); l.new(b2.outputs[0], n['Principled BSDF'].inputs['Normal'])
box('pared', -4, 4, .62, .7, 0, 3.2, m, 0)
sue = wood('suelo', [(.3, (.10, .050, .022)), (.52, (.20, .108, .050)), (.72, (.28, .165, .082))], 0, .32); n = sue.node_tree.nodes; l = sue.node_tree.links
br = n.new('ShaderNodeTexBrick'); tc = n.new('ShaderNodeTexCoord')
for k, q in {'Scale': 1, 'Brick Width': 1.3, 'Row Height': .14, 'Mortar Size': .0016, 'Bias': 0}.items(): br.inputs[k].default_value = q
br.inputs['Color1'].default_value = (.7, .7, .7, 1); br.inputs['Color2'].default_value = (1.15, 1.1, 1.05, 1); br.inputs['Mortar'].default_value = (.05, .04, .03, 1); l.new(tc.outputs['Object'], br.inputs['Vector'])
mu = n.new('ShaderNodeMixRGB'); mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; src = n['Principled BSDF'].inputs['Base Color'].links[0].from_socket
l.new(src, mu.inputs[1]); l.new(br.outputs['Color'], mu.inputs[2]); l.new(mu.outputs[0], n['Principled BSDF'].inputs['Base Color'])
box('suelo', -4, 4, -6, .7, -.05, 0, sue, 0)
for s in (-1, 1):
    a, b = sorted((s * .415, s * 2.7)); box('mueble', a, b, .06, .62, .10, .86, MUEBLE, .002); box('zocalo', a, b, .12, .62, 0, .10, NEGRO, 0); box('encimera', a, b, .015, .62, .86, .90, ROBLE, .005)
    for k in range(4):
        x = s * (.415 + .56 * k + .28); loft('frente', .548, .15, .003, .003, [(0, .06), (0, .042), (.002, .040)], MUEBLE, x=x, z=.775)
        loft('puertaM', .548, .575, .003, .003, [(0, .06), (0, .042), (.002, .040), (.058, .040), (.060, .049)], MUEBLE, x=x, z=.405)
        for px, pz in ((x, .775), (x - s * .23, .62)): q = lathe('pomo', suave([(.006, 0), (.006, .010), (.014, .018), (.013, .026), (0, .029)]), LATON, (px, .040, pz)); q.rotation_euler = (radians(90), 0, 0)
# objetos de la encimera
q = box('tabla', -.12, .12, -.010, .010, 0, .36, wood('nogal', [(.3, (.06, .025, .012)), (.55, (.15, .068, .032)), (.75, (.24, .125, .062))], 2), .006); q.location = (.80, .52, .902); q.rotation_euler = (radians(-13), 0, 0)
P = (1.10, .34, .90); lathe('bol', suave([(0, .004), (.045, .003), (.05, .012), (.105, .06), (.128, .105), (.123, .105), (.10, .064), (.045, .018), (0, .014)]), LOZA, P)
for dx, dy, dz in ((-.05, -.03, .045), (.045, -.035, .045), (0, .045, .045), (.0, -.01, .098)): fruta(.036, LIMON, (P[0] + dx, P[1] + dy, P[2] + dz), 1.12, False, 0)
P = (.60, .42, .90); lathe('jarro', suave([(0, .002), (.05, .002), (.055, .01), (.056, .14), (.057, .15), (.052, .15), (.051, .02), (0, .012)]), LOZA2, P)
for k in range(5):
    a = k * 1.3; q = lathe('cuchara', [(0, 0), (.005, 0), (.006, .24)] + suave([(.006, .24), (.022, .28), (.023, .31), (.012, .335), (0, .338)]), ROBLE, (P[0] + .02 * cos(a), P[1] + .02 * sin(a), P[2] + .015), a=180); q.scale = (1, .45, 1); q.rotation_euler = (radians(-9 * sin(a)), radians(11 * cos(a)), a * .3)
for i, x in enumerate((-.62, -.80, -.99)):
    h = .20 - .035 * i; P = (x, .45, .90); lathe('bote', [(0, 0), (.062, 0), (.065, .004), (.065, h - .004), (.060, h), (0, h)], LOZA, P); lathe('tapaB', [(0, h), (.063, h), (.063, h + .016), (.060, h + .019), (0, h + .019)], ROBLE, P)
P = (-1.32, .36, .90); lathe('maceta', suave([(0, 0), (.06, 0), (.065, .01), (.085, .13), (.088, .135), (.08, .135), (.078, .115), (0, .11)]), mat('barro', (.42, .16, .08), .8, bump=(60, .3, .002)), P)
hv = [(0, 0, 0), (.022, .03, .012), (.028, .07, .018), (.018, .115, .008), (0, .15, -.012), (-.018, .115, .008), (-.028, .07, .018), (-.022, .03, .012)]
for k in range(70):
    me = bpy.data.meshes.new('h'); me.from_pydata([(x, y, z) for x, y, z in hv] + [(0, .075, .004)], [], [(8, i, (i + 1) % 8) for i in range(8)]); me.shade_smooth(); q = obj('h', me, HOJA)
    a = random.random() * 6.3; e = random.uniform(.15, 1.3); r = random.uniform(.0, .10); q.location = (P[0] + r * cos(a) * 1.1, P[1] + r * sin(a), P[2] + .13 + random.uniform(0, .22) * (1.2 - r * 6)); q.rotation_euler = (e, 0, a - pi / 2); q.scale = [random.uniform(.7, 1.15)] * 3
for s in (-1, 1):
    box('repisa', *sorted((s * .52, s * 1.75)), .42, .62, 1.40, 1.432, ROBLE, .003)
    for k in range(3):
        for j in range(3 - k): lathe('cuenco', suave([(0, .002), (.03, .002), (.034, .008), (.065, .04), (.07, .055), (.066, .055), (.03, .012), (0, .01)]), (LOZA, LOZA2, LOZA)[k], (s * (.68 + .19 * k), .51, 1.432 + .021 * j))

# ---------- luz ----------
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.32, .40, .52, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .20
VEN = mat('ventana', (.80, .90, 1), emit=6.5)
for i in range(2):
    for j in range(3):
        x0 = -3.6 + i * .62; z0 = .75 + j * .62; box('cristal', x0, x0 + .57, -3.4, -3.39, z0, z0 + .57, VEN, 0)
# ventana detrás de quien mira: se refleja en el esmalte de la puerta
for i in range(2):
    for j in range(3):
        x0 = -1.75 + i * .66; z0 = 1.25 + j * .62; box('cristal', x0, x0 + .60, -5.2, -5.19, z0, z0 + .57, VEN, 0)
def luz(loc, to, sz, p, c):
    d = bpy.data.lights.new('l', 'AREA'); d.size = sz; d.energy = p; d.color = c; o = bpy.data.objects.new('l', d); col.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
luz((-2.2, -2.8, 2.9), (0, 0, .8), 1.3, 62, (.86, .93, 1)); luz((2.2, -1.2, 2.7), (.6, .4, .9), .35, 30, (1, .72, .45))
c = bpy.data.cameras.new('c'); C = bpy.data.objects.new('c', c); col.objects.link(C); S.camera = C
DIST, VH, ASP, TOP = 3.6, 1.95, 1.75, 1.715
C.location = (0, -DIST - .08, .95); C.rotation_euler = (radians(90), 0, 0); c.sensor_width = 36; c.lens = 36 * DIST / (VH * ASP); c.shift_y = (TOP - VH / 2 - .95) / (VH * ASP)
r = S.render; r.engine = 'CYCLES'; r.resolution_x = A.w; r.resolution_y = round(A.w / ASP); r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = A.out
y = S.cycles; y.samples = A.spp; y.use_denoising = True; y.adaptive_threshold = .02; y.max_bounces = 10; y.transmission_bounces = 8; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 4; y.film_transparent_glass = False
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .55
if A.nota or A.sin_nota:   # solo el recuadro de la nota: repetido, o con la puerta limpia
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update(); q = [wc(S, C, nota.matrix_world @ v.co) for v in nota.data.vertices]
    for o in (nota, *nota.children): o.hide_render = A.sin_nota
    r.use_border = True; r.border_min_x = min(v.x for v in q) - .012; r.border_max_x = max(v.x for v in q) + .012; r.border_min_y = min(v.y for v in q) - .022; r.border_max_y = max(v.y for v in q) + .02
bpy.ops.render.render(write_still=True)
