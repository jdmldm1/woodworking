"""King farmhouse bed in 3/4" red oak, made to match the nightstands and dresser. For a 76 x 80 in mattress.
Run: python bed.py [output folder] [--check]"""
import sys, tempfile, os, math, re
from wplib import *
args = [a for a in sys.argv[1:] if not a.startswith('--')]
OUT = args[0] if args else os.path.join(HERE, '..', 'farmhouse-king-bed'); TITLE = 'Farmhouse King Bed'
os.makedirs(OUT, exist_ok=True); tmp = tempfile.mkdtemp()
BW, BL, T = 5.5, 96, .75      # your oak boards: width, length, thickness
MW, ML = 76, 80               # mattress; the frame leaves 1/2" all round
# x runs left to right, the foot of the bed is negative y, z is up from the floor
XI = 38; XO = 41.5; YI = ML/2+.5; YO = YI+3       # posts: inside and outside faces
ZH, ZF = 52.5, 30             # corner post heights, head and foot, before their 3/4" caps
TH, TF = 49.25, 26.75         # top of the top cross rail; its cap goes on this, between the posts
RB, RH = 8.5, 5.25            # side rail: bottom, height
SLT = RB+RH-2                 # top of the slats, 2" below the top of the rail
XB = MW/2+.5; XC = XB+.75     # side rail: inside face, center line
BOLTZ = (RB+1.125, RB+4.125); BRW = 1.625; PW = 24; HH, HF = 19.25, 14.75     # X openings: width, heights at head and foot
def brace(H):
    a = .6
    for _ in range(80): a = math.atan((H-BRW/math.cos(a))/PW)
    return a, BRW/math.cos(a), PW/math.cos(a)+BRW*math.tan(a)
AH, EH, LH = brace(HH); AF, EF, LF = brace(HF); assert LH < 31.4 and LF < 28.25
def S(nm, L, W, t, qty, mat, src, note='', **k): return dict(name=nm, dim=(L, W, t), qty=qty, mat=mat, src=src, note=note, **k)
oak = lambda nm, L, W, q, note='', **k: S(nm, L, W, T, q, 'black', '3/4 oak', note, **k)
fin = lambda *d: dict(env=d, fin=d)
stock = {
 'A': oak('Head post layer', 53.5, 3.625, 8, 'Glue in fours. Each stack makes 1 post, 3 x 3 1/2 x 52 1/2"', n=2, **fin(ZH, 3.5, 3)), 'B': oak('Foot post layer', 31, 3.625, 8, 'Glue in fours. Each stack makes 1 post, 3 x 3 1/2 x 30"', n=2, **fin(ZF, 3.5, 3)),
 'C': oak('Side rail layer', 82, BW, 4, 'Glue in pairs. Trim to 1 1/2 x 5 1/4 x 81"', n=2, **fin(2*YI, RH, 1.5)), 'D': oak('Rail cap layer', 77, 2.625, 4, 'Glue in pairs. Trim to 1 1/4 x 2 1/2 x 76"', n=2, **fin(76, 2.5, 1.25)),
 'E': oak('Cross rail', 76, 3.5, 5, '3 for the head, 2 for the foot'), 'F': oak('Head upright', HH, 2, 2), 'G': oak('Foot upright', HF, 2, 2),
 'H': oak('Head X brace', 31.5, BRW, 6, 'Cut long, trimmed to fit', env=(PW, HH, T)), 'J': oak('Foot X brace', 28.375, BRW, 6, 'Cut long, trimmed to fit', env=(PW, HF, T)),
 'K': S('Slat ledge', 81, 1.5, 1.5, 2, 'black', '2x4', 'Rip two from one 2x4'),
 'L': S('Head panel', 76.625, 21.25, .5, 1, 'black', '1/2 ply'), 'M': S('Foot panel', 76.625, 16.75, .5, 1, 'black', '1/2 ply'),
 'N': S('Slat', 76.75, 3.5, 1.5, 14, 'lumber', '2x4'), 'P': S('Center beam', 80.75, 3.5, 1.5, 1, 'lumber', '2x4', 'Stands on edge'), 'Q': S('Beam leg', SLT-5, 3.5, 1.5, 4, 'lumber', '2x4', 'Stands under the beam'), 'R': S('Leg side', SLT-1.5, 3.5, 1.5, 4, 'lumber', '2x4', 'Ties the leg to the beam'),
 'S': oak('Post cap', 4.5, 4, 4, 'One on each corner post')}
