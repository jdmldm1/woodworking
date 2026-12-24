"""Six-drawer farmhouse dresser in 3/4" red oak, made to match the nightstands.
Run: python dresser_wide.py [output folder] [--check]"""
import sys, tempfile, os, math, re
from wplib import *
args = [a for a in sys.argv[1:] if not a.startswith('--')]
OUT = args[0] if args else os.path.join(HERE, '..', 'archive', 'farmhouse-dresser-wide'); TITLE = 'Farmhouse Dresser'
os.makedirs(OUT, exist_ok=True); tmp = tempfile.mkdtemp()
BW, BL, T = 5.5, 96, .75      # your oak boards: width, length, thickness
# case: legs end at x = +-29, y = +-9. x runs left to right, the front is negative y, z is up from the floor
ZT = 32.75; ZB = 4.5; XI = 26.75     # top of the case, bottom of the rails, inside face of the sides
ROWS = [(8.0, 8.5, 7), (17.25, 7.5, 6), (25.5, 6.5, 5)]    # opening bottom, opening height, drawer box height
OH = 23.25; BRW = 2.0; ph = math.radians(20)               # X brace opening height, brace width, lean from vertical
for _ in range(60): ph = math.atan((13.5 - BRW/math.cos(ph))/OH)
EN = BRW/math.cos(ph); BLEN = OH/math.cos(ph) + BRW*math.tan(ph); assert BLEN < 27.4
def S(nm, L, W, t, qty, mat, src, note='', **k): return dict(name=nm, dim=(L, W, t), qty=qty, mat=mat, src=src, note=note, **k)
oak = lambda nm, L, W, q, note='', **k: S(nm, L, W, T, q, 'black', '3/4 oak', note, **k)
fin = lambda *d: dict(env=d, fin=d)
stock = {
 'A': oak('Leg layer', 34, BW, 6, 'Glue in threes. Each stack makes 2 legs, 2 1/4 x 2 1/4 x 32 3/4"', n=4, **fin(ZT, 2.25, 2.25)),
 'B': oak('Long rail', 53.5, 3.5, 3, 'Bottom front, bottom back, top back'), 'C': oak('Top front rail', 53.5, 2.25, 1, 'Lies flat'), 'D': oak('Center stile', 24, 1.5, 1), 'E': oak('Drawer rail', 26, 1.5, 4, 'Lies flat'),
 'F': oak('Side trim', 13.5, 2.5, 4), 'G': oak('X brace', 27.5, BRW, 4, 'Cut long, trimmed to fit', env=(OH, 13.5, T)), 'H': oak('Top support', 15, 3.5, 1, 'Lies flat'),
 'J': oak('Top drawer front strip', 26.75, 3.25, 4, 'Glue in pairs. Trim to 6 1/4 x 25 3/4"', n=2, **fin(25.75, 6.25, T)), 'K': oak('Middle drawer front strip', 26.75, 3.875, 4, 'Glue in pairs. Trim to 7 1/4 x 25 3/4"', n=2, **fin(25.75, 7.25, T)),
 'L': oak('Bottom drawer front strip', 26.75, 4.375, 4, 'Glue in pairs. Trim to 8 1/4 x 25 3/4"', n=2, **fin(25.75, 8.25, T)), 'M': oak('Top plank layer', 61, BW, 8, 'Glue in pairs. Each pair makes 1 plank, 1 1/4 x 5 x 60"', n=4, **fin(60, 5, 1.25)),
 'N': S('Side panel', 28.25, 13.5, T, 2, 'black', '3/4 ply', 'Clip slot'), 'P': S('Divider layer', 27.5, 16.5, T, 2, 'black', '3/4 ply', 'Glue the two together')}
for k, r in zip('QRS', (0, 1, 2)): stock[k] = S(f'{("Bottom", "Middle", "Top")[r]} drawer side', 16, ROWS[r][2], .5, 4, 'birch', '1/2 ply')
for k, r in zip('TUV', (0, 1, 2)): stock[k] = S(f'{("Bottom", "Middle", "Top")[r]} box front and back', 24.5, ROWS[r][2], .5, 4, 'birch', '1/2 ply')
stock['W'] = S('Drawer bottom', 24.4375, 15.4375, .25, 6, 'birch', '1/4 ply'); stock['Y'] = S('Back', 57.5, 28.25, .25, 1, 'black', '1/4 ply')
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
    return b.translate(cq.Vector(sx*29, sy*9, 0))
