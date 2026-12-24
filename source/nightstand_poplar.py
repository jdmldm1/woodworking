"""Pair of farmhouse nightstands, from the 3D Builds design. The model is one stand; the cut list and layouts are for two.
Run: python nightstand.py [output folder]"""
import sys, tempfile, os, math
from wplib import *
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'archive', 'farmhouse-nightstands-poplar'); TITLE = 'Farmhouse Nightstands'
os.makedirs(OUT, exist_ok=True); tmp = tempfile.mkdtemp()
def S(name, L, W, T, qty, mat, src, note='', **k): return dict(name=name, dim=(L, W, T), qty=qty, mat=mat, src=src, note=note, **k)
T = .75; LEAN = math.radians(37.2); RISE = 13*math.tan(LEAN); END = 1.5/math.cos(LEAN)
pop = lambda n, L, W, q, src, note='', **k: S(n, L, W, k.pop('t', T), q, k.pop('mat', 'cream'), src, note, **k)
stock = {
 'A': pop('Leg', 24.75, 1.5, 8, '2x2', 'Two tapers at the foot', t=1.5), 'B': pop('Side apron', 13, 5.5, 4, '1x6 poplar', 'Clip slot'), 'C': pop('Back apron', 17, 5.5, 2, '1x6 poplar', 'Clip slot'),
 'D': pop('Lower side rail', 13, 2.5, 4, '1x3 poplar'), 'E': pop('Lower front and back rail', 17, 2.5, 4, '1x3 poplar'), 'F': pop('Top front rail', 17, 1.5, 2, '1x2 poplar', 'Lies flat'), 'G': pop('Drawer rail', 17, 1.5, 2, '1x2 poplar', 'Lies flat'),
 'H': pop('X brace', 18, 1.5, 8, '1x2 poplar', 'Cut long, trimmed to fit', env=(13, RISE+END, T)), 'J': pop('Shelf cleat', 13, .75, 4, '3/4 square dowel', mat='poplar'),
 'K': pop('Shelf slat', 16.875, 2.375, 10, '1x3 pine', 'Rip to width', mat='stain'), 'L': S('Top plank', 23, 5.5, 1.5, 8, 'stain', '2x6 pine', 'Rough. Finish at 1 1/4 x 4 1/2 x 22"', env=(22, 4.5, 1.25), fin=(22, 4.5, 1.25)),
 'M': pop('Drawer front', 16.75, 3.75, 2, '1x6 poplar', 'Rip to width'), 'N': pop('Drawer side', 12, 3, 4, '1/2x4 poplar', 'Rip to width', t=.5, mat='poplar'), 'P': pop('Drawer box front and back', 15.5, 3, 4, '1/2x4 poplar', 'Rip to width', t=.5, mat='poplar'),
 'Q': S('Drawer bottom', 15.4375, 11.4375, .25, 2, 'birch', '1/4 plywood'), 'R': pop('Drawer stop block', 3, 1.5, 2, '1x2 poplar', mat='poplar'), 'S': pop('Drawer stop tab', 3, 2, 2, '1/2x4 poplar', 'Rip to width', t=.5, mat='poplar')}
# x runs left to right, the front is negative y, z is up from the floor. Each part is drawn flat, then placed.
P = []
def put(s, o, z, x): return s.moved(cq.Location(cq.Plane(origin=o, xDir=x, normal=z)))
def add(k, s, step, ex=(0,0,0), tag='', mat=None): P.append(Part(k, s, step, mat or stock[k]['mat'], ex, tag))
def rod(a, b, d): v = cq.Vector(*b)-cq.Vector(*a); return cq.Solid.makeCylinder(d/2, v.Length, cq.Vector(*a), v)
POCK = {'B': (1.25, 3.75), 'C': (.5, 3.0), 'D': (.45, 1.55), 'E': (1.0, 2.1), 'F': (.4, 1.1), 'G': (.4, 1.1)}   # pocket hole centers from the reference edge
def board(k):
    L, H, t = stock[k]['dim']; b = box(-L/2, L/2, 0, H, 0, t)
    if k in 'BC': b = b.cut(box(-L, L, H-.5625, H-.4375, .375, 1))
    for y in POCK.get(k, ()):
        for s in (-1, 1): b = b.cut(rod((s*(L/2-.55), y, .5224), (s*(L/2-2.6), y, 1.0717), .375)).cut(rod((s*(L/2+.1), y, .3482), (s*(L/2-.7), y, .5626), 5/32))
    return b.Solids()[0]