P = []
def put(s, o, z, x): return s.moved(cq.Location(cq.Plane(origin=o, xDir=x, normal=z)))
def add(k, s, step, ex=(0,0,0), tag='', mat=None): P.append(Part(k, s, step, mat or stock[k]['mat'], ex, tag))
def rod(a, b, d): v = cq.Vector(*b)-cq.Vector(*a); return cq.Solid.makeCylinder(d/2, v.Length, cq.Vector(*a), v)
X, Y, Z = (1,0,0), (0,1,0), (0,0,1); neg = lambda v: tuple(-c for c in v)
def rail(ys, up=False):       # cross rail, pocket holes on the +z face; up: four more, pointing up into the cap
    b = box(-38, 38, 0, 3.5, 0, T)
    for s in (-1, 1):
        for y in ys: b = b.cut(rod((s*37.45, y, .5224), (s*35.4, y, 1.0717), .375)).cut(rod((s*38.1, y, .3482), (s*37.3, y, .5626), 5/32))
    for x in (-32, -11, 11, 32) if up else (): b = b.cut(rod((x, 2.95, .5224), (x, .9, 1.0717), .375)).cut(rod((x, 3.6, .3482), (x, 2.8, .5626), 5/32))
    return b.Solids()[0]
def post(sx, sy):             # sy 1: head, -1: foot. Drawn as the right head post, then mirrored
    h, z0, z1 = (ZH, 25.5, 46.75) if sy > 0 else (ZF, 7.5, 24.25)
    b = box(XI, XO, YI, YO, 0, h)
    b = cut(b, cq.Workplane('XZ').polyline([(XI, 4.5), (XI+.75, 0), (XI+.75, -1), (XI-1, -1), (XI-1, 4.5)]).close().extrude(-60).val(), prism_x([(YI, 4.5), (YI+.75, 0), (YI+.75, -1), (YI-1, -1), (YI-1, 4.5)], 30, 50))
    b = cq.Workplane(obj=b).edges(cq.selectors.NearestToPointSelector((XO, YO, h/2))).chamfer(.125).val()
    gy = YI+1.5 if sy > 0 else YI+1            # panel groove; the panel sits behind the X braces, which face the foot at both ends
    b = cut(b, box(XI-1, XI+.375, gy, gy+.5, z0, z1), *[cyl((XC, YI-1, z), 13/64, 6, Y) for z in BOLTZ], *[cyl((XC, YO-.5, z), .5, 1, Y) for z in BOLTZ])
    if sx < 0: b = b.mirror('YZ')
    if sy < 0: b = b.mirror('XZ')
    return b
def cap(y): return cq.Workplane('XY').box(76, 2.5, 1.25, centered=(True, True, False)).faces('>Z').edges('|X').chamfer(.125).val().translate(cq.Vector(0, y, 0))
def end(sy):
    y0 = YI if sy > 0 else -YO; h = TH if sy > 0 else TF; st = (1, 2, 3, 4) if sy > 0 else (5,)*4; e = 26*sy; f = y0+.75; tg = 'head' if sy > 0 else 'foot'
    ps, kb, ku, H, z0, EN = ('L', 'H', 'F', HH, 26.5, EH) if sy > 0 else ('M', 'J', 'G', HF, 8.5, EF)
    if sy > 0: add('E', put(rail((.75, 2.75)), (0, f, RB), Y, neg(X)), st[2], (0, e, 0), tg)
    add('E', put(rail((.75, 1.9)), (0, f, z0-3.5), Y, neg(X)), st[0], (0, e, 0), tg); add('E', put(rail((1.6, 2.75), True), (0, f, h-3.5), Y, neg(X)), st[0], (0, e, 0), tg)
    add(ps, box(-38.3125, 38.3125, f+T, f+T+.5, z0-1, z0+H+1), st[0], (0, e+(12 if sy > 0 else 9), 0), tg)
    for s in (-1, 1): add(ku, box(*sorted((s*12, s*14)), f, f+T, z0, z0+H), st[0], (0, e, 0), tg)
    for c in (-26, 0, 26):
        q = lambda m, a, b: cq.Workplane('XZ').polyline([(c-m*12, z0), (c+m*12, z0+H-EN), (c+m*12, z0+H), (c-m*12, z0+EN)]).close().extrude(-(b-a)).translate((0, a, 0)).val()
        add(kb, cut(q(1, f, f+T), q(-1, f, f+T/2)), st[1], (0, e-7, 0), tg); add(kb, cut(q(-1, f, f+T), q(1, f+T/2, f+T)), st[1], (0, e-11, 0), tg)
    for s in (-1, 1): add('A' if sy > 0 else 'B', post(s, sy), st[2], (s*10, e, 0), tg)
    add('D', cap(y0+1.5).translate(cq.Vector(0, 0, h)), st[3], (0, e, 9), tg)
    for s in (-1, 1): add('S', cq.Workplane('XY').box(4.5, 4, .75, centered=(True, True, False)).faces('>Z').edges().chamfer(.25).val().translate(cq.Vector(s*(XI+XO)/2, y0+1.5, ZH if sy > 0 else ZF)), st[3], (s*10, e, 8), tg)