X, Y, Z = (1,0,0), (0,1,0), (0,0,1); neg = lambda v: tuple(-c for c in v)
PH = {'N': (2.5, 11.5, 20, 26), 'B': (.75, 2.75), 'C': (.6, 1.65), 'E': (.4, 1.1), 'H': (.75, 2.75), 'Pf': (.9, 2.6), 'Pb': (.9, 2.6, 25.4, 26.8)}
for sx in (-1, 1):
    o = sx*16; nx, ay = (neg(X), neg(Y)) if sx > 0 else (X, Y); tg = 'l' if sx < 0 else 'r'
    for sy in (-1, 1): add('A', leg(sx, sy), 1, (o, sy*7, 0), tg)
    add('N', put(cut(board(13.5, 28.25, PH['N']), box(-9, 9, 27.6875, 27.8125, .375, 1)), (sx*27.5, 0, ZB), nx, ay), 1, (o, 0, 0), tg)
    for z, y in ((ZB, 0), (30.25, 2)): add('F', box(*sorted((sx*27.5, sx*28.25)), -6.75, 6.75, z, z+2.5), 2, (o+sx*10, 0, 0), tg)
    st = lambda m: [(m*y, z+7) for y, z in ((-6.75, 0), (-6.75+EN, 0), (6.75, OH), (6.75-EN, OH))]
    for m in (1, -1):
        half = sorted((sx*27.875, sx*(27.5 if m == 1 else 28.25)))
        add('G', cut(prism_x(st(m), *sorted((sx*27.5, sx*28.25))), prism_x(st(-m), *half)), 2, (o+sx*(14 if m == 1 else 10), 0, 0), tg)
lr = board(53.5, 3.5, PH['B'])
add('B', put(lr, (0, -9, ZB), Y, neg(X)), 3, (0, -16, 0), 'f'); add('B', put(lr, (0, 9, ZB), neg(Y), X), 3, (0, 20, 0), 'b'); add('B', put(lr, (0, 9, 29.25), neg(Y), X), 3, (0, 20, 0), 't')
c = board(53.5, 2.25, PH['C'])
for x in (-20, -8, 8, 20): c = c.cut(cyl((x, 1.125, -.1), 3/32, 1))
add('C', put(c, (0, -9, 32), Z, X), 3, (0, -4, 7))
for sx in (-1, 1): add('P', put(board(16.5, 27.5, *((PH['Pf'], PH['Pb']) if sx > 0 else (PH['Pb'], PH['Pf']))), (0, 0, ZB), (sx, 0, 0), (0, sx, 0)), 4, (sx*2, 4, 0))
add('D', box(-.75, .75, -9, -8.25, 8, 32), 4, (0, -12, 0))
h = board(15, 3.5, PH['H'])
for x in (-5, 5):
    for y in (.5, 3): h = h.cut(box(x-.25, x+.25, y-.1, y+.1, -1, 1))
add('H', put(h, (1.75, .75, 32), Z, Y), 4, (0, 4, 7))
for sx in (-1, 1):
    for z in (16.5, 24.75): add('E', put(board(26, 1.5, PH['E']), (sx*13.75, -9, z+.75), neg(Z), neg(X)), 4, (sx*5, -12, 0))
for i in range(4): add('M', cq.Workplane('XY').box(60, 5, 1.25, centered=(True, False, False)).faces('>Z').edges().chamfer(.125).val().translate(cq.Vector(0, -10+5*i, ZT)), 5, (0, (i-1.5)*2, 20))
for sx in (-1, 1):
    for r, (z0, oh, bh) in enumerate(ROWS):
        zc = z0+.5+bh/2
        for side in (0, 1):      # side 0: slide on the outer wall, side 1: on the divider
            x0 = sx*(XI if side == 0 else .75); d = -sx if side == 0 else sx
            w = lambda a, b, u, v: box(*sorted((x0+d*a, x0+d*b)), -8.25, 7.75, zc+u, zc+v)
            add('Drawer slide', fuse(w(0, .05, -.88, .88), w(0, .36, .83, .88), w(0, .36, -.88, -.83), w(.05, .5, -.52, .52)), 7, (sx*16 if side == 0 else sx*2, 0 if side == 0 else 4, 0), mat='metal')
clip = cut(cq.Workplane('YZ').polyline([(-1, 0), (-1, -.0625), (-.3125, -.0625), (-.3125, -.5), (.25, -.5), (.25, -.4375), (-.25, -.4375), (-.25, 0)]).close().extrude(.75).translate((-.375, 0, 0)).val(), cyl((0, -.65, -.1), 3/32, .2))
for sx in (-1, 1):
    for y in (-5, 0, 5): add('Tabletop clip', put(clip, (sx*XI, y, ZT), Z, Y if sx < 0 else neg(Y)), 8, (sx*2, 0, 11), mat='metal')
add('Y', box(-28.75, 28.75, 9, 9.25, ZB, ZT), 9, (0, 30, 0))
def _pull():     # simple cup shape: a half dome, hollow and open below
    d = lambda w, r: cq.Workplane('XY').moveTo(-w, 0).lineTo(-w, .15).threePointArc((0, r), (w, .15)).lineTo(w, 0).close().revolve(360, (0, 0, 0), (1, 0, 0)).val()
    return fuse(cut(d(1.85, .9), d(1.77, .81), box(-3, 3, -2, 2, -2, 0), box(-3, 3, 0, 2, -2, 2)), box(-2, 2, -.08, 0, 0, 1))
