"""Tall five-drawer farmhouse dresser, one drawer wide, in 3/4" red oak, made to match the nightstands.
Run: python dresser.py [output folder] [--check] [--sketch]"""
import sys, tempfile, os, math, re
from wplib import *
args = [a for a in sys.argv[1:] if not a.startswith('--')]
OUT = args[0] if args else os.path.join(HERE, '..', 'farmhouse-dresser'); TITLE = 'Tall Farmhouse Dresser'
os.makedirs(OUT, exist_ok=True); tmp = tempfile.mkdtemp()
BW, BL, T = 5.5, 96, .75      # your oak boards: width, length, thickness
# case: legs end at x = +-16, y = +-9. x runs left to right, the front is negative y, z is up from the floor
LX = 16; ZT = 48.75; ZB = 4.5; XI = LX-2.25     # half width, top of the case, bottom of the rails, inside face of the sides
ROWS = [(8.0, 8.5, 7), (17.25, 8.5, 7), (26.5, 7, 5.5), (34.25, 7, 5.5), (42.0, 6, 4.5)]    # opening bottom, opening height, drawer box height
GRP = [0, 0, 1, 1, 2]; NAMES = ('Bottom', 'Middle', 'Top')      # rows that share part sizes
OH = ZT-ZB-5; BRW = 1.75; ph = math.radians(17)          # X brace opening: height, brace width, lean from vertical
for _ in range(60): ph = math.atan((13.5 - BRW/math.cos(ph))/OH)
EN = BRW/math.cos(ph); BLEN = OH/math.cos(ph) + BRW*math.tan(ph); assert BLEN < 41.9
XZ = (ZB+2.5,)      # bottom of the X opening
def S(nm, L, W, t, qty, mat, src, note='', **k): return dict(name=nm, dim=(L, W, t), qty=qty, mat=mat, src=src, note=note, **k)
oak = lambda nm, L, W, q, note='', **k: S(nm, L, W, T, q, 'black', '3/4 oak', note, **k)
fin = lambda *d: dict(env=d, fin=d)
stock = {
 'A': oak('Leg layer', 50, BW, 6, 'Glue in threes. Each stack makes 2 legs, 2 1/4 x 2 1/4 x 48 3/4"', n=4, **fin(ZT, 2.25, 2.25)),
 'B': oak('Long rail', 27.5, 3.5, 3, 'Bottom front, bottom back, top back'), 'C': oak('Top front rail', 27.5, 2.25, 1, 'Lies flat'), 'D': oak('Drawer rail', 27.5, 1.5, 4, 'Lies flat'),
 'E': oak('Side trim', 13.5, 2.5, 4), 'F': oak('X brace', 42, BRW, 4, 'Cut long, trimmed to fit', env=(OH, 13.5, T)),
 'G': oak('Bottom front strip', 28.25, 4.375, 4, 'Glue in pairs. Trim to 8 1/4 x 27 1/4"', n=2, **fin(27.25, 8.25, T)), 'H': oak('Middle front strip', 28.25, 3.5, 4, 'Glue in pairs. Trim to 6 3/4 x 27 1/4"', n=2, **fin(27.25, 6.75, T)),
 'J': oak('Top front strip', 28.25, 3, 2, 'Glue as a pair. Trim to 5 3/4 x 27 1/4"', n=1, **fin(27.25, 5.75, T)), 'K': oak('Top plank layer', 35, BW, 8, 'Glue in pairs. Each pair makes 1 plank, 1 1/4 x 5 x 34"', n=4, **fin(34, 5, 1.25)),
 'L': S('Side panel', 44.25, 13.5, T, 2, 'black', '3/4 ply', 'Clip slot'), 'M': S('Back', 44.25, 31.5, .25, 1, 'black', '1/4 ply')}
for g in range(3):
    bh = ROWS[GRP.index(g)][2]; q = 2*GRP.count(g)
    stock['NPQ'[g]] = S(f'{NAMES[g]} drawer side', 16, bh, .5, q, 'birch', '1/2 ply'); stock['RST'[g]] = S(f'{NAMES[g]} box end', 26, bh, .5, q, 'birch', '1/2 ply', 'Box front and back')
stock['U'] = S('Drawer bottom', 25.9375, 15.4375, .25, 5, 'birch', '1/4 ply'); stock = {k: stock[k] for k in 'ABCDEFGHJKLMNPQRSTU'}
P = []
def put(s, o, z, x): return s.moved(cq.Location(cq.Plane(origin=o, xDir=x, normal=z)))
def add(k, s, step, ex=(0,0,0), tag='', mat=None): P.append(Part(k, s, step, mat or stock[k]['mat'], ex, tag))
def rod(a, b, d): v = cq.Vector(*b)-cq.Vector(*a); return cq.Solid.makeCylinder(d/2, v.Length, cq.Vector(*a), v)
def board(L, H, left=(), right=None):   # pocket holes on the +z face; heights measured from the y = 0 edge
    b = box(-L/2, L/2, 0, H, 0, T)
    for s, ys in ((-1, left), (1, left if right is None else right)):
        for y in ys: b = b.cut(rod((s*(L/2-.55), y, .5224), (s*(L/2-2.6), y, 1.0717), .375)).cut(rod((s*(L/2+.1), y, .3482), (s*(L/2-.7), y, .5626), 5/32))
    return b.Solids()[0]