def leg(sx, sy):
    b = cut(box(0, 1.5, 0, 1.5, 0, 24.75), cq.Workplane('XZ').polyline([(1.5, 4.5), (1, 0), (1, -1), (3, -1), (3, 4.5)]).close().extrude(-3).translate((0, -.5, 0)).val(), prism_x([(1.5, 4.5), (1, 0), (1, -1), (3, -1), (3, 4.5)], -1, 3))
    b = cq.Workplane(obj=b).edges(cq.selectors.NearestToPointSelector((0, 0, 12))).chamfer(.125).val()
    if sx > 0: b = b.mirror('YZ')
    if sy > 0: b = b.mirror('XZ')
    return b.translate(cq.Vector(sx*10, sy*8, 0))
X, Y, Z = (1,0,0), (0,1,0), (0,0,1); neg = lambda v: tuple(-c for c in v)
for sx in (-1, 1):
    o = sx*14; nx = neg(X) if sx > 0 else X; ay = neg(Y) if sx > 0 else Y; tg = 'l' if sx < 0 else 'r'
    for sy in (-1, 1): add('A', leg(sx, sy), 1, (o, sy*5, 0), tg)
    add('B', put(board('B'), (sx*9.25, 0, 19.25), nx, ay), 1, (o, 0, 0), tg); add('D', put(board('D'), (sx*9.25, 0, 5), nx, ay), 1, (o, 0, 0), tg)
    for m in (1, -1):   # m 1: lap on the inside half
        q = lambda s: [(-6.5*s, 0), (6.5*s, RISE), (6.5*s, RISE+END), (-6.5*s, END)]; xi, xo = sx*8.5, sx*9.25; mid = sx*8.875
        b = prism_x([(y, z+7.5) for y, z in q(m*(1 if sx < 0 else -1))], min(xi, xo), max(xi, xo)); other = prism_x([(y, z+7.5) for y, z in q(-m*(1 if sx < 0 else -1))], *sorted((mid, xi if m == 1 else xo)))
        add('H', cut(b, other), 2, (o+(-sx*4 if m == -1 else sx*2), 0, 0), tg)
    c = box(-6.5, 6.5, 0, .75, 0, .75)
    for x in (-5, 0, 5): c = c.cut(cyl((x, .375, -.1), 3/32, 1))
    add('J', put(c, (sx*8.5, 0, 6), nx, ay), 3, (sx*9, 0, 0), tg)
add('C', put(board('C'), (0, 7.25, 19.25), neg(Y), X), 4, (0, 13, 0)); add('E', put(board('E'), (0, -7.25, 5), Y, neg(X)), 4, (0, -9, 0)); add('E', put(board('E'), (0, 7.25, 5), neg(Y), X), 4, (0, 13, 0))
f = board('F')
for x in (-5, 5): f = f.cut(cyl((x, .75, -.1), 3/32, 1))
add('F', put(f, (0, -8, 24), Z, X), 4, (0, -4, 5))
for i in range(4):
    pl = cq.Workplane('XY').box(22, 4.5, 1.25, centered=(True, False, False)).faces('>Z').edges().chamfer(.125).val(); add('L', pl.translate(cq.Vector(0, -9+4.5*i, 24.75)), 5, (0, (i-1.5)*1.6, 15))
def slide(sx):
    w = lambda a, b, z0, z1: box(*sorted((sx*(8.5-a), sx*(8.5-b))), -7.25, 4.75, 21.9+z0, 21.9+z1)
    return fuse(w(0, .05, -.88, .88), w(0, .36, .83, .88), w(0, .36, -.88, -.83), w(.05, .5, -.52, .52))