PULL = _pull()
def pull(x, z): return PULL.translate(cq.Vector(x, -9, z-.5))
for sx in (-1, 1):
    xc = sx*13.75
    for r, (z0, oh, bh) in enumerate(ROWS):
        ks, ke, kf = 'QRS'[r], 'TUV'[r], 'LKJ'[r]; zb = z0+.5; tg = f'{r}{sx}'; dy = -44; ez = (r-2)*7
        for s in (-1, 1):
            a = lambda u, v: sorted((xc+s*u, xc+s*v))
            add(ks, cut(box(*a(12.5, 12), -8.25, 7.75, zb, zb+bh), box(*a(12.25, 11), -9, 9, zb+.25, zb+.5), box(*a(12.25, 11), -8.25, -7.75, 0, 40), box(*a(12.25, 11), 7.25, 7.75, 0, 40)), 10, (sx*4, dy, ez), tg)
        add(ke, cut(box(xc-12.25, xc+12.25, -8.25, -7.75, zb, zb+bh), box(xc-13, xc+13, -8, -7, zb+.25, zb+.5)), 10, (sx*4, dy, ez), tg); add(ke, cut(box(xc-12.25, xc+12.25, 7.25, 7.75, zb, zb+bh), box(xc-13, xc+13, 7, 7.5, zb+.25, zb+.5)), 10, (sx*4, dy, ez), tg)
        add('W', box(xc-12.21875, xc+12.21875, -7.96875, 7.46875, zb+.25, zb+.5), 10, (sx*4, dy, ez), tg)
        fz = z0+oh/2; add(kf, cq.Workplane('XY').box(25.75, .75, oh-.25).faces('<Y').edges().chamfer(.125).val().translate(cq.Vector(xc, -8.625, fz)), 11, (sx*4, dy-16, ez), tg)
        for x in (-6.5, 6.5): add('Cup pull', pull(xc+x, fz), 11, (sx*4, dy-20, ez), tg, mat='bronze')
for x in (-16, 16): add('Anti-tip bracket', fuse(box(x-1, x+1, 9.25, 9.3125, 30.6, 31.4), box(x-.4, x+.4, 9.3125, 9.5, 30.7, 31.3)), 12, (0, 34, 0), mat='metal')

# ---------- cut layouts: crosscut each board into blanks, then rip the blanks ----------
H_ = lambda *k: ('H', list(k)); V_ = lambda *k: ('V', [(stock[a]['dim'][0], a) for a in k])
SEG = {'M': (61, 'M', 8), 'A': (34, 'A', 6), 'BE': (53.5, H_((3.5, 'B'), (1.5, V_('E', 'E'))), 2), 'BD': (53.5, H_((3.5, 'B'), (1.5, V_('D'))), 1), 'CF': (53.5, H_((2.25, 'C'), (2.5, V_('F', 'F', 'F'))), 1),
 'JG': (27.5, H_((3.25, V_('J')), (2, 'G')), 4), 'K': (26.75, H_((3.875, 'K')), 4), 'L': (26.75, H_((4.375, 'L')), 4), 'H': (15, H_((3.5, 'H')), 1), 'F': (13.5, H_((2.5, 'F')), 1)}
sg = {k: {'dim': (v[0], BW, T), 'qty': v[2]} for k, v in SEG.items()}
packed, _ = pack1d(sg, list(sg), BL, tries=1500); packed.sort(key=lambda b: (b[0] != 'M', b))
boards = [sheet(('V', [(.375, None)] + [SEG[k][:2] for k in b]), (BL, BW)) for b in packed]; NB = len(boards)
LB = math.ceil(sum((v[0]+KERF)*v[2] for v in SEG.values())/(BL-.5+KERF))
s34 = sheet(('V', [(28.25, H_((13.5, 'N'), (13.5, 'N'), (16.5, V_('P')))), (16.5, H_((27.5, 'P')))]), (48, 48))
ORD = {7: ('Q', 'T'), 6: ('R', 'U'), 5: ('S', 'V')}
col = lambda i: H_(*[(h, ORD[h][i]) for h in (7, 7, 6, 6, 5, 5)])
s12 = sheet(('V', [(24.5, col(1)), (24.5, col(1)), (16, col(0)), (16, col(0))]))
s14 = sheet(('V', [(57.5, H_((28.25, 'Y'), (15.4375, V_('W', 'W')))), (24.4375, H_(*[(15.4375, 'W')]*3))])); s14b = sheet(('V', [(24.4375, H_((15.4375, 'W')))]), (48, 24))
log = check(P, stock, [], boards + [s34, s12, s14, s14b]); W = weight(P)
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
print(' all six drawers slide out clear')
if '--check' in sys.argv: sys.exit()

# ---------- Excalidraw sketch: front, side and drawer views, drawn from the same numbers as the model ----------
sk = Sketch(); BK, WD, RL = '#868e96', '#ffec99', '#ced4da'
sk.view(480, 560, 'title'); sk.text(-29, 44, 'Farmhouse Dresser: 60 x 20 x 34 in, 3/4" red oak, painted black', 32, align='left')
sk.text(-29, 41, 'Edit freely. The PDF plan has the exact cut list and steps; changes here do not update it.', 18, '#868e96', align='left')
def foot(u, s, w=2.25): return [(u, ZT), (u+s*w, ZT), (u+s*w, 4.5), (u+s*1.5, 0), (u, 0), (u, ZT)]
sk.view(480, 560, 'front'); sk.text(0, -7, 'FRONT', 24)
for s_ in (-1, 1): sk.line(foot(s_*29, -s_), BK)
sk.rect(-30, 30, ZT, 34, BK); sk.rect(-XI, XI, 32, ZT, RL); sk.rect(-XI, XI, ZB, 8, RL); sk.rect(-.75, .75, 8, 32, RL)
for s_ in (-1, 1):
    a = sorted((s_*.75, s_*XI))
    for r, (z0, oh, bh) in enumerate(ROWS):
        if r < 2: sk.rect(*a, z0+oh, z0+oh+.75, RL)
        sk.rect(a[0]+.125, a[1]-.125, z0+.125, z0+oh-.125, BK); xc = s_*13.75
        for x in (-6.5, 6.5): sk.rect(xc+x-1.85, xc+x+1.85, z0+oh/2-.5, z0+oh/2+.5, '#343a40')