def leg(sx, sy):
    w = [(2.25, 4.5), (1.5, 0), (1.5, -1), (4, -1), (4, 4.5)]
    b = cut(box(0, 2.25, 0, 2.25, 0, ZT), cq.Workplane('XZ').polyline(w).close().extrude(-4).translate((0, -.5, 0)).val(), prism_x(w, -1, 4))
    b = cq.Workplane(obj=b).edges(cq.selectors.NearestToPointSelector((0, 0, 14))).chamfer(.125).val()
    if sx > 0: b = b.mirror('YZ')
    if sy > 0: b = b.mirror('XZ')
    return b.translate(cq.Vector(sx*LX, sy*9, 0))
X, Y, Z = (1,0,0), (0,1,0), (0,0,1); neg = lambda v: tuple(-c for c in v)
PH = {'L': (2.5, 13, 24, 35, 42), 'B': (.75, 2.75), 'C': (.6, 1.65), 'D': (.4, 1.1)}
for sx in (-1, 1):
    o = sx*16; nx, ay = (neg(X), neg(Y)) if sx > 0 else (X, Y); tg = 'l' if sx < 0 else 'r'; xo = lambda a: sx*(LX-a)
    for sy in (-1, 1): add('A', leg(sx, sy), 1, (o, sy*7, 0), tg)
    add('L', put(cut(board(13.5, 44.25, PH['L']), box(-9, 9, 43.6875, 43.8125, .375, 1)), (xo(1.5), 0, ZB), nx, ay), 1, (o, 0, 0), tg)
    for z in (ZB, ZT-2.5): add('E', box(*sorted((xo(1.5), xo(.75))), -6.75, 6.75, z, z+2.5), 2, (o+sx*10, 0, 0), tg)
    for zb in XZ:
        st = lambda m: [(m*y, z+zb) for y, z in ((-6.75, 0), (-6.75+EN, 0), (6.75, OH), (6.75-EN, OH))]
        for m in (1, -1):
            half = sorted((xo(1.125), xo(1.5 if m == 1 else .75)))
            add('F', cut(prism_x(st(m), *sorted((xo(1.5), xo(.75)))), prism_x(st(-m), *half)), 2, (o+sx*(14 if m == 1 else 10), 0, 0), tg)
lr = board(27.5, 3.5, PH['B'])
add('B', put(lr, (0, -9, ZB), Y, neg(X)), 3, (0, -12, 0), 'f'); add('B', put(lr, (0, 9, ZB), neg(Y), X), 3, (0, 16, 0), 'b'); add('B', put(lr, (0, 9, ZT-3.5), neg(Y), X), 3, (0, 16, 0), 't')
c = board(27.5, 2.25, PH['C'])
for x in (-11, -4, 4, 11): c = c.cut(cyl((x, 1.125, -.1), 3/32, 1))
add('C', put(c, (0, -9, ZT-.75), Z, X), 3, (0, -4, 7))
for z0, oh, bh in ROWS[:-1]: add('D', put(board(27.5, 1.5, PH['D']), (0, -9, z0+oh+.75), neg(Z), neg(X)), 4, (0, -12, 0))
for i in range(4): add('K', cq.Workplane('XY').box(34, 5, 1.25, centered=(True, False, False)).faces('>Z').edges().chamfer(.125).val().translate(cq.Vector(0, -10+5*i, ZT)), 5, (0, (i-1.5)*2, 18))
for sx in (-1, 1):
    for r, (z0, oh, bh) in enumerate(ROWS):
        zc = z0+.5+bh/2; w = lambda a, b, u, v: box(*sorted((sx*(XI-a), sx*(XI-b))), -8.25, 7.75, zc+u, zc+v)
        add('Drawer slide', fuse(w(0, .05, -.88, .88), w(0, .36, .83, .88), w(0, .36, -.88, -.83), w(.05, .5, -.52, .52)), 7, (sx*16, 0, 0), mat='metal')
clip = cut(cq.Workplane('YZ').polyline([(-1, 0), (-1, -.0625), (-.3125, -.0625), (-.3125, -.5), (.25, -.5), (.25, -.4375), (-.25, -.4375), (-.25, 0)]).close().extrude(.75).translate((-.375, 0, 0)).val(), cyl((0, -.65, -.1), 3/32, .2))
for sx in (-1, 1):
    for y in (-5, 0, 5): add('Tabletop clip', put(clip, (sx*XI, y, ZT), Z, Y if sx < 0 else neg(Y)), 8, (sx*2, 0, 10), mat='metal')