for sx in (-1, 1): add('Drawer slide', slide(sx), 7, (sx*6, 0, 0), mat='metal')
clip = cut(cq.Workplane('YZ').polyline([(-1, 0), (-1, -.0625), (-.3125, -.0625), (-.3125, -.5), (.25, -.5), (.25, -.4375), (-.25, -.4375), (-.25, 0)]).close().extrude(.75).translate((-.375, 0, 0)).val(), cyl((0, -.65, -.1), 3/32, .2))
for o, x in (((-5, 6.5), X), ((5, 6.5), X), ((-8.5, 0), Y), ((8.5, 0), neg(Y))): add('Tabletop clip', put(clip, (*o, 24.75), Z, x), 8, (0, 0, 9), mat='metal')
b = box(-1.5, 1.5, -6.5, -5, 24, 24.75)
for x in (-1, 1): b = b.cut(cyl((x, -5.75, 23.9), 3/32, 1))
add('R', b, 8, (0, 0, 8)); add('G', put(board('G'), (0, -8, 20), neg(Z), neg(X)), 9, (0, -9, -1))
for i in range(5): add('K', cq.Workplane('XY').box(16.875, 2.375, .75, centered=(True, False, False)).faces('>Z').edges().chamfer(.0625).val().translate(cq.Vector(0, -6.3125+2.5625*i, 6.75)), 9, (0, 0, 3))
D = (0, -19, 0)
for sx in (-1, 1): add('N', cut(box(*sorted((sx*8, sx*7.5)), -7.25, 4.75, 20.4, 23.4), box(*sorted((sx*7.75, sx*7)), -8, 5, 20.65, 20.9), box(*sorted((sx*7.75, sx*7)), -7.25, -6.75, 20, 24), box(*sorted((sx*7.75, sx*7)), 4.25, 4.75, 20, 24)), 10, (sx*4, D[1], 0))
pe = cut(box(-7.75, 7.75, -7.25, -6.75, 20.4, 23.4), box(-9, 9, -7, -6, 20.65, 20.9)); ph = [cyl((x, -8.1, 22), 3/32, 1.6, Y) for x in (-1.5, 1.5)]
add('P', cut(pe, *ph), 10, (0, D[1]-3, 0), 'f'); add('P', cut(box(-7.75, 7.75, 4.25, 4.75, 20.4, 23.4), box(-9, 9, 4, 4.5, 20.65, 20.9)), 10, (0, D[1]+3, 0), 'b')
add('Q', box(-7.71875, 7.71875, -6.96875, 4.46875, 20.65, 20.9), 10, (0, D[1], -5))
add('M', cut(cq.Workplane('XY').box(16.75, .75, 3.75).faces('<Y').edges().chamfer(.125).val().translate(cq.Vector(0, -7.625, 22)), *ph), 11, (0, D[1]-8, 0))
def pull():
    def shell(w, r, t):   # half profile turned about the x axis
        c = cq.Workplane('XY').moveTo(-w, 0).lineTo(-w, t).spline([(-w+.35, r*.72), (-.9, r*.965), (0, r), (.9, r*.965), (w-.35, r*.72), (w, t)], includeCurrent=True).lineTo(w, 0).close()
        return c.revolve(360, (0, 0, 0), (1, 0, 0)).val()
    c = cut(shell(1.85, .9, .15), shell(1.77, .81, .13), box(-3, 3, -2, 2, -2, 0), box(-3, 3, 0, 2, -2, 2))
    return cut(fuse(c, box(-2, 2, -.08, 0, 0, 1), *[cyl((x, 0, .5), .16, .4, (0, -1, 0)) for x in (-1.5, 1.5)]), *[cyl((x, .1, .5), .08, .4, (0, -1, 0)) for x in (-1.5, 1.5)]).translate(cq.Vector(0, -8, 21.5))
add('Cup pull', pull(), 11, (0, D[1]-12, 0), mat='bronze')
b = box(-1.5, 1.5, 3.75, 4.25, 22.3, 24.3)
for x in (-1, 1): b = b.cut(cyl((x, 3.6, 22.8), 3/32, 1, Y))
add('S', b, 12, (0, D[1]-2, 5))
br = fuse(box(-1, 1, 7.25, 7.3125, 22.125, 22.875), box(-.4, .4, 7.3125, 7.5625, 22.2, 22.8))
add('Anti-tip bracket', cut(br, box(-2, 2, 7.36, 7.48, 22.3, 22.7), *[cyl((x, 7.2, 22.5), 3/32, .2, Y) for x in (-.7, .7)]), 13, (0, 19, 0), mat='metal')

FT = {'2x2x8': pack1d(stock, 'A'), '1x6x6': pack1d(stock, 'BCM', 72), '1x3x6': pack1d(stock, 'DE', 72), '3/4 dowel': pack1d(stock, 'J', 36, 0), '1x3x8 pine': pack1d(stock, 'K'), '2x6x8': pack1d(stock, 'L'), '1/2x4x4': pack1d(stock, 'NPS', 48)}
LEN = {'2x2x8': (96, .5), '1x6x6': (72, .5), '1x3x6': (72, .5), '3/4 dowel': (36, 0), '1x3x8 pine': (96, .5), '2x6x8': (96, .5), '1/2x4x4': (48, .5)}
B2 = [['H']*5 + ['R'], ['H']*3 + ['F', 'F', 'R']]; B2s = [['G', 'G']]   # two 8 ft and one 4 ft
q1 = sheet(('V', [(15.4375, ('H', [(11.4375, 'Q')]*2))]), (24, 24))
pair = P + [Part(p.key, p.solid.translate(cq.Vector(34, 0, 0)), p.step, p.mat, p.ex, p.tag) for p in P]
log = check(pair, stock, [(*LEN[k], v[0]) for k, v in FT.items()] + [(96, .5, B2), (48, .5, B2s)], [q1]); W = weight(P)
print('NIGHTSTANDS', {k: (len(v[0]), 'min', v[1]) for k, v in FT.items()}, '\n', '\n '.join(log), '\n wood weight each', W)
drawer = lambda p: p.key in ('M', 'N', 'P', 'Q', 'S', 'Cup pull')
op = [Part(p.key, p.solid.translate(cq.Vector(0, -8.75, 0)), 0, p.mat) if drawer(p) else p for p in P]
for i, a in enumerate(op):       # open the drawer to its stop: nothing may collide
    if not drawer(a): continue
    for b in op:
        if drawer(b) or b.key == 'Drawer slide': continue
        v = a.solid.intersect(b.solid).Volume(); assert v < 1e-3, ('drawer hits', a.key, b.key, v)