sk.dim('h', -30, 30, 36); sk.dim('h', -29, 29, -2.6); sk.dim('v', 0, 34, -35); sk.dim('v', 0, ZB, 31); sk.dim('v', ZB, 8, 31)
for z0, oh, bh in ROWS: sk.dim('v', z0, z0+oh, 31)
sk.dim('h', .75, XI, 1.6)
sk.view(1200, 560, 'side'); sk.text(0, -7, 'SIDE (front at left)', 24)
for s_ in (-1, 1): sk.line(foot(s_*9, -s_), BK)
sk.rect(-10, 10, ZT, 34, BK); sk.rect(-6.75, 6.75, ZB, ZT, '#e9ecef'); sk.rect(9, 9.25, ZB, ZT, WD); sk.rect(-6.75, 6.75, ZB, 7, RL); sk.rect(-6.75, 6.75, 30.25, ZT, RL)
for m in (-1, 1): q = [(m*y, z+7) for y, z in ((-6.75, 0), (-6.75+EN, 0), (6.75, OH), (6.75-EN, OH))]; sk.line(q+q[:1], BK)
sk.dim('h', -10, 10, 36); sk.dim('h', -9, 9, -2.6); sk.dim('h', -6.75, 6.75, 1.6); sk.dim('v', 7, 30.25, 12); sk.dim('v', 30.25, ZT, 12); sk.dim('v', ZB, 7, 12)
sk.view(1680, 560, 'drawers'); sk.text(0, -7, 'DRAWERS (cut from front to back, 16" slides)', 24)
sk.rect(-10, 10, ZT, 34, BK); sk.rect(-9, -6.75, 32, ZT, RL); sk.rect(-9, -8.25, ZB, 8, RL); sk.rect(8.25, 9, ZB, 8, RL); sk.rect(8.25, 9, 29.25, ZT, RL); sk.rect(9, 9.25, ZB, ZT, WD)
for r, (z0, oh, bh) in enumerate(ROWS):
    if r < 2: sk.rect(-9, -7.5, z0+oh, z0+oh+.75, RL)
    zb = z0+.5; sk.rect(-9, -8.25, z0+.125, z0+oh-.125, BK); sk.rect(-8.25, 7.75, zb, zb+bh, WD); sk.rect(-8, 7.5, zb+.25, zb+.5, '#fab005'); sk.rect(-8.25, 7.75, zb+bh/2-.88, zb+bh/2+.88, '#adb5bd', strokeStyle='dashed')
    sk.text(14, zb+bh/2, f'{("bottom", "middle", "top")[r]} box', 18, align='left'); sk.dim('v', zb, zb+bh, 11)
sk.view(480, 760, 'notes'); sk.text(-29, -3, 'Strap to two wall studs before loading. Open one drawer at a time.', 22, '#c92a2a', align='left')
for i, (c_, t_) in enumerate(((BK, 'painted oak'), (RL, 'oak rails and trim'), (WD, 'plywood'), ('#adb5bd', 'drawer slide'))): sk.rect(-29+i*20, -27+i*20, -8, -6, c_); sk.text(-26+i*20, -7, t_, 18, align='left')
sk.save(f'{OUT}/farmhouse-dresser.excalidraw'); print(' Excalidraw elements', len(sk.el))
if '--sketch' in sys.argv: sys.exit()