add('M', box(-LX+.25, LX-.25, 9, 9.25, ZB, ZT), 9, (0, 26, 0))
def _pull():     # simple cup shape: a half dome, hollow and open below
    d = lambda w, r: cq.Workplane('XY').moveTo(-w, 0).lineTo(-w, .15).threePointArc((0, r), (w, .15)).lineTo(w, 0).close().revolve(360, (0, 0, 0), (1, 0, 0)).val()
    return fuse(cut(d(1.85, .9), d(1.77, .81), box(-3, 3, -2, 2, -2, 0), box(-3, 3, 0, 2, -2, 2)), box(-2, 2, -.08, 0, 0, 1))
PULL = _pull()
def pull(x, z): return PULL.translate(cq.Vector(x, -9, z-.5))
for r, (z0, oh, bh) in enumerate(ROWS):
    g = GRP[r]; ks, ke, kf = 'NPQ'[g], 'RST'[g], 'GHJ'[g]; zb = z0+.5; tg = str(r); e = (0, -38, (r-4)*6)
    for s in (-1, 1):
        a = lambda u, v: sorted((s*u, s*v))
        add(ks, cut(box(*a(13.25, 12.75), -8.25, 7.75, zb, zb+bh), box(*a(13, 11), -9, 9, zb+.25, zb+.5), box(*a(13, 11), -8.25, -7.75, 0, 60), box(*a(13, 11), 7.25, 7.75, 0, 60)), 10, e, tg)
    add(ke, cut(box(-13, 13, -8.25, -7.75, zb, zb+bh), box(-14, 14, -8, -7, zb+.25, zb+.5)), 10, e, tg); add(ke, cut(box(-13, 13, 7.25, 7.75, zb, zb+bh), box(-14, 14, 7, 7.5, zb+.25, zb+.5)), 10, e, tg)
    add('U', box(-12.96875, 12.96875, -7.96875, 7.46875, zb+.25, zb+.5), 10, e, tg)
    fz = z0+oh/2; add(kf, cq.Workplane('XY').box(27.25, .75, oh-.25).faces('<Y').edges().chamfer(.125).val().translate(cq.Vector(0, -8.625, fz)), 11, (0, -54, e[2]), tg)
    for x in (-7, 7): add('Cup pull', pull(x, fz), 11, (0, -58, e[2]), tg, mat='bronze')
for x in (-8, 8): add('Anti-tip bracket', fuse(box(x-1, x+1, 9.25, 9.3125, 46.6, 47.4), box(x-.4, x+.4, 9.3125, 9.5, 46.7, 47.3)), 12, (0, 30, 0), mat='metal')

# ---------- cut layouts: crosscut each board into blanks, then rip the blanks ----------
H_ = lambda *k: ('H', list(k)); V_ = lambda *k: ('V', [(stock[a]['dim'][0], a) for a in k])
SEG = {'A': (50, 'A', 6), 'K': (35, 'K', 8), 'FF': (42, H_((BRW, 'F'), (BRW, 'F')), 2), 'BD': (27.5, H_((3.5, 'B'), (1.5, 'D')), 3), 'JC': (28.25, H_((3, 'J'), (2.25, V_('C'))), 1), 'JD': (28.25, H_((3, 'J'), (1.5, V_('D'))), 1),
 'H': (28.25, H_((3.5, 'H')), 4), 'G': (28.25, H_((4.375, 'G')), 4), 'EE': (13.5, H_((2.5, 'E'), (2.5, 'E')), 2)}
sg = {k: {'dim': (v[0], BW, T), 'qty': v[2]} for k, v in SEG.items()}
packed, _ = pack1d(sg, list(sg), BL, tries=1500); packed.sort(key=lambda b: ('A' not in b, 'K' not in b, b))
boards = [sheet(('V', [(.375, None)] + [SEG[k][:2] for k in b]), (BL, BW)) for b in packed]; NB = len(boards)
LB = math.ceil(sum((v[0]+KERF)*v[2] for v in SEG.values())/(BL-.5+KERF))
s34 = sheet(('V', [(44.25, H_((13.5, 'L'), (13.5, 'L')))]), (48, 48))
c1 = lambda k: H_(*[(7, k[0])]*4, *[(5.5, k[1])]*2, (4.5, k[2])); c2 = lambda k: H_(*[(5.5, k[1])]*2, (4.5, k[2]))
s12 = sheet(('V', [(26, c1('RST')), (26, c2('RST')), (16, c1('NPQ')), (16, c2('NPQ'))]))
s14 = sheet(('V', [(31.5, H_((44.25, 'M'))), (25.9375, H_(*[(15.4375, 'U')]*3)), (25.9375, H_(*[(15.4375, 'U')]*2))]))
log = check(P, stock, [], boards + [s34, s12, s14]); W = weight(P)
print('DRESSER', NB, 'oak boards; by length alone at least', LB, packed, '\n', '\n '.join(log), '\n weight', W, 'brace', round(math.degrees(ph), 1), round(BLEN, 2))
isdr = lambda p: p.step in (10, 11)
for tag in {p.tag for p in P if isdr(p)}:      # pull each drawer out 14": nothing may collide
    for p in [p for p in P if isdr(p) and p.tag == tag]:
        for dy in (-7, -14):
            q = p.solid.translate(cq.Vector(0, dy, 0))
            a = Part('', q, 0).bb()
            for b in P:
                if b.key == 'Drawer slide' or (isdr(b) and b.tag == tag): continue
                c = b.bb()
                if all(a[2*k] < c[2*k+1]-1e-3 and c[2*k] < a[2*k+1]-1e-3 for k in range(3)): assert q.intersect(b.solid).Volume() < 1e-3, ('drawer hits', p.key, b.key)