end(1); end(-1)
for s in (-1, 1):
    r = box(*sorted((s*XB, s*(XB+1.5))), -YI, YI, RB, RB+RH); l = box(*sorted((s*XB, s*(XB-1.5))), -YI, YI, SLT-3, SLT-1.5)
    for sy in (-1, 1):
        for z in BOLTZ:
            nh = cyl((s*(XB-1.75), sy*(YI-3), z), 5/16, 3, (s, 0, 0)); r = cut(r, cyl((s*XC, sy*(YI+.1), z), 7/32, 3.85, (0, -sy, 0)), nh); l = cut(l, nh)
    add('C', r, 6, (s*18, 0, 0)); add('K', l, 6, (s*11, 0, 0))
    for sy in (-1, 1):
        for z in BOLTZ:       # 3/8 x 6" bolt, washer and barrel nut
            yh = sy*(YO-.5); d = (0, -sy, 0)
            hx = cq.Workplane(cq.Plane((s*XC, yh+sy*.0625, z), (1, 0, 0), (0, sy, 0))).polygon(6, .65).extrude(.235).val()
            nut = cyl((s*(XC-.5), sy*(YI-3), z), 5/16, 1, (s, 0, 0))
            add('Bed bolt', fuse(hx, cyl((s*XC, yh, z), .40625, .0625, (0, sy, 0)), cyl((s*XC, yh+sy*.0625, z), 3/16, 6, d), nut), 9, (s*10, sy*44, 0), mat='metal')
zb = SLT-1.5
add('P', box(-.75, .75, -40.375, 40.375, zb-3.5, zb), 10, (0, 0, -6))
for i, y in enumerate((-36, -12, 12, 36)):
    sd = 1 if i % 2 else -1
    add('Q', box(-.75, .75, y-1.75, y+1.75, 0, zb-3.5), 10, (0, 0, -9)); add('R', box(*sorted((sd*.75, sd*2.25)), y-1.75, y+1.75, 0, zb), 10, (sd*5, 0, -9))
for i in range(14): add('N', box(-38.375, 38.375, -40.25+i*77/13, -36.75+i*77/13, zb, SLT), 11, (0, 0, 22))

# ---------- cut layouts ----------
H_ = lambda *k: ('H', list(k)); V_ = lambda *k: ('V', [(stock[a]['dim'][0], a) for a in k])
tr = lambda *k: sheet(('V', [(.375, None)] + list(k)), (BL, BW)); RB_ = lambda *k: sheet(('V', [(.375, None), (BL-.5, H_(*k))]), (BL, BW))
PS = (3.625, V_('A', 'B')); boards = [RB_(PS, (BRW, V_('H', 'H', 'H')))]*2 + [RB_(PS, (BRW, V_('J', 'J', 'J')))]*2 + [RB_(PS)]*4 + [tr((82, 'C'), (4, H_((4.5, 'S'))))]*4 + [tr((77, H_((2.625, 'D'), (2.625, 'D'))))]*2 + \
 [tr((76, H_((3.5, 'E'))), (HH, H_((2, 'F'), (2, 'F')))), tr((76, H_((3.5, 'E'))), (HF, H_((2, 'G'), (2, 'G'))))] + [tr((76, H_((3.5, 'E'))))]*3; NB = len(boards)
s12 = sheet(('V', [(76.625, H_((21.25, 'L'), (16.75, 'M')))]))
b2, _ = pack1d(stock, 'NPQR', 96, .5, 300); N2 = len(b2)+1; led = sheet(('V', [(.375, None), (81, H_((1.5, 'K'), (1.5, 'K')))]), (96, 3.5))
log = check(P, stock, [(96, .5, b2)], boards + [s12, led]); W = weight(P)
E_ = 1.6e6; P1 = 600; Sx = 1.5*RH**2/6; Ix = 1.5*RH**3/12     # two heavy people sitting mid-rail, rail treated as free to turn at its ends
print('BED', NB, 'oak boards', N2, '2x4s', b2, '\n', '\n '.join(log), '\n weight', W, 'head brace', round(math.degrees(AH), 1), round(LH, 2), 'foot brace', round(math.degrees(AF), 1), round(LF, 2))
print(f' side rail, {P1} lb at the middle: {P1*2*YI/4/Sx:.0f} psi, sags {P1*(2*YI)**3/48/E_/Ix:.2f} in;  one slat, 250 lb between rail and beam: {250*38/4/(3.5*1.5**2/6):.0f} psi;  beam, 600 lb between legs: {600*24/4/(1.5*3.5**2/6):.0f} psi')
bx = [p.bb() for p in P]; print(' overall', [round(max(b[2*i+1] for b in bx)-min(b[2*i] for b in bx), 3) for i in range(3)], 'slat gap', round(77/13-3.5, 2))
MAT = Part('Mattress', cq.Workplane('XY').box(MW, ML, 12, centered=(True, True, False)).edges().fillet(1.5).val().translate(cq.Vector(0, 0, SLT)), 0, 'cream')
for p in P: assert p.solid.intersect(MAT.solid).Volume() < 1e-6, ('mattress hits', p.key)
print(' mattress drops in clear')
if '--check' in sys.argv: sys.exit()