# ---------- viewer, CAD, renders, PDF ----------
STEPS = ['Build the two sides', 'Add the trim and X braces', 'Join the sides', 'Fit the divider and drawer rails', 'Glue up the top', 'Paint it black', 'Mount the drawer slides', 'Fasten the top', 'Fit the back', 'Build six drawer boxes', 'Hang the drawers, fronts and pulls', 'Strap it to the wall']
viewer(TITLE, P, stock, STEPS, f'{OUT}/3d-viewer.html', {'Drawer slide': 'Drawer slide, 16" full extension, side mount', 'Tabletop clip': 'Tabletop Z clip', 'Cup pull': 'Cup pull, 3" between screws', 'Anti-tip bracket': 'Anti-tip bracket'}); print(' CAD solids', cad(P, stock, f'{OUT}/farmhouse-dresser'))
O = (0, 0, 0); full = [(p, COL[p.mat], O, 1) for p in P]; ISO = (.55, -1.25, .5); INS = (1.1, -.8, .45)
hs = [(p, COL[p.mat], (0, -11, 0) if isdr(p) and p.tag == '21' else O, 1) for p in P] + [(Part('x', box(*sorted((a, a+.4)), -19, -8.25, 28.1, 28.9), 0, 'metal'), COL['metal'], O, 1) for a in (.85, 26.25)]
_, sz = render(f'{tmp}/hero.png', hs, (.42, -1.25, .42), (2200, 1500)); hero = fig(f'{tmp}/hero.png', sz, style='max-width:6.3in;margin:0 auto')
RAW = lambda p: COL['oak'] if stock.get(p.key, {}).get('src', '').endswith('oak') else COL['birch'] if p.mat == 'black' else COL[p.mat]
def stepimg(n, sel, new=None, view=ISO):
    new = new or (lambda p: p.step == n)
    _, s = render(f'{tmp}/s{n}.png', [(p, (RAW(p) if n < 6 else COL[p.mat]) if new(p) else COL['old'], O, 1) for p in P if sel(p)], view, (1200, 900)); return fig(f'{tmp}/s{n}.png', s, style=f'max-width:{1.5 if n < 3 else 2.4}in;margin:0 auto')
upto = lambda n, *no: (lambda p: p.step <= n and p.step not in no); OUTV = (-1.2, -.7, .4)
im = {1: stepimg(1, lambda p: p.step == 1 and p.tag == 'l', view=INS), 2: stepimg(2, lambda p: p.step <= 2 and p.tag == 'l', view=OUTV), 3: stepimg(3, upto(3)), 4: stepimg(4, upto(4)), 5: stepimg(5, lambda p: p.step == 5), 6: stepimg(6, upto(5), lambda p: True),
 7: stepimg(7, upto(7, 5)), 8: stepimg(8, upto(8), view=(.5, -1.1, -.8)), 9: stepimg(9, upto(9), view=(.6, 1.2, .5)), 10: stepimg(10, lambda p: p.step == 10 and p.tag == '01', view=(.6, -1.1, .9)), 11: stepimg(11, upto(11)), 12: stepimg(12, upto(12), view=(.6, 1.2, .5))}
mk, kk = [], []
PICK = {'A': (2, .5, .5, .3), 'B': (2, .12, .5, .5), 'C': (0, .75, .5, .5), 'D': (0, .5, .5, .85), 'E': (1, .5, .5, .5), 'F': (3, .5, .5, .5), 'G': (3, .5, .15, .13), 'H': (0, .5, .5, .5), 'J': (1, .85, 0, .5), 'K': (1, .85, 0, .5), 'L': (1, .85, 0, .5), 'M': (0, .3, .5, 1), 'N': (1, .5, .75, .8), 'P': (1, .5, .8, .85), 'Y': (0, .8, .5, .9),
 'Q': (3, .5, .6, .5), 'R': (3, .5, .6, .5), 'S': (3, .5, .6, .5), 'T': (0, .93, 0, .5), 'U': (0, .93, 0, .5), 'V': (0, .93, 0, .5), 'W': (5, .3, .5, 1)}
for k in stock:
    q = [p for p in P if p.key == k]; i, fx, fy, fz = PICK[k]; p = q[i]; b = p.bb(); kk.append(k); mk.append((b[0]+(b[1]-b[0])*fx+p.ex[0], b[2]+(b[3]-b[2])*fy+p.ex[1], b[4]+(b[5]-b[4])*fz+p.ex[2]))
pts, sz = render(f'{tmp}/ex.png', [(p, RAW(p), p.ex, 1) for p in P], (.6, -1.15, .65), (2200, 1800), marks=mk); exf = fig(f'{tmp}/ex.png', sz, callouts(pts, kk, 24), 'Exploded view. Letters match the cut list. Shown unpainted.')
front = drawing(tmp, 'front', full, 'front', (-40, 40, -7, 41), [('h', -30, 30, 37.5), ('h', -29, 29, -3), ('h', .75, XI, 2), ('v', 0, 34, -35), ('v', 0, ZB, 33), ('v', 8, 16.5, 33), ('v', 17.25, 24.75, 33), ('v', 25.5, 32, 33)], 'Front view. The right-hand figures are drawer openings.', ppi=20, fs=30)
sidev = drawing(tmp, 'side', [(p, RAW(p), O, 1) for p in P], 'side', (-18, 18, -7, 41), [('h', -10, 10, 37.5), ('h', -9, 9, -3), ('h', -6.75, 6.75, 2), ('v', 0, ZT, -14), ('v', 0, ZB, 12.5), ('v', 7, 30.25, 12.5)], 'Right side, front at left. Shown unpainted.', ppi=20, fs=26)
cutp = []
for p in P:
    s = p.solid.intersect(box(1.5, 13, -20, 20, -1, 40))
    if s.Volume() > 1e-6: cutp.append((Part(p.key, s, 0, p.mat), COL[p.mat], O, 1))