print(' all five drawers slide out clear')
if '--check' in sys.argv: sys.exit()

# ---------- Excalidraw sketch: front, side and drawer views, drawn from the same numbers as the model ----------
sk = Sketch(); BK, WD, RL = '#868e96', '#ffec99', '#ced4da'
sk.view(330, 780, 'title'); sk.text(-17, 60, 'Tall Farmhouse Dresser: 34 x 20 x 50 in, 3/4" red oak, painted black', 32, align='left')
sk.text(-17, 57, 'Edit freely. The PDF plan has the exact cut list and steps; changes here do not update it.', 18, '#868e96', align='left')
def foot(u, s, w=2.25): return [(u, ZT), (u+s*w, ZT), (u+s*w, 4.5), (u+s*1.5, 0), (u, 0), (u, ZT)]
sk.view(330, 780, 'front'); sk.text(0, -7, 'FRONT', 24)
for s_ in (-1, 1): sk.line(foot(s_*LX, -s_), BK)
sk.rect(-17, 17, ZT, 50, BK); sk.rect(-XI, XI, ZT-.75, ZT, RL); sk.rect(-XI, XI, ZB, 8, RL)
for z0, oh, bh in ROWS:
    if z0+oh < ZT-1: sk.rect(-XI, XI, z0+oh, z0+oh+.75, RL)
    sk.rect(-XI+.125, XI-.125, z0+.125, z0+oh-.125, BK); sk.dim('v', z0, z0+oh, 18)
    for x in (-7, 7): sk.rect(x-1.85, x+1.85, z0+oh/2-.5, z0+oh/2+.5, '#343a40')
sk.dim('h', -17, 17, 52); sk.dim('h', -LX, LX, -2.6); sk.dim('h', -XI, XI, 1.6); sk.dim('v', 0, 50, -22); sk.dim('v', 0, ZB, 18); sk.dim('v', ZB, 8, 18)
sk.view(850, 780, 'side'); sk.text(0, -7, 'SIDE (front at left)', 24)
for s_ in (-1, 1): sk.line(foot(s_*9, -s_), BK)
sk.rect(-10, 10, ZT, 50, BK); sk.rect(-6.75, 6.75, ZB, ZT, '#e9ecef'); sk.rect(9, 9.25, ZB, ZT, WD)
for z in (ZB, ZT-2.5): sk.rect(-6.75, 6.75, z, z+2.5, RL); sk.dim('v', z, z+2.5, 12)
for zb in XZ:
    for m in (-1, 1): q = [(m*y, z+zb) for y, z in ((-6.75, 0), (-6.75+EN, 0), (6.75, OH), (6.75-EN, OH))]; sk.line(q+q[:1], BK)
    sk.dim('v', zb, zb+OH, 12)
sk.dim('h', -10, 10, 52); sk.dim('h', -9, 9, -2.6); sk.dim('h', -6.75, 6.75, 1.6)
sk.view(1330, 780, 'drawers'); sk.text(0, -7, 'DRAWERS (cut from front to back, 16" slides)', 24)
sk.rect(-10, 10, ZT, 50, BK); sk.rect(-9, -6.75, ZT-.75, ZT, RL); sk.rect(-9, -8.25, ZB, 8, RL); sk.rect(8.25, 9, ZB, 8, RL); sk.rect(8.25, 9, ZT-3.5, ZT, RL); sk.rect(9, 9.25, ZB, ZT, WD)
for r, (z0, oh, bh) in enumerate(ROWS):
    if r < 4: sk.rect(-9, -7.5, z0+oh, z0+oh+.75, RL)
    zb = z0+.5; sk.rect(-9, -8.25, z0+.125, z0+oh-.125, BK); sk.rect(-8.25, 7.75, zb, zb+bh, WD); sk.rect(-8, 7.5, zb+.25, zb+.5, '#fab005'); sk.rect(-8.25, 7.75, zb+bh/2-.88, zb+bh/2+.88, '#adb5bd', strokeStyle='dashed')
    sk.text(16, zb+bh/2, f'{NAMES[GRP[r]].lower()} box', 18, align='left'); sk.dim('v', zb, zb+bh, 11)
sk.view(330, 980, 'notes'); sk.text(-17, -1, 'Anchor to two wall studs before loading. Open one drawer at a time.', 22, '#c92a2a', align='left')
for i, (c_, t_) in enumerate(((BK, 'painted oak'), (RL, 'oak rails and trim'), (WD, 'plywood'), ('#adb5bd', 'drawer slide'))): sk.rect(-17+i*20, -15+i*20, -6, -4, c_); sk.text(-14+i*20, -5, t_, 18, align='left')
sk.save(f'{OUT}/farmhouse-dresser.excalidraw'); print(' Excalidraw elements', len(sk.el))
if '--sketch' in sys.argv: sys.exit()