sb = [p for p in op if p.key == 'R'][0]; st = [p for p in op if p.key == 'S'][0]; assert abs(sb.solid.distance(st.solid)) < 1e-6
print(' drawer opens 8 3/4" and meets its stop, nothing in the way')
if '--check' in sys.argv: sys.exit()
STEPS = ['Build two side frames', 'Fit the X braces', 'Screw on the shelf cleats', 'Join the sides', 'Glue up the top', 'Paint and stain', 'Mount the drawer slides', 'Fasten the top', 'Add the drawer rail and shelf', 'Glue up the drawer box', 'Hang the drawer and fit its front', 'Add the drawer stop tab', 'Strap it to the wall']
viewer(TITLE, P, stock, STEPS, f'{OUT}/3d-viewer.html', {'Drawer slide': 'Drawer slide, 12" full extension, side mount', 'Tabletop clip': 'Tabletop Z clip', 'Cup pull': 'Cup pull, 3" between screws', 'Anti-tip bracket': 'Anti-tip bracket'}); print(' CAD solids', cad(P, stock, f'{OUT}/farmhouse-nightstand'))

ISO = (.62, -1.2, .5); full = [(p, COL[p.mat], (0,0,0), 1) for p in P]
ext = [Part('x', box(*sorted((sx*8.4, sx*8)), -16, -7.25, 21.45, 22.35), 0, 'metal') for sx in (-1, 1)]
opened = [(p, COL[p.mat], (34, 0, 0), 1) for p in op + ext]
_, sz = render(f'{tmp}/hero.png', full + opened, (.35, -1.25, .42), (2200, 1400)); hero = fig(f'{tmp}/hero.png', sz, style='max-width:6.6in;margin:0 auto')
def stepimg(n, sel, new=None, view=ISO):
    new = new or (lambda p: p.step == n)
    _, s = render(f'{tmp}/s{n}.png', [(p, COL[p.mat] if new(p) else COL['old'], (0,0,0), 1) for p in P if sel(p)], view, (1100, 950)); return fig(f'{tmp}/s{n}.png', s, style=f'max-width:{1.55 if n < 4 else 2.2}in;margin:0 auto')
upto = lambda n, *no: (lambda p: p.step <= n and p.step not in no); left = lambda n: (lambda p: p.step <= n and p.tag == 'l'); INS = (1.2, -.7, .45); UND = (.6, -1.1, -.75); box_only = lambda p: p.step in (10, 11, 12)
im = {1: stepimg(1, left(1), view=INS), 2: stepimg(2, left(2), view=INS), 3: stepimg(3, left(3), view=INS), 4: stepimg(4, upto(4)), 5: stepimg(5, lambda p: p.step == 5), 6: stepimg(6, upto(5), lambda p: p.step <= 5), 7: stepimg(7, upto(7, 5)), 8: stepimg(8, upto(8), view=UND), 9: stepimg(9, upto(9)),
 10: stepimg(10, lambda p: p.step == 10, view=(.6, -1.1, .9)), 11: stepimg(11, upto(11)), 12: stepimg(12, lambda p: p.step in (10, 11, 12), view=(.5, -1.1, 1)), 13: stepimg(13, upto(13), view=(.7, 1.1, .5))}
mk, kk = [], []
for k in stock:
    q = [p for p in P if p.key == k]; p = q[{'A': 2, 'E': 0, 'H': 3, 'J': 1, 'L': 0, 'N': 1, 'B': 1, 'D': 1}.get(k, 0)]; b = p.bb(); kk.append(k); fx = {'E': .25, 'F': .2, 'G': .15, 'C': .7, 'L': .2, 'K': .85, 'M': .15, 'Q': .7, 'P': .75}.get(k, .5); fz = {'A': .85, 'H': .75}.get(k, .5); fy = {'H': .75, 'N': .3}.get(k, .5)
    if k == 'H': fy = .8 if (p.solid.Center().y or 1) else .2
    mk.append((b[0]+(b[1]-b[0])*fx+p.ex[0], b[2]+(b[3]-b[2])*fy+p.ex[1], b[4]+(b[5]-b[4])*fz+p.ex[2]))