sec = drawing(tmp, 'sec', cutp, 'side', (-17, 17, 3, 36), [('h', -8.25, 7.75, 34.9), ('v', 26, 31, 12), ('v', 17.75, 23.75, 12), ('v', 8.5, 15.5, 12), ('v', 25.5, 32, -12.5), ('v', 17.25, 24.75, -12.5), ('v', 8, 16.5, -12.5)], 'Cut through the right-hand drawers, seen from the side. Left: openings. Right: drawer box heights.', ppi=22, fs=28)
L0 = Part('A', leg(-1, -1).translate(cq.Vector(29, 9, 0)).intersect(box(-1, 4, -1, 4, -1, 7)), 0, 'oak'); legd = drawing(tmp, 'leg', [(L0, COL['oak'], O, 1)], 'front', (-3, 6.5, -2.6, 9), [('h', 0, 2.25, 7.6), ('h', 0, 1.5, -1.7), ('v', 0, 4.5, 3.8)], 'A, foot. Both inside faces taper the same way.', ppi=40, fs=32)
gb = [(Part('G', p.solid.translate(cq.Vector(0, 6.75, -7)), 0, 'oak'), COL['oak'], O, 1) for p in P if p.key == 'G' and p.tag == 'r']
brc = drawing(tmp, 'brace', gb, 'side', (-3, 18, -3, 25), [('h', 0, 13.5, -1.8), ('v', 0, OH, 15.6)], 'G, one pair of braces, half lapped flush.', ppi=22, fs=28)
dbt = drawing(tmp, 'dbox', [(Part(p.key, p.solid.translate(cq.Vector(-13.75, 0, 0)), 0, p.mat), COL[p.mat], O, 1) for p in P if p.step == 10 and p.tag == '01'], 'top', (-16, 16, -12, 10.5), [('h', -12.5, 12.5, -10.3), ('h', -12, 12, 1), ('v', -8.25, 7.75, 14.3), ('v', -7.75, 7.25, -6)], 'Drawer box from above. All six share this footprint.', ppi=26, fs=28)
def step(n, xs): return f'<div class="step" style="grid-template-columns:2.5in 1fr"><div>{im[n]}</div><div><h3>{n}. {STEPS[n-1]}</h3>{ol(xs)}</div></div>'
nk = lambda k: sum(p.key == k for p in P)
buy = table(['Qty', 'Item', 'For'], [[NB, f'3/4" red oak, {inch(BW)} wide, 8 ft long. Have two more on hand for knots and splits.', 'Legs, rails, trim, drawer fronts, top'], [1, '3/4" plywood, 4 x 4 ft half sheet', 'Side panels, center divider'], [1, '1/2" birch plywood, 4 x 8 ft', 'Drawer boxes'], ['1 + 1', '1/4" plywood, one 4 x 8 ft sheet and one 2 x 4 ft piece', 'Back, drawer bottoms']])
hw = table(['Qty', 'Item', 'Use'], [[64, '1 1/4" fine-thread pocket screws. Buy a box of 100.', 'Case'], [36, '#8 x 1 1/4" flat-head screws', 'Trim, X braces, divider, top rail'], [24, '#8 x 1" flat-head screws', 'Drawer fronts'], [4, '#8 x 1" pan-head screws with washers', 'Top support'], [30, '#6 x 5/8" screws', 'Back'], [48, '1" brads or finish nails', 'Drawer boxes'], [nk('Tabletop clip'), 'Tabletop Z clips with #8 x 5/8" screws', 'Top'], ['6 pairs', '16" full-extension side-mount drawer slides, rated 75 lb or more', 'Drawers'], [nk('Cup pull'), 'Cup pulls, 3" between screws, with 8-32 x 1 1/2" screws', 'Drawers'], [2, 'Furniture anti-tip kits rated for a dresser this heavy, with screws at least 2 1/2" long for the studs', 'Wall']])
pk = table(['Part', 'Hole centers', 'Which face'], [['N side panel, both long edges', '2 1/2", 11 1/2", 20" and 26" up from the bottom', 'Inside, the face with the clip slot'], ['B long rails, each end', '3/4" and 2 3/4" from the bottom edge', 'Back of the front rail, inside of the back rails'], ['C top front rail, each end', '5/8" and 1 5/8" from the front edge', 'Top, hidden under the tabletop'], ['E drawer rails, each end', '3/8" and 1 1/8" from the front edge', 'Underside'], ['P divider, front edge', '7/8" and 2 5/8" up from the bottom', 'Both outside faces'], ['P divider, back edge', '7/8" and 2 5/8" up, then 25 3/8" and 26 3/4" up', 'Both outside faces'], ['H top support, each end', '3/4" and 2 3/4" from one edge', 'Top']])
sections = [
f'''<h1>{TITLE}</h1><p>Six drawers, a thick plank top, tapered legs and X braces on the sides, made to match the nightstands. The frame, drawer fronts and top are 3/4" red oak. The parts you do not see are plywood.</p>{hero}
<div class="facts"><div><b>60 x 20 x 34 in</b>width, depth, height</div><div><b>6 drawers</b>24 x 15 in inside</div><div><b>5, 6 and 7 in</b>drawer box heights</div><div><b>about {W} lb</b>wood, before hardware</div></div>
<div class="box"><b>A dresser can tip over and kill a child.</b> Anchor it to two wall studs before you put anything in it (step 12). Open one drawer at a time, keep the heaviest things in the bottom drawers, and never let anyone climb on it.</div>
<h3>Before you start</h3><p>Check that 60 x 20" fits your wall, with about 3 ft clear in front for open drawers. The finished dresser needs two people to lift, so carry it to the room before you load the drawers.</p><p>This design has not been load or tip tested. Do not use it as a changing table or a TV stand.</p>''',
f'<h2>Lumber and hardware</h2>{buy}<p>Measure your plywood. It is often a little thinner than its label. Cut the drawer grooves to fit the real sheet, and measure each drawer opening before you cut the boxes: the box should be 1" narrower than its opening.</p>{hw}<div class="two"><div><h3>Finish and supplies</h3>'+ul(['Wood glue, 32 oz','120 and 220 grit sandpaper','Stain-blocking bonding primer, tinted dark gray, 1 to 2 quarts','Black cabinet enamel, satin, 2 quarts','Clear topcoat, 1 quart, for the drawer boxes','Grain filler, only if you want the black smooth'])+'</div><div><h3>Tools</h3>'+ul(['Miter saw, table saw, band saw, jointer, planer','Router table: 1/4" and 1/2" straight bits, 45° chamfer bit','Pocket-hole jig, drill, countersink, 1/16" to 3/16" bits','Ten or more clamps, four of them 60" or longer','Eye, ear and dust protection'])+'</div></div>',
f'<h2>Cut list</h2>{cut_table(stock).replace("Finished size", "Cut size").replace("3/4 oak", "3/4&nbsp;oak").replace(" ply<", "&nbsp;ply<")}',
f'<h2>Exploded view</h2>{exf}', f'<h2>Dimensions</h2>{front}<div class="two" style="grid-template-columns:1fr 1.45fr">{sidev}{sec}</div>',
f'<h2>Cut diagrams: oak boards</h2><p>Drawn for boards {inch(BW)} wide and 8 ft long, with 1/2" to square one end and a 1/8" kerf at every cut. Crosscut into blanks first, then rip each blank into strips. Widths are drawn larger than scale so the labels fit.</p>{svg_planks(boards)}',
f'<h2>Cut diagrams: plywood</h2><p>Follow the numbered cuts in order.</p><div class="two" style="grid-template-columns:1fr 1.9fr"><div><h3>3/4", 4 x 4 ft</h3>{svg_sheet(s34, stock)}</div><div><h3>1/2", 4 x 8 ft: drawer boxes</h3>{svg_sheet(s12, stock)}</div></div><h3>1/4", 4 x 8 ft: back and drawer bottoms</h3><div style="width:80%">{svg_sheet(s14, stock)}</div><h3>1/4", 2 x 4 ft: last drawer bottom</h3><div style="width:42%">{svg_sheet(s14b, stock)}</div>',
'<h2>Glue up the thick and wide parts</h2><p>Do this first, so the glue can cure while you cut the rest. Work on waxed paper.</p><div style="display:grid;grid-template-columns:1fr 2.1fr;gap:18pt;align-items:start">'+legd+'<div><h3>Legs A</h3>'+ol(['Glue the six layers into two stacks of three, with clamps every 4". Leave overnight.','Joint one edge. Rip two legs, 2 1/4" wide, from each stack. Trim to 32 3/4".','Turn the faces with glue seams to the sides of the dresser.','On the two inside faces, mark 4 1/2" up from the foot and 1 1/2" of wood left at the floor. Band saw just outside the lines and sand smooth.','Take 1/8" off the outside corner.'])+'</div></div><h3>Top planks M</h3>'+ol(['Glue the eight layers into four pairs, best faces out, with clamps every 6". Leave overnight.','Joint one edge, plane to 1 1/4" from both faces, rip to 5" and trim to 60".','Rout a 1/8" bevel around the top face of each plank, ends first.'])+'<h3>Drawer fronts J, K, L</h3>'+ol(['Joint the meeting edges and glue each pair edge to edge. That gives two fronts of each height.','Sand flat. Trim to 25 3/4" long, and 6 1/4", 7 1/4" or 8 1/4" high. Better still, wait and trim each one to its real opening, less 1/4".','Rout a 1/8" bevel around the front face.'])+'<h3>Divider P</h3>'+ol(['Drill the pocket holes in both pieces first (next page). Then glue them back to back, holes facing out, with six #8 x 1 1/4" screws set below the surface and away from the slides.']),
f'<h2>Shape the parts</h2><div class="two" style="grid-template-columns:1fr 1.5fr;align-items:end;width:54%;margin:0 auto">{brc}{dbt}</div><h3>X braces G</h3>'+ul([f'Draw the 13 1/2" x 23 1/4" rectangle on scrap plywood. Lay two braces corner to corner, then mark the ends and knife-mark the crossing.',f'Miter the ends at about {round(math.degrees(ph))}°, just outside the lines. Trim to fit later.',f'Cut a half lap 3/8" deep in each, one on the front face and one on the back. The miter gauge sits about {round(90-2*math.degrees(ph))}° off square. Check it against your knife lines.'])+'<h3>Side panels N</h3>'+ul(['Cut a 1/8" slot, 3/8" deep, along the inside face, centered 1/2" below the top edge. The top clips hook into it.'])+'<h3>Drawer parts, 1/2" plywood</h3>'+ul(['<b>Q to V:</b> groove 1/4" wide and 1/4" deep, 1/4" up from the bottom edge, inside face. Test the fit in scrap.','<b>Q, R, S:</b> rabbet 1/2" wide and 1/4" deep across both ends, inside face.'])+f'<h2 style="margin-top:14pt">Pocket holes and screw holes</h2>{pk}'+ul(['<b>Top front rail C:</b> four 3/16" holes straight through, 8" and 20" each side of center.','<b>Top support H:</b> four slots, 1/4" wide and 1/2" long, running front to back, so the top can move.']),
'<h2>Assembly</h2>'+step(1, ['Lay two legs A outside face down, tapers facing each other. Rest panel N on two 3/4" scraps, so its inside face is flush with the inside of the legs.','Set the panel flush with the leg tops, slot at the top. Its bottom edge lands 4 1/2" up from the feet.','Glue and drive four pocket screws into each leg. Build a mirror-image pair.'])
+step(2, ['Turn the side over. Glue trim F to the panel at the top and the bottom.','Trim the braces G until they drop into the space between. Lap one over the other and glue.','From inside the case, drive #8 x 1 1/4" screws through the panel: three into each trim, three into each brace. Drill 1/8" pilots, 1 1/8" deep, so nothing pokes through the front.'])
+step(3, ['Stand both sides up on a flat floor. Glue and screw the front bottom rail B between the legs, flush with their fronts and level with the panel bottoms.','Add the back bottom rail B, and the back top rail B with its top flush with the leg tops. Both are flush with the backs of the legs.','Add the top front rail C, flat, flush with the front and top. Measure both diagonals and shift the clamps until they match before you drive the last screws.'])
+step(4, ['Turn the case upside down, with help. Lower divider P between the bottom rails until it rests on the top front rail C, exactly centered. Drive its pocket screws into the bottom rails and the back top rail.','Turn it upright. Glue the center stile D to the front edge of the divider, and clamp it.','Glue and screw in the four drawer rails E, holes down. Cut two spacers from scrap, 8 1/2" and 7 1/2" tall, to set the openings. Check that each opening is square.','Screw the top support H between the front and back rails, holes up, sitting on the divider. Add two #8 x 1 1/4" screws down into it.'])
+step(5, ['Lay the four planks M bevels up on waxed paper, ends lined up.','Glue the edges and clamp gently, with cauls across to keep the top flat. Leave overnight.'])
+step(6, ['Oak grain shows through paint. Leave it, or use grain filler for a smooth look. Test on scrap.','Sand off stray glue. Prime the case, top, drawer fronts and the back Y, then sand lightly.','Brush on two or three thin coats of black. Paint the top on <b>every</b> side so it stays flat, with one extra coat on its upper face.','Let the paint harden for as long as the can says. If any product is oil-based, dry its rags flat outdoors: <b>they can catch fire on their own.</b>'])
+step(7, ['Mark a level line on each side wall and on the divider for every slide. Measured up from the bottom of each opening, the center line is <b>4"</b> for the bottom drawers, <b>3 1/2"</b> for the middle and <b>3"</b> for the top.','Set each slide 3/4" behind the front face of the legs. Drill 5/64" pilots and use the slide\'s own screws. A plywood spacer under the slide makes all of them match.'])
+step(8, ['With help, set the top on the case, with 1" showing all round.','Through the four holes in rail C, drill 1/8" pilots with the bit taped at 1 1/8". Drive #8 x 1 1/4" screws. This holds the front edge still.','Hook three clips into each side slot, at the middle and 5" each way. Drive four pan-head screws with washers through the slots in H, snug but not tight. An oak top this wide can move about 1/4" over a year.'])
+step(9, ['Check that the case is square. Set back Y against the legs and rails, 1/4" in from each side.','Drill pilots and drive #6 x 5/8" screws every 6" all round, and into the edge of the divider. The back keeps the case from racking, so do not leave it off.'])
+step(10, ['Glue the box front and back into the rabbets of one side. Slide bottom W in dry, and add the other side.','Drive two 1" brads into each corner. Clamp until the diagonals match.','Give the boxes one or two clear coats.'])
+step(11, ['Screw the inner part of each slide to the box side, centered top to bottom, front ends flush. Slide the boxes in.','Hold each front in place with double-sided tape and an even 1/8" gap. From inside, drill 1/8" pilots and drive four #8 x 1" screws.','Drill two 3/16" holes, 3" apart, for each pull. The pulls sit 6 1/2" each side of the drawer\'s center.'])
+step(12, ['Find two studs. Screw both anti-tip brackets through the back into the <b>top back rail B</b>, not into the thin plywood alone. Pilot to 1/8" and stay under 7/8" deep.','Fix the wall brackets into the studs with screws at least 2 1/2" long. Drywall anchors will not do.','Thread the straps, pull them snug and tug hard to test. Only then load the drawers.'])
]
sections = [re.sub(r'(\d) (\d+/\d+")', r'\1&nbsp;\2', s) for s in sections]
pdf(TITLE, sections, f'{OUT}/plan.pdf', tmp); print(' pdf ok', tmp)