# ---------- viewer, CAD, renders, PDF ----------
STEPS = ['Build the two sides', 'Add the trim and X braces', 'Join the sides', 'Fit the drawer rails', 'Glue up the top', 'Paint it black', 'Mount the drawer slides', 'Fasten the top', 'Fit the back', 'Build five drawer boxes', 'Hang the drawers, fronts and pulls', 'Anchor it to the wall']
viewer(TITLE, P, stock, STEPS, f'{OUT}/3d-viewer.html', {'Drawer slide': 'Drawer slide, 16" full extension, side mount', 'Tabletop clip': 'Tabletop Z clip', 'Cup pull': 'Cup pull, 3" between screws', 'Anti-tip bracket': 'Anti-tip bracket'}); print(' CAD solids', cad(P, stock, f'{OUT}/farmhouse-dresser'))
O = (0, 0, 0); ISO = (.6, -1.25, .5); INS = (1.1, -.8, .45); full = [(p, COL[p.mat], O, 1) for p in P]
RAW = lambda p: COL['oak'] if stock.get(p.key, {}).get('src', '').endswith('oak') else COL['birch'] if p.mat == 'black' else COL[p.mat]
raw = [(p, RAW(p), O, 1) for p in P]
hs = [(p, COL[p.mat], (0, -11, 0) if isdr(p) and p.tag == '3' else O, 1) for p in P] + [(Part('x', box(*sorted((s*13.3, s*13.7)), -19, -8.25, 37.1, 37.9), 0, 'metal'), COL['metal'], O, 1) for s in (-1, 1)]
_, sz = render(f'{tmp}/hero.png', hs, (.75, -1.2, .4), (1800, 2000)); hero = fig(f'{tmp}/hero.png', sz, style='max-width:4in;margin:0 auto')
def stepimg(n, sel, new=None, view=ISO):
    new = new or (lambda p: p.step == n)
    _, s = render(f'{tmp}/s{n}.png', [(p, (RAW(p) if n < 6 else COL[p.mat]) if new(p) else COL['old'], O, 1) for p in P if sel(p)], view, (1100, 1100)); return fig(f'{tmp}/s{n}.png', s, style=f'max-width:{1.15 if n < 3 else 2.2 if n in (5, 10) else 1.2}in;margin:0 auto')
upto = lambda n, *no: (lambda p: p.step <= n and p.step not in no); OUTV = (-1.2, -.7, .4)
im = {1: stepimg(1, lambda p: p.step == 1 and p.tag == 'l', view=INS), 2: stepimg(2, lambda p: p.step <= 2 and p.tag == 'l', view=OUTV), 3: stepimg(3, upto(3)), 4: stepimg(4, upto(4)), 5: stepimg(5, lambda p: p.step == 5), 6: stepimg(6, upto(5), lambda p: True),
 7: stepimg(7, upto(7, 5)), 8: stepimg(8, upto(8), view=(.5, -1.1, -.8)), 9: stepimg(9, upto(9), view=(.6, 1.2, .5)), 10: stepimg(10, lambda p: p.step == 10 and p.tag == '0', view=(.6, -1.1, .9)), 11: stepimg(11, upto(11)), 12: stepimg(12, upto(12), view=(.6, 1.2, .5))}
PICK = {'A': (2, .5, .5, .2), 'B': (2, .2, .5, .5), 'C': (0, .8, .5, .5), 'D': (3, .8, .5, .5), 'E': (3, .5, .5, .5), 'F': (2, .5, .15, .13), 'G': (0, .85, 0, .5), 'H': (0, .85, 0, .5), 'J': (0, .85, 0, .5), 'K': (0, .3, .5, 1), 'L': (1, .5, .75, .6), 'M': (0, .85, .5, .9),
 'N': (3, .5, .6, .5), 'P': (3, .5, .6, .5), 'Q': (1, .5, .6, .5), 'R': (2, .93, 0, .5), 'S': (2, .93, 0, .5), 'T': (0, .93, 0, .5), 'U': (4, .4, .5, 1)}
mk, kk = [], []
for k in stock:
    i, fx, fy, fz = PICK[k]; p = [p for p in P if p.key == k][i]; b = p.bb(); kk.append(k); mk.append((b[0]+(b[1]-b[0])*fx+p.ex[0], b[2]+(b[3]-b[2])*fy+p.ex[1], b[4]+(b[5]-b[4])*fz+p.ex[2]))