pts, sz = render(f'{tmp}/ex.png', [(p, COL[p.mat], p.ex, 1) for p in P], (.75, -1.1, .7), (1900, 1700), marks=mk); exf = fig(f'{tmp}/ex.png', sz, callouts(pts, kk, 24), 'Exploded view of one nightstand. Letters match the cut list.')
front = drawing(tmp, 'front', full, 'front', (-18, 18, -6, 31), [('h', -11, 11, 28.5), ('h', -10, 10, -2), ('h', -8.5, 8.5, 14), ('v', 0, 26, -15.5), ('v', 0, 7.5, 13), ('v', 7.5, 19.25, 13), ('v', 0, 5, -12.5), ('v', 20, 24, 13)], 'Front view.', ppi=24, fs=28)
sidev = drawing(tmp, 'side', full, 'side', (-16, 16, -6, 31), [('h', -9, 9, 28.5), ('h', -8, 8, -2), ('h', -6.5, 6.5, -4.6), ('v', 0, 24.75, -12.5), ('v', 0, 5, 11), ('v', 5, 7.5, 11), ('v', 7.5, 19.25, 11), ('v', 19.25, 24.75, 11)], 'Right side view, front at left.', ppi=24, fs=28)
half = []
for p in P:
    s = p.solid.intersect(box(-20, 0, -20, 20, -1, 40))
    if s.Volume() > 1e-6: half.append((Part(p.key, s, 0, p.mat), COL[p.mat], (0,0,0), 1))