# ---------- viewer, CAD, renders, PDF ----------
STEPS = ['Build the headboard panel', 'Add the X braces', 'Fit the posts', 'Add the caps', 'Build the footboard', 'Make the side rails', 'Drill for the bed bolts', 'Paint it black', 'Bolt the bed together', 'Stand the center beam', 'Lay the slats']
viewer(TITLE, P, stock, STEPS, f'{OUT}/3d-viewer.html', {'Bed bolt': 'Bed bolt, 3/8" x 6", with washer and barrel nut'}); print(' CAD solids', cad(P, stock, f'{OUT}/farmhouse-king-bed'))
O = (0, 0, 0); ISO = (.75, -1.15, .6); full = [(p, COL[p.mat], O, 1) for p in P]
RAW = lambda p: COL['birch'] if p.key in 'LM' else COL['lumber'] if p.key == 'K' else COL['oak'] if p.mat == 'black' else COL[p.mat]
pill = [Part('x', cq.Workplane('XY').box(30, 17, 6).edges().fillet(2.5).val().translate(cq.Vector(s*18.5, 30, SLT+15)), 0, 'cream') for s in (-1, 1)]
_, sz = render(f'{tmp}/hero.png', full+[(q, '#f4f1ea', O, 1) for q in [MAT]+pill], (.8, -1.2, .55), (2200, 1700)); hero = fig(f'{tmp}/hero.png', sz, style='max-width:6.4in;margin:0 auto')
def stepimg(n, sel, new=None, view=ISO, w=2.2):
    new = new or (lambda p: p.step == n)
    _, s = render(f'{tmp}/s{n}.png', [(p, (RAW(p) if n < 8 else COL[p.mat]) if new(p) else COL['old'], O, 1) for p in P if sel(p)], view, (1300, 1000)); return fig(f'{tmp}/s{n}.png', s, style=f'max-width:{w}in;margin:0 auto')
hd = lambda n: (lambda p: p.step <= n and p.tag == 'head'); FV = (.35, -1.2, .35); yes = lambda p: True
JT = box(20, 60, -50, -27, 3, 18); jp = lambda c, ks: [(Part(p.key, s, 0, p.mat), RAW(p), O, 1) for p in P if p.key in ks for s in [p.solid.intersect(c)] if s.Volume() > 1e-6]
_, sj = render(f'{tmp}/s7.png', [(a, b, (0, 5 if a.key in 'CK' else -7 if a.key == 'Bed bolt' else 0, 0), d) for a, b, c, d in jp(JT, ('B', 'C', 'K', 'Bed bolt'))], (-.9, -.8, .5), (1300, 1000))
im = {1: stepimg(1, hd(1), view=(.35, 1.2, .35)), 2: stepimg(2, hd(2), view=FV), 3: stepimg(3, hd(3), view=FV), 4: stepimg(4, hd(4), view=FV), 5: stepimg(5, lambda p: p.step == 5, view=FV), 6: stepimg(6, lambda p: p.step == 6 and p.bb()[0] > 0, view=(-1, -.7, .5)),
 7: fig(f'{tmp}/s7.png', sj, style='max-width:2.2in;margin:0 auto'), 8: stepimg(8, lambda p: p.step < 7, yes), 9: stepimg(9, lambda p: p.step < 10, lambda p: p.step in (6, 9)), 10: stepimg(10, lambda p: p.step < 11, view=(.6, -1, 1)), 11: stepimg(11, yes, view=(.6, -1, 1))}
PICK = {'A': (1, 1, 0, .8), 'B': (1, .6, 0, .35), 'C': (1, 1, .5, .5), 'D': (0, .75, 0, .5), 'S': (2, -1.2, .5, 1), 'E': (2, .4, 0, .5), 'F': (0, .5, 0, .6), 'G': (1, .5, 0, .5), 'H': (0, .2, 0, .2), 'J': (0, .2, 0, .2), 'K': (0, 1, .3, .8), 'L': (0, .97, 0, .8), 'M': (0, .97, 0, .85), 'N': (3, .8, 0, .5), 'P': (0, 1, .5, .5), 'Q': (1, .5, 0, .3), 'R': (1, 1, .5, .2)}
mk = []
for k in stock:
    i, fx, fy, fz = PICK[k]; p = [p for p in P if p.key == k][i]; b = p.bb(); mk.append((b[0]+(b[1]-b[0])*fx+p.ex[0], b[2]+(b[3]-b[2])*fy+p.ex[1], b[4]+(b[5]-b[4])*fz+p.ex[2]))