pts, sz = render(f'{tmp}/ex.png', [(p, RAW(p), p.ex, 1) for p in P], (.7, -1.1, .65), (2100, 2300), marks=mk); exf = fig(f'{tmp}/ex.png', sz, callouts(pts, kk, 26), 'Exploded view. Letters match the cut list. Shown unpainted.', style='max-width:6.3in;margin:0 auto')
front = drawing(tmp, 'front', full, 'front', (-24, 24, -7, 57), [('h', -17, 17, 53), ('h', -LX, LX, -3), ('h', -XI, XI, 2), ('v', 0, 50, -20), ('v', 0, ZB, 19)]+[('v', z, z+o, 19) for z, o, b in ROWS], 'Front view. The figures on the right are drawer openings.', ppi=20, fs=30)
sidev = drawing(tmp, 'side', raw, 'side', (-18, 18, -7, 57), [('h', -10, 10, 53), ('h', -9, 9, -3), ('h', -6.75, 6.75, 2), ('v', 0, ZT, -14), ('v', 0, ZB, 12.5)]+[('v', z, z+OH, 12.5) for z in XZ], 'Right side, front at left. Shown unpainted.', ppi=20, fs=30)
cutp = []
for p in P:
    s = p.solid.intersect(box(0, 12, -20, 20, -1, 60))
    if s.Volume() > 1e-6: cutp.append((Part(p.key, s, 0, p.mat), RAW(p), O, 1))