sec = drawing(tmp, 'sec', half, 'side', (-14, 14, 17, 28), [('v', 20, 24, -11.5), ('h', -5, 3.75, 25.4, 'opens '), ('h', -6.75, 4.25, 21.3), ('v', 20.9, 23.4, -5)], 'Cut through the middle. The tab at the back of the drawer meets the block under the top.', ppi=34, fs=27)
L0 = Part('A', leg(-1, -1).translate(cq.Vector(10, 8, 0)).intersect(box(-1, 3, -1, 3, -1, 6.8)), 0, 'cream'); legd = drawing(tmp, 'leg', [(L0, COL['cream'], (0,0,0), 1)], 'front', (-3, 6, -2.6, 9), [('h', 0, 1.5, 7.4), ('h', 0, 1, -1.7), ('v', 0, 4.5, 3)], 'A, foot. Both inside faces taper the same way.', ppi=40, fs=32)
hb = [Part('H', p.solid.translate(cq.Vector(0, 6.5, -7.5)), 0, 'cream') for p in P if p.key == 'H' and p.tag == 'r']
brc = drawing(tmp, 'brace', [(p, COL['cream'], (0,0,0), 1) for p in hb], 'side', (-3.5, 16, -3, 15), [('h', 0, 13, -1.6), ('v', 0, RISE+END, 14.2)], 'H, a pair of braces, half lapped flush. Mark them on this 13" x 11 3/4" rectangle.', ppi=26, fs=30)
dbx = [(p, COL[p.mat], (0,0,0), 1) for p in P if p.key in 'NPQ' and p.tag != 'zz']; dbt = drawing(tmp, 'dbox', dbx, 'top', (-11, 11, -10.5, 7), [('h', -8, 8, -9), ('h', -7.5, 7.5, 0), ('v', -7.25, 4.75, 9.6), ('v', -6.75, 4.25, -4)], 'Drawer box from above. Rabbets in the sides hold the front and back.', ppi=30, fs=28)
def step(n, xs): return f'<div class="step" style="grid-template-columns:2.4in 1fr"><div>{im[n]}</div><div><h3>{n}. {STEPS[n-1]}</h3>{ol(xs)}</div></div>'
bd = lambda k, word: svg_boards(FT[k][0], stock, *LEN[k], word)
n = {k: len(v[0]) for k, v in FT.items()}
buy = table(['Qty', 'Item', 'For'], [[n['2x2x8'], '2x2x8 (1 1/2" square), straight and clear. Or eight 3 ft poplar 2x2s.', 'Legs'], [n['1x6x6'], '1x6 poplar, 6 ft', 'Aprons, drawer fronts'], [n['1x3x6'], '1x3 poplar, 6 ft', 'Lower rails'], [2, '1x2 poplar, 8 ft', 'Braces, top rails, stop blocks'], [1, '1x2 poplar, 4 ft', 'Drawer rails'], [n['3/4 dowel'], '3/4" square dowel, 3 ft', 'Shelf cleats'], [n['1/2x4x4'], '1/2x4 poplar (3 1/2" wide), 4 ft', 'Drawer boxes'], [n['2x6x8'], '2x6x8 pine, dry, flat and straight', 'Tops'], [n['1x3x8 pine'], '1x3 pine, 8 ft', 'Shelf slats'], [1, '1/4" plywood, 2 x 2 ft', 'Drawer bottoms']])
hw = table(['Qty', 'Item', 'Use'], [[76, '1 1/4" coarse pocket screws. Buy a box of 100.', 'Frames'], [16, '#8 x 1 1/4" flat-head screws', 'Cleats, stop blocks'], [8, '#8 x 1" flat-head screws', 'Drawer fronts, stop tabs'], [36, '#6 x 1 1/4" flat-head screws', 'Slats, braces'], [16, '1" finish nails', 'Drawer boxes'], [8, 'Tabletop Z clips with #8 x 5/8" screws', 'Tops'], ['2 pairs', '12" full-extension side-mount drawer slides', 'Drawers'], [2, 'Cup pulls, 3" between screws, with 8-32 x 1 1/2" screws', 'Drawers'], [2, 'Furniture anti-tip kits, plus one #10 x 2 1/2" wood screw each', 'Wall']])
ed = {'B': 'bottom edge', 'C': 'bottom edge', 'D': 'bottom edge', 'E': 'bottom edge', 'F': 'front edge', 'G': 'front edge'}
fd = lambda v: {.4: '3/8"', .45: '7/16"', 1.1: '1 1/8"', 1.55: '1 9/16"', 2.1: '2 1/8"'}.get(v, inch(v))
pk = table(['Part', 'Hole centers at each end', 'Which face'], [[f'{k} {stock[k]["name"].lower()}', f'{fd(a)} and {fd(b)} from the {ed[k]}', {'B': 'Inside, the face with the clip slot', 'C': 'Inside, the face with the clip slot', 'D': 'Inside', 'E': 'Inside', 'F': 'Top, hidden under the tabletop', 'G': 'Underside'}[k]] for k, (a, b) in POCK.items()])
sections = [
f'''<h1>{TITLE}</h1><p>A pair of nightstands with tapered legs, X braces on the sides, one drawer, a slatted shelf and a thick plank top. The base is painted and the top is stained.</p>{hero}
<div class="facts"><div><b>22 x 18 x 26 in</b>width, depth, height</div><div><b>2</b>nightstands</div><div><b>15 x 11 x 2 1/2 in</b>inside each drawer</div><div><b>about {W} lb</b>wood in each</div></div>
<div class="box"><b>Strap each one to a wall stud.</b> Pressing on an open drawer can tip a light nightstand. The drawer stops at 8 3/4" to make that harder, and the strap in step 13 is the main protection. Do not skip it.</div>
<h3>Check the size first</h3><p>The top is 26" off the floor. Measure from the floor to the top of your mattress. A nightstand is easiest to use within a few inches of that height. To make it taller or shorter, change the leg length and move the lower rails up or down by the same amount. Everything else, braces included, stays the same.</p>''',
f'''<h2>Lumber and hardware for the pair</h2>{buy}{hw}<div class="two"><div><h3>Finish and supplies</h3>{ul(['Wood glue, 8 oz','120 and 220 grit sandpaper','Bonding primer and cream furniture paint, 1 quart each','Medium brown wood stain, 1/2 pint','Water-based clear topcoat, 1 quart','2" brushes, lint-free rags, waxed paper'])}</div><div><h3>Tools</h3>{ul(['Miter saw, table saw with push sticks, band saw','Jointer and planer','Router table: 1/4" and 1/2" straight bits, 45° chamfer bit','Pocket-hole jig, drill, countersink, 1/16" to 3/16" bits','Four or more 24" clamps, square, chisel, stud finder','Eye, ear and dust protection'])}</div></div>''',
f'<h2>Cut list for the pair</h2>{cut_table(stock).replace('Finished size', 'Cut size')}<p>Measure your boards first. If a 1x or 1/2" board is not its full listed width or thickness, adjust the joints to suit. Cut matching parts in one session against the same stop.</p><p><b>Good places to use scrap:</b> the base is painted, so mismatched boards are fine for parts B to J, M, N and P. Keep your best-looking wood for the top planks L and slats K.</p>',
f'<h2>Exploded view</h2><div style="width:92%;margin:0 auto">{exf}</div>',
f'<h2>Dimensions</h2><div class="two">{front}{sidev}</div><div style="width:86%;margin:0 auto">{sec}</div>',
f'''<h2>Cut diagrams: painted parts</h2><p>These layouts allow 1/2" to square one end and a 1/8" kerf at every cut. Where it says to rip to width, crosscut first, then rip on the table saw.</p>
<h3>2x2, 8 ft: legs</h3>{bd('2x2x8', 'Board')}<h3>1x6 poplar, 6 ft: aprons and drawer fronts</h3>{bd('1x6x6', 'Board')}<h3>1x3 poplar, 6 ft: lower rails</h3>{bd('1x3x6', 'Board')}<h3>1x2 poplar, 8 ft</h3>{svg_boards(B2, stock)}<h3>1x2 poplar, 4 ft</h3>{svg_boards(B2s, stock, 48)}''',
f'''<h2>Cut diagrams: drawers, shelf and top</h2><h3>1/2x4 poplar, 4 ft: drawer boxes</h3>{bd('1/2x4x4', 'Board')}<h3>3/4" square dowel, 3 ft: shelf cleats</h3>{bd('3/4 dowel', 'Dowel')}<h3>2x6 pine, 8 ft: top planks, cut 1" long</h3>{bd('2x6x8', 'Board')}<h3>1x3 pine, 8 ft: shelf slats</h3>{bd('1x3x8 pine', 'Board')}
<h3>1/4" plywood, 2 x 2 ft: drawer bottoms</h3><div style="width:36%">{svg_sheet(q1, stock)}</div>''',
f'''<h2>Shape the parts</h2><div style="display:grid;grid-template-columns:1fr 1.45fr 1.55fr;gap:12pt;align-items:end">{legd}{brc}{dbt}</div>
<h3>Legs A</h3>{ul(['Choose two touching faces as the inside. Mark 4 1/2" up from the foot, and 1" of wood left at the floor. Join the marks.','Cut just outside the lines on the band saw, from the foot end, with a flat outside face down. Sand to the lines.','Take 1/8" off the outside corner, opposite the tapers.'])}
<h3>Aprons B and C</h3>{ul(['Cut a 1/8" slot, 3/8" deep, along the inside face, centered 1/2" below the top edge. The top clips hook into it.','Use a slot cutter at the router table, or the table saw with the blade 3/8" high. If the guard has to come off, use push pads and put it back right after.'])}
<h3>Braces H</h3>{ul(['Draw the 13" x 11 3/4" rectangle on scrap plywood. Lay two braces corner to corner. Mark the ends, and knife-mark where they cross.','Miter the ends at about 37°, just outside the lines. You trim the last bit to fit the frame.','Cut a half lap 3/8" deep in each: one on the inside face, one on the outside. Set the miter gauge about 15 1/2° off square and check it against your knife lines.'])}
<h3>Top planks L</h3>{ul(['Joint one face and one edge. Plane all eight to 1 1/4" together, then rip to 4 1/2" and trim to 22".','Rout a 1/8" bevel around the top face of each, ends first. The bevels make the V grooves.'])}
<h3>Drawer parts</h3>{ul(['<b>N, P:</b> rout a groove 1/4" wide and 1/4" deep, 1/4" up from the bottom edge, inside face. Test the plywood in scrap first.','<b>N:</b> rout a rabbet 1/2" wide and 1/4" deep across both ends, inside face.','<b>M:</b> rout a 1/8" bevel around the front face.'])}''',
f'''<h2>Pocket holes and screw holes</h2><p>Set the jig and bit collar for 3/4" stock. Test on scrap first: the screw's tip must not poke through. Each part gets two holes at each end. The holes are staggered so the screws miss each other inside the legs.</p>{pk}
{ul(['<b>Top rail F:</b> also drill two 3/16" holes straight through, on the center line, 5" each side of center.','<b>Cleats J:</b> three 3/16" holes, at the center and 5" each side. Countersink them.','<b>Stop block R:</b> two 3/16" holes, 1" each side of center, on the center line. Countersink the underside.','<b>Stop tab S:</b> two 3/16" holes, 1" each side of center, 1/2" up from the bottom. Countersink the front.','<b>Slats K:</b> bevel the top edges lightly with a sanding block.'])}<p>Sand all parts to 220 grit now, along the grain. It is much harder after assembly.</p>''',
f'''<h2>Assembly</h2><p>Repeat each step for the second nightstand while your tools are set up.</p>
{step(1, ['Lay two legs A outside face down, tapers facing each other. Rest apron B and rail D on 3/4" scraps between them, so they sit 3/4" back from the legs\' outside faces.','Set the apron flush with the leg tops, slot at the top. Set the bottom of the rail 5" up from the feet.','Glue, clamp and drive four pocket screws in each. Build a left and a right side, as mirror images.'])}
{step(2, ['Lay the first brace H in the opening on the scraps, corner to corner. Trim a hair at a time until it drops in snugly.','Lap the second brace over it. The two should sit flush.','Glue the laps and ends. At each end, drill an angled 3/32" pilot through the brace into the leg, countersink, and drive a #6 x 1 1/4" screw.'])}
{step(3, ['Screw cleat J to the inside of each lower side rail, its top edge 3/4" below the top of the rail.','Drill 1/8" pilots. Use three #8 x 1 1/4" screws.'])}
{step(4, ['Stand one side up. Glue and screw on back apron C, tops flush, inside faces flush.','Add both lower rails E, level with the side rails, and top rail F, flat and flush with the leg\'s front and top.','Close the frame with the other side on a flat floor. Shift the clamps until both diagonals match, then drive the screws.','Leave drawer rail G off for now. Your drill needs the room.'])}
{step(5, ['Lay four planks L bevels up on waxed paper, ends lined up.','Glue the edges and clamp gently. Wipe the grooves clean, and leave it overnight.'])}
{step(6, ['Sand off stray glue. Prime the base, drawer rail G and drawer front M, then give them two thin coats of paint. Tape the ends of G so they stay bare for glue.','Stain the top and slats K. Wipe off the extra. When dry, add two clear coats on <b>every</b> side, so the top stays flat.','<b>Oily stain rags can catch fire on their own.</b> Dry them flat outdoors before you bin them.'])}
{step(7, ['Draw a level line on the inside of each side apron, 2 5/8" up from its bottom edge, and on across the front leg.','Center a slide on the line, its front end 3/4" behind the front of the leg. Use the slide\'s own screws.'])}
{step(8, ['Lay the top face down on a blanket. Set the base on it upside down, with 1" of top showing all round.','Through the two holes in rail F, drill 1/8" pilots. Tape the bit 1 1/8" from its tip so it cannot break through the top. Drive two pocket screws.','Hook two clips in the back slot and one in each side slot, 1/16" short of fully home, so the top can move with the seasons. Drill 1/2" deep pilots and use a hand screwdriver.','Glue stop block R to the top, centered and tight behind rail F. Use the same taped bit, then two #8 x 1 1/4" screws.'])}
{step(9, ['Glue and screw in drawer rail G, pocket holes down, flush with the leg fronts and the bottom of the aprons.','Turn the stand upright. Lay in five slats K, 3/16" apart.','From below, drill 3/32" pilots through the cleats, clear of their screws. Drive one #6 x 1 1/4" screw into each slat end.'])}
{step(10, ['Glue the box front and back P into the rabbets of one side N. Slide bottom Q in dry, with no glue. Add the other side.','Drill 1/16" pilots and tap two 1" nails into each corner. Clamp until the diagonals match.'])}
{step(11, ['Pull the inner part off each slide. Screw it to the box side, centered top to bottom, front ends flush. Slide the box in until it clicks.','Hold drawer front M in place with double-sided tape and an even 1/8" gap all round. From inside, drill 3/32" pilots and drive two #8 x 1" screws.','Drill two 3/16" holes for the pull, 3" apart and centered, through both layers with scrap clamped behind. Bolt it on. Shorten the screws if they bottom out.'])}
{step(12, ['Close the drawer, then open it about 8". Hold tab S inside the back, centered, its bottom edge 1 7/8" above the bottom of the box.','Drill 3/32" pilots and drive two #8 x 1" screws by hand.','Open the drawer gently. It should stop at 8 3/4". To take it out later, remove the tab first.'])}
{step(13, ['Screw the bracket to the middle of the back apron, 2 1/4" below its top edge, with the kit\'s short screws. Pilot only 1/2" deep.','Find a stud beside the bed. Fix the wall bracket into it with the #10 x 2 1/2" screw, just below the height of the first bracket. A drywall anchor will not do.','Thread the strap, pull it snug, and tug to test. Do not sit or lean on the drawer.'])}
<p>Put heavy things on the shelf, not in the drawer. This design has not been load or tip tested on a built nightstand.</p>''']
import re; sections = [re.sub(r'(\d) (\d+/\d+")', r'\1&nbsp;\2', s) for s in sections]   # keep fractions on one line
pdf(TITLE, sections, f'{OUT}/plan.pdf', tmp); print(' pdf ok', tmp)