pts, sz = render(f'{tmp}/ex.png', [(p, RAW(p), p.ex, 1) for p in P], (.75, -1.1, .75), (2300, 2000), marks=mk); exf = fig(f'{tmp}/ex.png', sz, callouts(pts, list(stock), 26), 'Exploded view, foot of the bed in front. Letters match the cut list. Shown unpainted.', style='max-width:7in;margin:0 auto')
only = lambda t, c=RAW: [(p, c(p), O, 1) for p in P if p.tag == t]
foot = drawing(tmp, 'foot', only('foot'), 'front', (-53, 56, -9, 41), [('h', -42, 42, 36.5), ('h', -XO, XO, -5), ('h', -12, 12, 1), ('v', 0, ZF+.75, -48), ('v', 0, 5, 45), ('v', 5, 8.5, 45), ('v', 8.5, 23.25, 45), ('v', 23.25, TF, 45), ('v', TF+1.25, ZF+.75, 45)], 'Footboard, seen from the foot of the bed.', ppi=16, fs=54)
head = drawing(tmp, 'head', only('head'), 'front', (-53, 56, -9, 63), [('h', -42, 42, 58.5), ('h', -XO, XO, -5), ('h', -38, 38, 3), ('v', 0, ZH+.75, -48), ('v', RB, RB+3.5, 45), ('v', 23, 26.5, 45), ('v', 26.5, 45.75, 45), ('v', 45.75, TH, 45), ('v', TH+1.25, ZH+.75, 45)], 'Headboard, seen from the foot of the bed.', ppi=16, fs=54)
sidev = drawing(tmp, 'side', [(p, RAW(p), O, 1) for p in P], 'side', (-55, 58, -9, 63), [('h', -44, 44, 58.5), ('h', -YI, YI, 18), ('h', -YO, YO, -5), ('v', 0, ZF+.75, -50), ('v', 0, RB, -5), ('v', RB, RB+RH, 47), ('v', 0, ZH+.75, 54)], 'Right side, foot of the bed at left.', ppi=16, fs=54)
topv = drawing(tmp, 'top', [(p, RAW(p), O, 1) for p in P if p.key not in 'DS'], 'top', (-53, 60, -51, 47), [('h', -XB, XB, 44.8-90), ('v', -YI, YI, -46), ('v', -40.25, -36.75, 44), ('v', -30.83, -28.41, 44)], 'From above, without the caps. The slats are evenly spaced.', ppi=16, fs=54)
jc = box(20, XC, -50, -28, 3, 17); joint = drawing(tmp, 'joint', jp(jc, ('B', 'C', 'K', 'Bed bolt')), 'side', (-49, -30, 3, 18.5), [('h', -YO, -YI, 16.3), ('h', -YI, -YI+3, 16.3), ('v', RB, BOLTZ[0], -33.2), ('v', BOLTZ[0], BOLTZ[1], -33.2), ('v', BOLTZ[1], RB+RH, -33.2)], 'Cut through the foot joint along the bolts. The head joint is the same.', ppi=44, fs=32)
lg = jp(box(38.01, 60, -50, -30, -1, 9), ('B',)); legd = drawing(tmp, 'legx', [(Part('B', a.solid.translate(cq.Vector(-XI, 0, 0)), 0, 'oak'), b, c, d) for a, b, c, d in lg], 'front', (-2.2, 6.4, -2.4, 9), [('h', 0, 3.5, 8), ('h', .75, 3.5, -1.3), ('v', 0, 4.5, 4.4)], 'A and B, foot of a right post.', ppi=40, fs=32)
xs = [(Part('H', p.solid.translate(cq.Vector(0, 0, -26.5)), 0, 'oak'), COL['oak'], O, 1) for p in P if p.key == 'H'][2:4]
brh = drawing(tmp, 'bh', xs, 'front', (-15.5, 17.5, -4, 22), [('h', -12, 12, -2.2), ('v', 0, HH, 14)], 'H, head pair.', ppi=30, fs=34)
xs = [(Part('J', p.solid.translate(cq.Vector(0, 0, -8.5)), 0, 'oak'), COL['oak'], O, 1) for p in P if p.key == 'J'][2:4]
brf = drawing(tmp, 'bf', xs, 'front', (-15.5, 17.5, -4, 22), [('h', -12, 12, -2.2), ('v', 0, HF, 14)], 'J, foot pair.', ppi=30, fs=34)
def step(n, xs): return f'<div class="step" style="grid-template-columns:2.3in 1fr"><div>{im[n]}</div><div><h3>{n}. {STEPS[n-1]}</h3>{ol(xs)}</div></div>'
buy = table(['Qty', 'Item', 'For'], [[NB, f'3/4" red oak, {inch(BW)} wide, 8 ft long. Have three more on hand for knots and splits.', 'Posts, side rails, caps, cross rails, X braces'], [1, '1/2" plywood, 4 x 8 ft', 'Panels behind the X braces'], [N2, '2x4x8, straight and dry', 'Slats, slat ledges, center beam and its legs']])
hw = table(['Qty', 'Item', 'Use'], [['8', '3/8"-16 x 6" hex bolts, with 3/8" SAE flat washers (13/16" across)', 'Side rails to posts'], ['8', '3/8"-16 barrel nuts (cross dowels), 5/8" diameter, about 1" long', 'Side rails to posts'], ['30', '1 1/4" fine-thread pocket screws', 'Cross rails to posts and caps'], ['90', '#8 x 1" flat-head screws', 'Panels to rails, uprights and braces'], ['8', '#8 x 1 1/2" flat-head screws', 'Post caps'], ['100', '#8 x 2 1/2" flat-head screws', 'Slats, slat ledges, beam legs'], ['8', 'Stick-on felt pads', 'Posts and beam legs']])
half = f'{math.degrees(AH):.0f}'; hf = f'{math.degrees(AF):.0f}'
sections = [
f'''<h1>{TITLE}</h1><p>A headboard and low footboard with three X braces each, between thick corner posts with their own caps. It is made to match the nightstands and dresser. The posts, rails, caps and braces are 3/4" red oak, painted black. The side rails bolt on, so the bed comes apart to move.</p>{hero}
<div class="facts"><div><b>84 x 88 x 53 1/4 in</b>width, length, headboard height</div><div><b>30 3/4 in</b>footboard height</div><div><b>{inch(SLT)}</b>floor to top of slats</div><div><b>about {W} lb</b>wood, before hardware</div></div>
<div class="box"><b>Measure your mattress before you cut.</b> This frame is for a standard king, 76 x 80 in, with 1/2" to spare all round. A California king is 72 x 84 in and will not fit.</div>
<h3>Before you start</h3>'''+ul([f'<b>No box spring.</b> The slats carry the mattress. A 12" mattress puts the top about {inch(SLT+12)} from the floor, and a 14" one about {inch(SLT+14)}. The nightstands are 26" high.', 'With a nightstand on each side, the set needs about 11 ft of wall.', 'The headboard and side rails are heavy and long. Plan on two people to carry them and put the bed together.', 'The strength was worked out on paper, with 600 lb sitting in the middle of one side rail. The bed has not been load tested. Try it with care, then check every bolt again after two weeks.']),
f'<h2>Lumber and hardware</h2>{buy}<p>Buy the bolts and barrel nuts first, and test them in scrap. Makers differ, so match your drill bits to the parts you have.</p>{hw}<div class="two"><div><h3>Finish and supplies</h3>'+ul(['Wood glue, 32 oz','120 and 220 grit sandpaper','Stain-blocking bonding primer, tinted dark gray, 2 quarts','Black cabinet enamel, satin, 2 quarts','Wood filler for the cap screws','Grain filler, only if you want the black smooth'])+'</div><div><h3>Tools</h3>'+ul(['Miter saw, table saw, band saw, jointer, planer','Router: 1/2" straight bit, 45° chamfer bit','Pocket-hole jig, drill press, drill, countersink','Bits: 1" and 5/8" Forstner, 13/32" and 7/16" x 6" or longer twist','Twelve or more clamps, two of them 8 ft (or pipe clamps)','9/16" socket and a wide flat screwdriver','Eye, ear and dust protection'])+'</div></div>',
f'<h2>Cut list</h2>'+cut_table(stock).replace("Finished size", "Cut size").replace("3/4 oak", "3/4&nbsp;oak").replace(" ply<", "&nbsp;ply<")+'<p>Cut the long parts from your straightest boards. Leave parts E, F, G, K, L and M a little long until you can mark them from the real assembly.</p>',
f'<h2>Exploded view</h2>{exf}', f'<h2>Dimensions</h2><p>Shown unpainted, so the joints can be seen. Each X opening is 24" wide, with a 2" upright between openings.</p><div class="two">{head}{foot}</div><div class="two" style="margin-top:14pt">{sidev}{topv}</div>',
f'<h2>Cut diagrams: oak boards</h2><p>Drawn for boards {inch(BW)} wide and 8 ft long, with 1/2" to square one end and a 1/8" kerf at every cut. Widths are drawn larger than scale so the labels fit.</p>{svg_planks(boards)}<p>On boards 1 to 8, rip a 3 5/8" strip for the posts first, then crosscut. The strips left over make the braces. On every other board, crosscut into blanks first, then rip.</p>',
f'<h2>Cut diagrams: plywood and 2x4s</h2><h3>1/2" plywood, 4 x 8 ft: panels</h3><p>Follow the numbered cuts in order.</p>{svg_sheet(s12, stock)}<h3>2x4x8s: slats, beam and legs</h3>{svg_boards(b2, stock)}<p>One more 2x4 for the slat ledges. Crosscut it, then rip it. Widths are drawn larger than scale.</p>{svg_planks([led], N2)}',
'<h2>Glue up the thick parts</h2><p>Do this first, so the glue can cure while you cut the rest. Work on waxed paper with a clamp every 5". Leave each stack overnight.</p><div style="display:grid;grid-template-columns:1fr 2.4fr;gap:18pt;align-items:start">'+legd+'<div><h3>Posts A and B</h3>'+ol(['Glue the layers A into two stacks of four, and the layers B into two more. Each stack is 3" thick and makes one post.','Joint one edge and rip each stack to 3 1/2" wide. A stack is 3" thick, so use the band saw, or the table saw in two passes, and joint the sawn face. Trim A to 52 1/2" and B to 30".','Lay the four posts out as they will stand: the 3" side runs along the length of the bed, and the 3 1/2" side across it. Mark the inside faces.','On the two inside faces, mark 4 1/2" up from the foot and 3/4" in at the floor. Band saw just outside the lines and sand smooth.','Take 1/8" off the outside corner.'])+'</div></div><h3>Side rails C</h3>'+ol(['Glue the four layers into two pairs, best faces out. Use a long straight 2x4 as a caul, so each pair dries straight.','Joint one edge, rip to 5 1/4" and trim both rails to exactly 81". <b>Cut them together, so they match.</b>'])+'<h3>Rail caps D and post caps S</h3>'+ol(['Glue the four layers into two pairs. Joint one edge, plane to 1 1/4" from both faces and rip to 2 1/2". Trim to 76", or better, to the real space between the posts.','Rout a 1/8" bevel along both top edges.','Bevel the top of each post cap S by 1/4" all round. They are too small to rout safely by hand: use a block plane or a sanding block.']),
f'<h2>Shape the parts</h2><div class="two" style="width:62%;margin:0 auto">{brh}{brf}</div><h3>X braces H and J</h3>'+ul(['Draw a 24 x 19 1/4 in rectangle (head) and a 24 x 14 3/4 in rectangle (foot) on scrap plywood. Lay two braces corner to corner, mark the ends and knife-mark the crossing.',f'Miter the ends at about {half}° for the head and {hf}° for the foot, just outside the lines. Trim to fit later.','Cut a half lap 3/8" deep in each, one on the front face and one on the back, so the pair sits flush. Make three pairs of each.'])+'<h3>Panel grooves in the posts</h3>'+ul(['Rout a groove 3/8" deep in the inside face, as wide as your plywood. It starts 1 1/2" from the front of the post, on the side away from the X braces. The X braces face the foot of the bed at both ends.','<b>Head posts A:</b> from 25 1/2" to 46 3/4" up from the floor.','<b>Foot posts B:</b> from 7 1/2" to 24 1/4" up.','Square the ends of each groove with a chisel. The front of a head post faces the mattress. The front of a foot post faces away from it.'])
 +'<h3>Bolt holes in the posts</h3>'+ul([f'Do this <b>before</b> you assemble anything, on the drill press. On the 3 1/2" face, draw a line <b>1 1/4" from the inside edge</b> (the side the panel groove is on). On it, mark <b>{inch(BOLTZ[0])}</b> and <b>{inch(BOLTZ[1])}</b> up from the foot.','Drill 1" wide and 1/2" deep from the face away from the mattress. Then drill 13/32" right through, with scrap behind.'])
+'<h2 style="margin-top:12pt">Pocket holes</h2>'+table(['Cross rail E, each end, back face', 'Hole centers'], [['Lower head rail', '3/4" and 2 3/4" from the bottom edge'], ['Middle head rail and lower foot rail', '3/4" and 1 7/8" from the bottom edge'], ['Top rail, head and foot', '3/4" and 1 7/8" from the top edge'], ['Top rail, along the top edge, pointing up', 'Four holes, 11" and 32" each side of the center']]),
'<h2>Build the headboard and footboard</h2>'+step(1, ['Lay the middle and top cross rails E face down, 19 1/4" apart. Glue the two uprights F between them: 24" of space in the middle, and 24" from each upright to the rail end.','Lay panel L on the back. It covers 1" of each rail and sticks out 5/16" past each end. Drill pilots and drive #8 x 1" screws every 8" into the rails and uprights.','Stop the drill bit at 7/8", so nothing pokes through the front.'])
+step(2, ['Turn it over. Trim each pair of braces H until it drops into its opening.','Glue the braces to the panel and in the lap. Add three #8 x 1" screws to each brace from the back.'])
+step(3, ['Dry fit first. Slide a post A onto each end, panel into the groove, with the rails set back 3/4" from the front of the post. The top edge of the top rail sits <b>3 1/4" down</b> from the top of the post.','Glue the grooves and rail ends, clamp across the full width and drive the pocket screws.',f'Add the third rail E with its bottom edge {inch(RB)} up from the feet. Measure both diagonals and shift the clamps until they match.'])
+step(4, ['Fit rail cap D between the posts, on top of the top rail and centered on the post faces. Glue it, then drive the four pocket screws up into it from the back.','Glue a post cap S on each post, with 1/2" showing all round. Drill pilots and drive two #8 x 1 1/2" screws down into the post, countersunk. Fill the holes.'])
+step(5, ['Build the footboard the same way with panel M, uprights G, braces J and posts B. Its two rails are 14 3/4" apart, and the lower one sits 5" up from the feet. The top rail is 3 1/4" down from the post tops here too.','<b>Check the direction:</b> the X braces face away from the mattress here.'])
+'<h2 style="margin-top:14pt">Rails and bolts</h2>'+step(6, ['Glue ledge K along the inside face of each side rail C. Its bottom edge sits <b>1/4"</b> up from the bottom of the rail.','Drill pilots and drive a #8 x 2 1/2" screw every 8". Keep screws at least 5" from each end, clear of the bolts. Make one left rail and one right rail.'])
+step(7, [f'Stand the finished headboard up with a helper. Clamp a rail to its post, bottom edge {inch(RB)} up from the foot and its inside face 1/2" out from the inside face of the post. Use the post holes as a guide to mark and start the holes in the rail end.','Take the headboard away. Drill 7/16" holes 3 3/4" deep into the rail end, using a drill guide to stay square.','On the inside face of the rail, mark 3" from the end, level with each bolt hole. Drill 5/8" holes until they are 1 1/4" deep in the rail. The lower one goes through ledge K too, so it is 2 3/4" deep in all. <b>Stop there: do not break through the outside.</b>','Drop in the nuts with their slots showing. Turn each one with a screwdriver until the bolt finds it. Do the same at the footboard, and number every joint.'])
+f'<div style="width:62%;margin:4pt auto">{joint}</div>',
'<h2>Finish and set up</h2>'+step(8, ['Take the bed apart. Oak grain shows through paint. Leave it, or use grain filler for a smooth look. Test on scrap.','Sand off stray glue. Prime, then sand lightly. Keep paint out of the bolt holes and off the meeting faces.','Brush on two or three thin coats of black. Paint the beam leg nearest the foot too, since it shows under the footboard.','Let the paint harden for as long as the can says. If any product is oil-based, dry its rags flat outdoors: <b>they can catch fire on their own.</b>'])
+step(9, ['Stand the headboard up in the bedroom, with a helper to hold it. It will not stand safely alone.','Fit one side rail to the headboard, with both bolts finger tight. Fit the other rail, then the footboard.','Measure both diagonals between the posts and shift the frame until they match. Tighten all eight bolts until snug. Do not crush the wood.'])
+step(10, ['Screw a leg side R to each beam leg Q, bottoms level, with three #8 x 2 1/2" screws.',f'Stand beam P on edge on the four legs, 4 3/8" in from each end and then 24" apart (measured to leg centers). Put two screws through each R into the beam. Turn every other leg around, so the sides alternate.','Set the beam along the middle of the bed. Its top should be level with the slat ledges. Every leg must touch the floor: plane or shim them until it does.'])
+step(11, ['Lay the first and last slats N 1/4" from the headboard and footboard rails. Space the rest evenly, about 2 7/16" apart. A scrap ripped to that width makes this quick.','Drill pilots. Drive one #8 x 2 1/2" screw through each slat into each ledge, and one into the beam. The screws keep the slats and the beam from moving.','Drop in the mattress. Sit on every corner and edge and listen for movement. Tighten the bolts again after two weeks, then twice a year.'])]
sections = [re.sub(r'(\d) (\d+/\d+")', r'\1&nbsp;\2', s) for s in sections]
for n_, it in (('head', only('head', lambda p: COL[p.mat])), ('foot', only('foot', lambda p: COL[p.mat])), ('side', full), ('top', [i for i in full if i[0].key not in ('D', 'S')])): DRAWN[n_] = (it, *DRAWN[n_][1:])
sketch_views(f'{OUT}/farmhouse-king-bed.excalidraw', 'Farmhouse King Bed: 84 x 88 x 53 1/4 in, 3/4" red oak, painted black', 'For a 76 x 80 in mattress, no box spring. Measure your mattress before you cut.', {'head': 'HEAD', 'foot': 'FOOT', 'side': 'SIDE', 'top': 'TOP'}, {'black': 'painted oak and plywood', 'lumber': '2x4'}, size=26)
pdf(TITLE, sections, f'{OUT}/plan.pdf', tmp); print(' pdf ok', tmp)