sec = drawing(tmp, 'sec', cutp, 'side', (-17, 17, 3, 54), [('h', -8.25, 7.75, 52)]+[('v', z+.5, z+.5+b, 12) for z, o, b in ROWS]+[('v', z, z+o, -12.5) for z, o, b in ROWS], 'Cut through the drawers, seen from the side. Left: openings. Right: drawer box heights.', ppi=20, fs=30)
L0 = Part('A', leg(-1, -1).translate(cq.Vector(LX, 9, 0)).intersect(box(-1, 4, -1, 4, -1, 7)), 0, 'oak'); legd = drawing(tmp, 'leg', [(L0, COL['oak'], O, 1)], 'front', (-3, 6.5, -2.6, 9), [('h', 0, 2.25, 7.6), ('h', 0, 1.5, -1.7), ('v', 0, 4.5, 3.8)], 'A, foot. Both inside faces taper the same way.', ppi=40, fs=32)
gb = [(Part('F', p.solid.translate(cq.Vector(0, 6.75, -XZ[0])), 0, 'oak'), COL['oak'], O, 1) for p in P if p.key == 'F' and p.tag == 'r'][:2]
brc = drawing(tmp, 'brace', gb, 'side', (-4, 19, -3.5, 41), [('h', 0, 13.5, -1.8), ('v', 0, OH, 15.6)], 'F, one pair of braces, half lapped flush.', ppi=26, fs=32)
dbt = drawing(tmp, 'dbox', [(p, COL[p.mat], O, 1) for p in P if p.step == 10 and p.tag == '0'], 'top', (-17, 17, -12, 10.5), [('h', -13.25, 13.25, -10.3), ('h', -12.75, 12.75, 1), ('v', -8.25, 7.75, 15), ('v', -7.75, 7.25, -6)], 'Drawer box from above. All five share this footprint.', ppi=26, fs=32)
def step(n, xs): return f'<div class="step" style="grid-template-columns:2.3in 1fr"><div>{im[n]}</div><div><h3>{n}. {STEPS[n-1]}</h3>{ol(xs)}</div></div>'
nk = lambda k: sum(p.key == k for p in P)
buy = table(['Qty', 'Item', 'For'], [[NB, f'3/4" red oak, {inch(BW)} wide, 8 ft long. Have two more on hand for knots and splits.', 'Legs, rails, trim, drawer fronts, top'], [1, '3/4" plywood, 4 x 4 ft half sheet', 'Side panels'], [1, '1/2" birch plywood, 4 x 8 ft', 'Drawer boxes'], [1, '1/4" plywood, 4 x 8 ft', 'Back, drawer bottoms']])
hw = table(['Qty', 'Item', 'Use'], [[52, '1 1/4" fine-thread pocket screws', 'Case'], [32, '#8 x 1 1/4" flat-head screws', 'Trim, X braces, top'], [20, '#8 x 1" flat-head screws', 'Drawer fronts'], [30, '#6 x 5/8" screws', 'Back'], [40, '1" brads or finish nails', 'Drawer boxes'], [nk('Tabletop clip'), 'Tabletop Z clips with #8 x 5/8" screws', 'Top'], ['5 pairs', '16" full-extension side-mount drawer slides, rated 75 lb or more', 'Drawers'], [nk('Cup pull'), 'Cup pulls, 3" between screws, with 8-32 x 1 1/2" screws', 'Drawers'], [2, 'Furniture anti-tip kits rated for a dresser this heavy, with screws at least 2 1/2" long for the studs', 'Wall']])
pk = table(['Part', 'Hole centers', 'Which face'], [['L side panel, both long edges', '2 1/2", 13", 24", 35" and 42" up from the bottom', 'Inside, the face with the clip slot'], ['B long rails, each end', '3/4" and 2 3/4" from the bottom edge', 'Back of the front rail, inside of the back rails'], ['C top front rail, each end', '5/8" and 1 5/8" from the front edge', 'Top, hidden under the tabletop'], ['D drawer rails, each end', '3/8" and 1 1/8" from the front edge', 'Underside']])
sections = [
f'''<h1>{TITLE}</h1><p>One drawer wide and five drawers high, with a thick plank top, tapered legs and one large X brace on each side, made to match the nightstands. The frame, drawer fronts and top are 3/4" red oak. The side panels, back and drawer boxes are plywood.</p>{hero}
<div class="facts"><div><b>34 x 20 x 50 in</b>width, depth, height</div><div><b>5 drawers</b>25 1/2 x 15 in inside</div><div><b>4 1/2, 5 1/2 and 7 in</b>drawer box heights</div><div><b>about {W} lb</b>wood, before hardware</div></div>
<div class="box"><b>A tall dresser can tip over and kill a child.</b> Anchor it to two wall studs before you put anything in it (step 12). Open one drawer at a time, keep the heaviest things in the bottom drawers, and never let anyone climb on it.</div>
<h3>Before you start</h3><p>Allow about 3 ft clear in front for open drawers. The dresser takes two people to lift. This design has not been load or tip tested. Do not use it as a changing table or a TV stand.</p>''',
f'<h2>Lumber and hardware</h2>{buy}<p>Measure your plywood. It is often a little thinner than its label. Cut the drawer grooves to fit the real sheet, and measure each drawer opening before you cut the boxes: the box should be 1" narrower than its opening.</p>{hw}<div class="two"><div><h3>Finish and supplies</h3>'+ul(['Wood glue, 32 oz','120 and 220 grit sandpaper','Stain-blocking bonding primer, tinted dark gray, 1 to 2 quarts','Black cabinet enamel, satin, 2 quarts','Clear topcoat, 1 quart, for the drawer boxes','Grain filler, only if you want the black smooth'])+'</div><div><h3>Tools</h3>'+ul(['Miter saw, table saw, band saw, jointer, planer','Router and router table: 1/4" and 1/2" straight bits, 45° chamfer bit','Pocket-hole jig, drill, countersink, 1/16" to 3/16" bits','Ten or more clamps, four of them 36" or longer','Eye, ear and dust protection'])+'</div></div>',
f'<h2>Cut list</h2>'+cut_table(stock).replace("Finished size", "Cut size").replace("3/4 oak", "3/4&nbsp;oak").replace(" ply<", "&nbsp;ply<"),
f'<h2>Exploded view</h2>{exf}', f'<h2>Dimensions</h2><div class="two" style="grid-template-columns:1.33fr 1fr;width:80%;margin:0 auto">{front}{sidev}</div><div style="width:35%;margin:0 auto">{sec}</div>',
f'<h2>Cut diagrams: oak boards</h2><p>Drawn for boards {inch(BW)} wide and 8 ft long, with 1/2" to square one end and a 1/8" kerf at every cut. Crosscut into blanks first, then rip each blank into strips. Widths are drawn larger than scale so the labels fit.</p>{svg_planks(boards)}',
f'<h2>Cut diagrams: plywood</h2><p>Follow the numbered cuts in order.</p><div class="two" style="grid-template-columns:1fr 1.9fr"><div><h3>3/4", 4 x 4 ft: side panels</h3>{svg_sheet(s34, stock)}</div><div><h3>1/4", 4 x 8 ft: back and drawer bottoms</h3>{svg_sheet(s14, stock)}</div></div><h3>1/2", 4 x 8 ft: drawer boxes</h3>{svg_sheet(s12, stock)}',
'<h2>Glue up the thick and wide parts</h2><p>Do this first, so the glue can cure while you cut the rest. Work on waxed paper.</p><div style="display:grid;grid-template-columns:1fr 2.1fr;gap:18pt;align-items:start">'+legd+'<div><h3>Legs A</h3>'+ol(['Glue the six layers into two stacks of three, with clamps every 4". Leave overnight.','Joint one edge. Rip two legs, 2 1/4" wide, from each stack. Trim to 48 3/4".','Turn the faces with glue seams to the sides of the dresser.','On the two inside faces, mark 4 1/2" up from the foot and 1 1/2" of wood left at the floor. Band saw just outside the lines and sand smooth.','Take 1/8" off the outside corner.'])+'</div></div><h3>Top planks K</h3>'+ol(['Glue the eight layers into four pairs, best faces out, with clamps every 6". Leave overnight.','Joint one edge, plane to 1 1/4" from both faces, rip to 5" and trim to 34".','Rout a 1/8" bevel around the top face of each plank, ends first.'])+'<h3>Drawer fronts G, H, J</h3>'+ol(['Joint the meeting edges and glue each pair edge to edge. That gives two bottom fronts, two middle fronts and one top front.','Sand flat. Trim to 27 1/4" long, and 8 1/4", 6 3/4" or 5 3/4" high. Better still, wait and trim each one to its real opening, less 1/4".','Rout a 1/8" bevel around the front face.']),
f'<h2>Shape the parts</h2><div class="two" style="grid-template-columns:1fr 2.6fr;align-items:end;width:86%;margin:0 auto">{brc}{dbt}</div><h3>X braces F</h3>'+ul([f'Draw the {inch(13.5)} x {inch(OH)} rectangle on scrap plywood. Lay two braces corner to corner, then mark the ends and knife-mark the crossing. Make two pairs.',f'Miter the ends at about {round(math.degrees(ph))}°, just outside the lines. Trim to fit later.',f'Cut a half lap 3/8" deep in each, one on the front face and one on the back. The braces cross at a narrow angle, too steep for many miter gauges. Clamp straightedges along your knife lines and rout the laps in light passes.'])+'<h3>Side panels L</h3>'+ul(['Cut a 1/8" slot, 3/8" deep, along the inside face, centered 1/2" below the top edge. The top clips hook into it.'])+'<h3>Drawer parts, 1/2" plywood</h3>'+ul(['<b>N to T:</b> groove 1/4" wide and 1/4" deep, 1/4" up from the bottom edge, inside face. Test the fit in scrap.','<b>N, P, Q:</b> rabbet 1/2" wide and 1/4" deep across both ends, inside face.'])+f'<h2 style="margin-top:14pt">Pocket holes and screw holes</h2>{pk}'+ul(['<b>Top front rail C:</b> four 3/16" holes straight through, 4" and 11" each side of center.']),
'<h2>Assembly</h2>'+step(1, ['Lay two legs A outside face down, tapers facing each other. Rest panel L on two 3/4" scraps, so its inside face is flush with the inside of the legs.','Set the panel flush with the leg tops, slot at the top. Its bottom edge lands 4 1/2" up from the feet.','Glue and drive five pocket screws into each leg. Build a mirror-image pair.'])
+step(2, [f'Turn the side over. Glue trim E to the panel at the top and the bottom, {inch(OH)} apart.','Trim the braces F until they drop into the space between. Lap one over the other and glue.','From inside the case, drive #8 x 1 1/4" screws through the panel: three into each trim, four into each brace. Drill 1/8" pilots, 1 1/8" deep, so nothing pokes through the front.'])
+step(3, ['With a helper, stand both sides up on a flat floor. Glue and screw the front bottom rail B between the legs, flush with their fronts and level with the panel bottoms.','Add the back bottom rail B, and the back top rail B with its top flush with the leg tops. Both are flush with the backs of the legs.','Add the top front rail C, flat, flush with the front and top. Measure both diagonals and shift the clamps until they match before you drive the last screws.'])
+step(4, ['Work from the bottom up. Glue and screw the four drawer rails D between the front legs, holes down and fronts flush.','Cut two pairs of spacers from scrap, 8 1/2" and 7" tall. Use the tall pair for the two lowest openings and the short pair for the next two. The top opening should then measure 6".','Check that each opening is square.'])
+step(5, ['Lay the four planks K bevels up on waxed paper, ends lined up.','Glue the edges and clamp gently, with cauls across to keep the top flat. Leave overnight.'])
+step(6, ['Oak grain shows through paint. Leave it, or use grain filler for a smooth look. Test on scrap.','Sand off stray glue. Prime the case, top, drawer fronts and the back M, then sand lightly.','Brush on two or three thin coats of black. Paint the top on <b>every</b> side so it stays flat, with one extra coat on its upper face.','Let the paint harden for as long as the can says. If any product is oil-based, dry its rags flat outdoors: <b>they can catch fire on their own.</b>'])
+step(7, ['Mark a level line on each side wall for every slide. Measured up from the bottom of each opening, the center line is <b>4"</b> for the two bottom drawers, <b>3 1/4"</b> for the two middle ones and <b>2 3/4"</b> for the top.','Set each slide 3/4" behind the front face of the legs. Drill 5/64" pilots and use the slide\'s own screws. A plywood spacer under the slide makes both sides match.'])
+step(8, ['Set the top on the case, with 1" showing all round.','Through the four holes in rail C, drill 1/8" pilots with the bit taped at 1 1/8". Drive #8 x 1 1/4" screws. This holds the front edge still.','Hook three clips into each side slot, at the middle and 5" each way, and screw them to the top. They let the oak move about 1/4" over a year.'])
+step(9, ['Check that the case is square. Set back M against the legs and rails, 1/4" in from each side.','Drill pilots and drive #6 x 5/8" screws every 6" all round. The back keeps the case from racking, so do not leave it off.'])
+step(10, ['Glue the box ends into the rabbets of one side. Slide bottom U in dry, and add the other side.','Drive two 1" brads into each corner. Clamp until the diagonals match.','Give the boxes one or two clear coats.'])
+step(11, ['Screw the inner part of each slide to the box side, centered top to bottom, front ends flush. Slide the boxes in.','Hold each front in place with double-sided tape and an even 1/8" gap. From inside, drill 1/8" pilots and drive four #8 x 1" screws.','Drill two 3/16" holes, 3" apart, for each pull. The pulls sit 7" each side of the drawer\'s center.'])
+step(12, ['Find two studs. Screw both anti-tip brackets through the back into the <b>top back rail B</b>, not into the thin plywood alone. Drill 1/8" pilots, and stay under 7/8" deep.','Fix the wall brackets into the studs with screws at least 2 1/2" long. Drywall anchors will not do.','Thread the straps, pull them snug and tug hard to test. Only then load the drawers.'])]
sections = [re.sub(r'(\d) (\d+/\d+")', r'\1&nbsp;\2', s) for s in sections]
pdf(TITLE, sections, f'{OUT}/plan.pdf', tmp); print(' pdf ok', tmp)
