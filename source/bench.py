"""12 ft garage workbench with miter saw station, from the earlier 3D Builds design.
Run: python bench.py [saw table height, default 3.5] [saw fence to wall, default 16] [output folder]"""
import sys, tempfile, os
from wplib import *
HS = float(sys.argv[1]) if len(sys.argv) > 1 else 3.5    # saw table above its own feet
FW = float(sys.argv[2]) if len(sys.argv) > 2 else 16.0   # saw fence to the wall: rearmost point of the saw, slid back, to its fence, plus 1"
OUT = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, '..', 'workbench-miter-station'); TITLE = 'Garage Workbench with Miter Saw Station'
assert 2.5 <= HS <= 6 and 10 <= FW <= 18, 'saw sizes outside what this bench can take'
os.makedirs(OUT, exist_ok=True); tmp = tempfile.mkdtemp()
def S(name, L, W, T, qty, mat, src, note='', **k): return dict(name=name, dim=(L, W, T), qty=qty, mat=mat, src=src, note=note, **k)
lum = lambda n, L, q, note='': S(n, L, 3.5, 1.5, q, 'lumber', '2x4', note)
ply = lambda n, L, W, q, note='', **k: S(n, L, W, .75, q, k.pop('mat', 'ply'), '23/32 pine ply', note, **k)
osb = lambda n, L, W, q, note='': S(n, L, W, .75, q, 'osb', '23/32 OSB', note)
thin = lambda n, L, W, q, note='': S(n, L, W, .4375, q, 'osb', '7/16 OSB', note)
stock = {
 'A': lum('Leg', 34.5, 8, 'Full height'), 'B': lum('Leg spacer', 27.5, 8, 'Fits between the rails'), 'C': lum('Upper rail', 54, 4), 'D': lum('Lower rail', 54, 4, 'Sits on the floor'),
 'E': lum('Top joist', 19, 6, 'On edge'), 'F': lum('Shelf joist', 19, 8, 'Lies flat'), 'G': lum('Cradle side', 36.5, 2, 'Carries the saw'), 'H': lum('Cradle cross piece', 33, 2), 'J': lum('Tool shelf wall rail', 48, 1),
 'K': osb('Top, lower layer', 54, 23.25, 2), 'L': ply('Top, upper layer', 54, 23.25, 2), 'M': osb('Saw platform, lower layer', 38, 35.75, 1), 'N': ply('Saw platform, upper layer', 38, 35.75, 1),
 'P': thin('Low shelf', 46.75, 18.875, 2), 'Q': thin('End panel', 28.5, 18.875, 4), 'R': ply('Door', 28.5, 23.875, 4), 'S': ply('Tool shelf', 48, 16, 1), 'T': ply('Tool shelf brace', 12.5, 11.75, 3, 'Notched and sloped'),
 'U': ply('Fence foot', 46, 4, 2, '2 slots', mat='paint'), 'V': ply('Fence face', 46, 3.5, 2, mat='paint'), 'W': ply('Stop block strip', 24, 3, 1, 'Cut into 3 pieces', strip=True),
 'X': S('Front edge', 54, 1.5, .75, 2, 'pine', '1x2 select pine'), 'Y': S('Tool shelf lip', 48, 1.5, .75, 1, 'pine', '1x2 furring')}
# x runs left to right, the wall is y = 0 and the front of the bench is negative y, z is up
P = []
def add(k, s, step, ex=(0,0,0), tag='', mat=None): P.append(Part(k, s, step, mat or (stock[k]['mat'] if k in stock else 'metal'), ex, tag))
BAY = (54, 90); CX = 72.0; WC = (27.0, 117.0); DZ = 36 - HS
for i, c in enumerate(WC):
    s = -1 if i == 0 else 1; ex = lambda x=0, y=0, z=0: (s*14+x, y, z)
    for f, (yl, yr, e) in enumerate(((-20.5, -22, -1), (-3, -1.5, 1))):   # front frame, back frame
        t = f'w{i}{f}'; zz = 0
        for d in (-1, 1):
            xl = c + d*25.25 - 1.75; add('A', box(xl, xl+3.5, yl, yl+1.5, 0, 34.5), 1, ex(0, e*9), t); add('B', box(xl, xl+3.5, yr, yr+1.5, 3.5, 31), 1, ex(0, e*15), t)
        up = box(c-27, c+27, yr, yr+1.5, 31, 34.5)
        if f == 1:
            for dx in (-8, 8): up = up.cut(cyl((c+dx, -1.6, 32.75), .125, 1.8, (0, 1, 0)))
        add('C', up, 1, ex(0, e*15), t); add('D', box(c-27, c+27, yr, yr+1.5, 0, 3.5), 1, ex(0, e*15), t)
    for dx in (-22.75, 0, 22.75): add('E', box(c+dx-.75, c+dx+.75, -20.5, -1.5, 31, 34.5), 2, ex())
    for dx in (-21.75, -7.25, 7.25, 21.75): add('F', box(c+dx-1.75, c+dx+1.75, -20.5, -1.5, 0, 1.5), 2, ex())
    add('P', box(c-23.375, c+23.375, -20.4375, -1.5625, 1.5, 1.9375), 2, ex(0, 0, 6))
    for d in (-1, 1): a = c + d*23.28125; add('Q', box(a-.21875, a+.21875, -20.4375, -1.5625, 1.9375, 30.4375), 3, ex(0, 0, 6))
    kn = [(c-16, -(FW-3)), (c+16, -(FW-3))]
    for k, z, e in (('K', 34.5, 16), ('L', 35.25, 24)): add(k, cut(box(c-27, c+27, -23.25, 0, z, z+.75), *[cyl((x, y, z-.1), 5/32, 1) for x, y in kn]), 4, ex(0, 0, e))
    add('X', box(c-27, c+27, -24, -23.25, 34.5, 36), 4, ex(0, -8, 20))
    for dx in (-8, 8): add('Wall screw', fuse(cyl((c+dx, -1.64, 32.75), .3, .14, (0, 1, 0)), cyl((c+dx, -1.5, 32.75), .12, 1.5, (0, 1, 0))), 6, ex(0, 4))
cz = DZ - 5.25   # cradle bottom
for x in (54, 88.5): add('G', box(x, x+1.5, -36.5, 0, cz, cz+3.5), 5, (-4 if x < 60 else 4, 0, 0))
for y in (-1.5, -36.5): add('H', box(55.5, 88.5, y, y+1.5, cz, cz+3.5), 5, (0, 4 if y > -9 else -6, 0))
# wall shelf over the right bench
wx = (111-3, 124, 140)
add('J', cut(box(96, 144, -1.5, 0, 55.75, 59.25), *[cyl((x, -1.6, 57.5), .125, 1.8, (0, 1, 0)) for x in wx]), 7, (14, 20, 22))
for x in wx: add('Wall screw', fuse(cyl((x, -1.64, 57.5), .3, .14, (0, 1, 0)), cyl((x, -1.5, 57.5), .12, 1.5, (0, 1, 0))), 7, (14, 8, 22))
add('S', box(96, 144, -16, 0, 59.25, 60), 7, (14, 0, 36)); add('Y', box(96, 144, -16.75, -16, 59.25, 60.75), 7, (14, -8, 36))
for x in (98, 120, 142): add('T', prism_x([(0, 55.75), (-1.5, 55.75), (-1.5, 59.25), (-12.5, 59.25), (-12.5, 57.75), (-2, 47.5), (0, 47.5)], x-.375, x+.375), 7, (14, 0, 26))
# platform
jk = [(CX+sx*17.25, y) for sx in (-1, 1) for y in (-2.5, -34)]; hd = [(CX+sx*17.25, y) for sx in (-1, 1) for y in (-4.5, -32)]; sb = [(CX+sx*9.5, -FW+dy) for sx in (-1, 1) for dy in (3.5, -4.2)]
def plat(z):
    b = cq.Workplane('XY').box(35.75, 38, .75).edges('|Z and <Y').fillet(2).translate((CX, -19, z+.375)).val()
    return cut(b, *[cyl((x, y, z-.1), 3/16, 1) for x, y in jk+sb], *[cyl((x, y, z-.1), .125, 1) for x, y in hd])
add('M', plat(DZ-1.5), 8, (0, 0, 16)); add('N', plat(DZ-.75), 8, (0, 0, 24))
g = [p for p in P if p.key == 'G']
for p in g: p.solid = cut(p.solid, *[cyl((x, y, cz+1.5), .1, 2.1) for x, y in hd if p.bb()[0] < x < p.bb()[1]])
for x, y in jk: add('Leveling screw', fuse(cyl((x, y, DZ-1.75), 5/32, 1.5), cyl((x, y, DZ-1.57), .45, .07)), 8, (0, 0, 9))
for x, y in hd: add('Hold-down screw', fuse(cyl((x, y, DZ), .3, .14), cyl((x, y, DZ-3.5), .094, 3.5)), 8, (0, 0, 32))
# miter saw stand-in, at its published overall size
def saw():
    y, z = -FW, DZ; ref = lambda s: P.append(Part('Miter saw (yours)', s, 9, 'saw', (0, 0, 34))); T = z+HS
    for s in (cyl((CX, y, z+.3), 7.25, 1), box(CX-10.75, CX+10.75, y-2.7, y+2.2, z+.3, z+1.5), box(CX-11.4, CX-6.7, y-2.8, y+2.5, z+1.5, T), box(CX+6.7, CX+11.4, y-2.8, y+2.5, z+1.5, T), cyl((CX, y, T-1), 6.6, 1),
              box(CX-1, CX+1, y-11, y-6.5, T-1.4, T-.5), box(CX-9, CX-1.3, y, y+.6, T, T+3), box(CX+1.3, CX+9, y, y+.6, T, T+3), box(CX-2.5, CX+2.5, y+4, y+7, T-1, T+4.5), cyl((CX-1.5, y+FW-1, T+3.5), .5, 15.5, (0, -1, 0)), cyl((CX+1.5, y+FW-1, T+3.5), .5, 15.5, (0, -1, 0)),
              box(CX-2.2, CX+2.2, y-1, y+3, T+2.5, T+6.5), cyl((CX-.05, y-2, T+6.75), 5, .1, (1, 0, 0)), cut(cyl((CX-1.1, y-2, T+6.75), 5.3, 2.2, (1, 0, 0)), box(CX-3, CX+3, y-9, y+5, T, T+6.2)), cyl((CX+1, y-3.2, T+8.9), 2, 5.4, (1, 0, 0)), box(CX-.6, CX+.6, y-11, y-5, T+9.6, T+10.7)): ref(s)
    for sx in (-1, 1):
        for dy in (-3.7, 3.1): ref(box(CX+sx*9.5-1.25, CX+sx*9.5+1.25, y+dy-1.5, y+dy+1.5, z, z+.5))
saw()
# fences and stop
FY = -FW
for i, c in enumerate(WC):
    e = (-14 if i == 0 else 14, 0, 0); xs = (c-16, c+16)
    sl = [fuse(box(x-5/32, x+5/32, FY+2.5, FY+3.5, 35.9, 36.9), cyl((x, FY+2.5, 35.9), 5/32, 1), cyl((x, FY+3.5, 35.9), 5/32, 1)) for x in xs]
    add('U', cut(box(c-23, c+23, FY+.75, FY+4.75, 36, 36.75), *sl), 10, (e[0], 5, 30)); add('V', box(c-23, c+23, FY, FY+.75, 36, 39.5), 10, (e[0], -5, 32))
    for x in xs: add('Fence knob', fuse(cyl((x, FY+3, 36.75), .5, .06), cyl((x, FY+3, 36.81), .72, .6), cyl((x, FY+3, 34.6), .125, 2.2)), 10, (e[0], 5, 40))
sx0 = 123.5; top = 40.25
st = [box(sx0, sx0+3, FY-.77, FY-.02, top-4.125, top), box(sx0, sx0+3, FY-.02, FY+.855, top-.75, top), cut(box(sx0, sx0+3, FY+.855, FY+1.605, top-3.3125, top), cyl((sx0+1.5, FY+.8, top-2.0625), 5/32, 1, (0, 1, 0)))]
for s in st: P.append(Part('Stop block', s, 10, 'ply', (14, -5, 44)))
add('Stop knob', fuse(cyl((sx0+1.5, FY+1.605, top-2.0625), .72, .6, (0, 1, 0)), cyl((sx0+1.5, FY+.855, top-2.0625), .125, .75, (0, 1, 0))), 10, (14, 10, 44))
# stand-ins for the tools
def tool(n, c, y, z, *bs):
    for b in bs: P.append(Part(n, box(c+b[0], c+b[1], y+b[2], y+b[3], z+b[4], z+b[5]), 11, 'tool', (0, -34, 0) if z < 10 else (14, -8, 46)))
tool('Planer', 16.5, -11, 1.9375, (-10.5, 10.5, -6.25, 6.25, 0, 3), (-10.5, -7, -5, 5, 3, 15), (7, 10.5, -5, 5, 3, 15), (-7, 7, -5.5, 5.5, 9, 16.9), (-11.5, 11.5, -6, 6, 16.9, 20))
tool('Band saw', 40, -11, 1.9375, (-8, 8, -6, 6, 0, 2), (-8.5, 8, -3, 3, 2, 11), (-5.5, 6.5, -6, 6, 12, 12.8), (-8.5, -5.6, -2.5, 2.5, 11, 18.5), (-8.5, 8, -3, 3, 18.5, 27.5))
tool('Drill press', 101, -11, 1.9375, (-3.5, 3.5, -7, 5, 0, 1.5), (-.95, .95, 2.3, 4.2, 1.5, 16), (-3.3, 3.3, -5, 2, 9, 10), (-3.6, 3.6, -7, 6.5, 16, 23.5), (-.8, .8, -4.8, -3.2, 13, 16))
tool('Jointer', 124.5, -11, 1.9375, (-11, 11, -4.5, 4.5, 0, 7), (-14.25, 14.25, -5, 4, 7, 9), (-11, 11, 4, 5.2, 9, 14))
for x in (108, 132): tool('Router table', x, -7.5, 60, (-8.5, -7, -6, 6, 0, 11), (7, 8.5, -6, 6, 0, 11), (-9, 9, -6.5, 6.5, 11, 12), (-9, 9, 1.5, 2.5, 12, 14.5))
P.append(Part('Shop vac', fuse(box(CX-6.5, CX+6.5, -19.5, -6.5, 0, 2), cyl((CX, -13, 2), 6.75, 11.1), cyl((CX, -13, 13), 7.1, 1), cyl((CX, -13, 14), 6.5, 5)), 11, 'tool', (0, -40, 0)))
# doors
for i, c in enumerate(WC):
    for h in (1, -1):   # 1: hinged on its left edge
        x0 = c-24 if h == 1 else c+.125; e = ((-14 if i == 0 else 14), -30, -36); edge = c-24*h; px = (c-24+23.875-1.5) if h == 1 else (c+.125+1.5)
        add('R', box(x0, x0+23.875, -22.75, -22, 3, 31.5), 12, e)
        add('Door pull', fuse(cyl((px, -22.75, 28), .18, 1.1, (0, -1, 0)), cyl((px, -22.75, 24.22), .18, 1.1, (0, -1, 0)), cyl((px, -23.85, 23.35), .217, 5.5)), 12, (e[0], -36, -36))
        for z in (7, 27.5):
            a, b = sorted((edge-1.14*h, edge-.14*h)); add('Hinge', fuse(box(a, b, -22.063, -22, z-1.125, z+1.125), cyl((edge-.142*h, -22.62, z-1.125), .126, 2.25), box(min(edge-.2*h, edge-.14*h), max(edge-.2*h, edge-.14*h), -22.62, -22, z-1.125, z+1.125)), 12, (e[0], -24, -36))

L1, lb = pack1d(stock, 'ABCDEFGHJ')   # an exact search showed 15 boards cannot work, so 16 is the minimum
L2, L3 = [['X'], ['X']], [['Y']]
top = lambda a, b, rest: ('V', [(54, ('H', [(23.25, a)]*2)), (38, ('H', [(35.75, b)] + rest))])
o1 = sheet(top('K', 'M', []), (95.875, 47.5))
p1 = sheet(top('L', 'N', [(11.75, ('V', [(12.5, 'T')]*3))]))
p2 = sheet(('V', [(28.5, ('H', [(23.875, 'R')]*2))]*2 + [(16, 'S'), (4, ('H', [(46, 'U')])), (4, ('H', [(46, 'U')])), (3.5, ('H', [(46, 'V')])), (3.5, ('H', [(46, 'V')])), (3, ('H', [(24, 'W')]))]))
t1 = sheet(('H', [(18.875, ('V', [(46.75, 'P')]*2)), (28.5, ('V', [(18.875, 'Q')]*4))]), (95.875, 47.875))
log = check(P, stock, [(96, .5, L1), (72, 0, L2), (96, 0, L3)], [o1, p1, p2, t1]); W = weight(P)
print('BENCH', len(L1), 'boards, minimum possible', lb, '\n', '\n '.join(log), '\n wood weight', W)
STEPS = ['Build four frames', 'Join the frames into two wings', 'Screw in the end panels', 'Add the tops and front edges', 'Set the wings and hang the saw cradle', 'Anchor the bench to the wall', 'Build and hang the tool shelf', 'Fit and level the saw platform', 'Bolt down the saw', 'Build the fences and stop', 'Finish it and move the tools in', 'Hang the doors']
viewer(TITLE, P, stock, STEPS, f'{OUT}/3d-viewer.html', {'Miter saw (yours)': 'Miter saw, stand-in for your Ryobi', 'Stop block': 'Stop block, from strip W', 'Fence knob': 'Star knob, 1/4-20 x 2 1/4"', 'Stop knob': 'Star knob, 1/4-20 x 3/4"', 'Wall screw': 'Structural screw, 1/4 x 4", into a stud', 'Leveling screw': 'Set screw, 5/16-18 x 1 1/2", with T-nut', 'Hold-down screw': 'Structural screw, 1/4 x 3 1/2"', 'Hinge': 'Hinge, 1/2" overlay', 'Door pull': 'Bar pull, 3 3/4" (96 mm)', **{t: t + ', rough stand-in' for t in ('Planer', 'Band saw', 'Drill press', 'Jointer', 'Router table', 'Shop vac')}})
print(' CAD solids', cad(P, stock, f'{OUT}/workbench-miter-station'))

ISO = (-.5, -1.25, .62); BK = (-.6, 1.15, .7)
full = [(p, COL[p.mat], (0,0,0), 1) for p in P]; nos = [x for x in full if x[0].mat not in REF]
_, sz = render(f'{tmp}/hero.png', full, ISO, (2300, 1350)); hero = fig(f'{tmp}/hero.png', sz)
opened = [x for x in full if x[0].step != 12]; _, sz = render(f'{tmp}/open.png', opened, (-.25, -1.3, .4), (2300, 1200)); openf = fig(f'{tmp}/open.png', sz, cap='Doors off. Planer and band saw at left, shop vac under the saw, drill press and jointer at right, router tables on the wall shelf. Tool shapes are rough stand-ins.')
def stepimg(n, sel=None, new=None, view=ISO, size=(1300, 950)):
    sel = sel or (lambda p: p.step <= n); new = new or (lambda p: p.step == n)
    _, s = render(f'{tmp}/s{n}.png', [(p, COL[p.mat] if new(p) else COL['old'], (0,0,0), 1) for p in P if sel(p)], view, size); return fig(f'{tmp}/s{n}.png', s)
lw = lambda p: p.bb()[1] < 54.01; noref = lambda p: p.mat not in REF
imgs = {1: stepimg(1, lambda p: p.tag == 'w00'), 2: stepimg(2, lambda p: p.step <= 2 and lw(p)), 3: stepimg(3, lambda p: p.step <= 3 and lw(p)), 4: stepimg(4, lambda p: p.step <= 4 and lw(p)),
 5: stepimg(5), 6: stepimg(6, view=ISO), 7: stepimg(7, lambda p: p.step <= 7 and p.bb()[0] > 89.9, view=(-.6, -1.2, .25)), 8: stepimg(8), 9: stepimg(9), 10: stepimg(10), 11: stepimg(11), 12: stepimg(12)}
mk, kk = [], []
for k in stock:
    if k == 'W': continue
    q = [r for r in P if r.key == k]; p = min(q, key=lambda r: r.bb()[0]*.2 + r.bb()[2]*2) if k not in 'BCDEFQ' else {'B': q[0], 'C': q[0], 'D': q[0], 'E': q[1], 'F': q[1], 'Q': q[1]}[k]
    b = p.bb(); fx = {'K': .15, 'L': .15, 'X': .5, 'D': .3, 'C': .7, 'V': .3, 'U': .75, 'S': .6, 'J': .1, 'Y': .3, 'P': .6, 'M': .3, 'N': .6}.get(k, .5); fy = {'K': .1, 'L': .25, 'M': .05, 'N': .2, 'G': .15}.get(k, .5); kk.append(k)
    mk.append((b[0]+(b[1]-b[0])*fx+p.ex[0], b[2]+(b[3]-b[2])*fy+p.ex[1], b[4]+(b[5]-b[4])*.5+p.ex[2]))
pts, sz = render(f'{tmp}/ex.png', [(p, COL[p.mat], p.ex, 1) for p in P if noref(p)], (-.45, -1.25, .6), (2300, 1700), marks=mk); exf = fig(f'{tmp}/ex.png', sz, callouts(pts, kk, 26), 'Exploded view. Letters match the cut list.')
fr_ = [x for x in nos]; front = drawing(tmp, 'front', fr_, 'front', (-13, 160, -12, 66), [('h', 0, 54, 44.5), ('h', 54, 90, 44.5), ('h', 90, 144, 52.5-8), ('h', 0, 144, -8), ('v', 0, 36, -7), ('v', DZ, 36, 82), ('v', 0, cz, 72), ('v', 0, 60, 155), ('h', 96, 144, 64), ('v', 36, 47.5, 146.5)], 'Front view with the doors on. The saw sits in the 36" bay.', ppi=13, fs=34)
sidev = drawing(tmp, 'side', nos, 'side', (-45, 9, -12, 66), [('h', -24, 0, -4), ('h', -38, 0, -8.5), ('v', 0, 36, 4.5), ('v', 0, 60, -42), ('h', -16.75, 0, 63.5)], 'Right side view. The wall is at right, the front at left.', fs=30)
topv = drawing(tmp, 'top', [x for x in nos if x[0].step in (4, 8, 10)], 'top', (-13, 157, -46, 6), [('h', 0, 144, -43), ('v', -24, 0, -6), ('v', -38, 0, 94), ('v', FY, 0, 150), ('h', 90, sx0, -27, 'stop at ')], 'Top view, without the wall shelf. The front of each fence lines up with the saw\'s fence.', ppi=13, fs=34)
f0 = [(p, COL['lumber'], (0,0,0), 1) for p in P if p.tag == 'w00']
frm = drawing(tmp, 'frame', f0, 'front', (-9, 71, -7, 40), [('h', 0, 54, -4), ('v', 0, 34.5, -5), ('v', 0, 3.5, 58), ('v', 3.5, 31, 58), ('v', 31, 34.5, 58), ('h', 3.5, 50.5, 20)], 'One frame, seen from its outer face. All four are alike.', fs=30)
q = Part('N', [p for p in P if p.key == 'N'][0].solid.translate(cq.Vector(-54.125, 0, 0)), 0, 'ply')
platf = drawing(tmp, 'plat', [(q, COL['ply'], (0,0,0), 1)], 'top', (-14, 58, -46, 6), [('h', 0, 35.75, -44), ('v', -38, 0, -12), ('v', -2.5, 0, 38), ('v', -4.5, 0, 48), ('v', -34, 0, -4), ('v', -32, 0, -8), ('h', .625, 35.125, -40.5)], 'Saw platform from above, wall edge at the top.', fs=30)
tb = Part('T', [p for p in P if p.key == 'T'][0].solid.translate(cq.Vector(0, 0, -47.5)), 0, 'ply')
brf = drawing(tmp, 'brace', [(tb, COL['ply'], (0,0,0), 1)], 'side', (-20, 7, -4, 16), [('h', -12.5, -1.5, 13.6), ('h', -1.5, 0, 13.6), ('v', 0, 8.25, 2), ('v', 0, 11.75, 5), ('h', -2, 0, -1.6), ('v', 10.25, 11.75, -15)], 'Brace T. The wall is at right. The notch fits around wall rail J.', fs=15)
secp = []
for p in P:
    if p.step in (4, 10) and p.bb()[0] > 89:
        s = p.solid.intersect(box(118, 125, -24.5, 0, 30, 45))
        if s.Volume() > 1e-6: secp.append((Part(p.key, s, 9, p.mat), COL[p.mat], (0,0,0), 1))
stf = drawing(tmp, 'stop', secp, 'side', (-23, -6, 33, 42), [], 'Fence and stop, cut through. The stop hangs over the fence, and its knob clamps against the back.', ppi=40)
step = lambda n, xs: f'<div class="step"><div>{imgs[n]}</div><div><h3>{n}. {STEPS[n-1]}</h3>{ol(xs)}</div></div>'
nb = len(L1); ledge = 60-36-4.25
hw = table(['Qty','Item','Use'], [[64,'2 1/2" construction screws, #9','Frames'],[64,'3" construction screws, #9','Joists, cradle'],[33,'2" wood screws, #8','Lower tops, tool shelf'],[37,'1 5/8" wood screws, #8','Low shelves, fences, braces'],[44,'1 1/4" wood screws, #8. No longer.','Joining the double layers'],[24,'1" wood screws, #8','End panels'],[20,'2" finish nails','Front edges, shelf lip'],[12,'1/4" x 3" structural screws','Cradle to posts'],[4,'1/4" x 3 1/2" washer-head structural screws','Platform hold-downs'],[7,'1/4" x 4" washer-head structural screws','Into wall studs'],[4,'5/16-18 x 1 1/2" set screws with T-nuts','Platform leveling'],[4,'5/16-18 x 3" bolts, washers, lock nuts','Saw to platform'],[5,'1/4-20 T-nuts','Fence and stop knobs'],[4,'Star knobs, 1/4-20 x 2 1/4" stud, fender washers','Fences'],[1,'Star knob, 1/4-20 x 3/4" stud','Stop'],[8,'Face-frame hinges, 1/2" overlay, self-closing','Doors'],[4,'Bar pulls, 3 3/4" (96 mm) hole spacing','Doors'],[8,'Stick-on felt bumpers','Door corners']])
sections = [
f'''<h1>{TITLE}</h1><p>A 12 ft bench that fastens to the wall. The saw stands in a 36" bay in the middle on a platform that comes out 38", so the whole saw is supported. Your bench tools store behind doors on both sides.</p>{hero}
<div class="facts"><div><b>144 x 24 x 36 in</b>length, depth, height</div><div><b>38 in</b>depth at the saw</div><div><b>{nb} boards</b>2x4x8</div><div><b>4 sheets</b>2 pine ply, 2 OSB</div><div><b>about {W} lb</b>wood only</div></div>
<div class="box"><b>Measure your Ryobi first.</b> Two saw sizes in this plan are guesses.{ul([f'<b>Table height:</b> set the saw on a flat floor and measure from the floor to the top of its table. This plan uses {inch(HS)}.', f'<b>Fence to wall:</b> slide the saw fully back. Measure from its rearmost point to its fence and add 1". This plan uses {inch(FW)}.'])}The table height only moves the cradle in step 5. The fence distance moves the knob holes in the tops and the saw bolts. No part changes size.</div>''',
f'''<h2>Check before you cut</h2>{openf}<div class="two"><div><h3>The wall, panel and fridge</h3>{ul(['You need 12 ft of clear wall between the side wall and the fridge, plus an inch or two at the fridge.','A breaker panel needs clear floor in front: 36" out, 30" wide and 6 1/2 ft high. The bench must stay out of that space. If it cannot, shorten the bench or ask an electrician.','The platform sticks out 38" from the wall, and each door needs about 24" to swing. Check that you can still walk past.','Lay a level on the floor and find the high spot. Start there.'])}</div>
<div><h3>The tools you will store</h3>{table(['Limit inside each cabinet','Size'],[['Width between end panels','46 1/8"'],['Height under the top','29 1/16"'],['Height at the front lip','27 1/2"'],['Tool depth, so the doors close','21"']])}<p>Measure the planer, band saw, jointer and drill press with their handles and cords. The sizes drawn here are guesses. If one is too tall, keep it on the bench top.</p></div></div>''',
f'''<h2>Tools and materials</h2><div class="two" style="grid-template-columns:1.25fr 1fr"><div><h3>Hardware</h3>{hw}</div><div><h3>Lumber and sheet goods</h3>{table(['Qty','Item'],[[nb,'2x4x8, a full 96" and not 92 5/8" studs. Buy one spare.'],[2,'23/32" BC sanded pine plywood, 4x8'],[1,'23/32" OSB subfloor, 4x8, cheapest grade'],[1,'7/16" OSB sheathing, 4x8'],[2,'1x2 select pine, 6 ft'],[1,'1x2 furring strip, 8 ft, straight']])}
<h3>Supplies</h3>{ul(['Wood glue, 16 oz','Composite shims, one pack','120 and 180 grit sandpaper','Water-based polyurethane, 1 quart','Optional: iron-on edge tape for the doors, green paint for the fences'])}<h3>Tools</h3>{ul(['Miter saw, table saw, jigsaw','Circular or track saw with a straight guide','Drill and driver, countersink, 1/8" to 3/8" bits','5/32" hex key for the set screws, socket set, hammer','4 or more clamps, 24" or longer','4 ft level, long straightedge, speed square, tape','Stud finder and live-wire detector','Eye and ear protection, dust mask'])}</div></div>''',
f'<h2>Cut list</h2>{cut_table(stock)}<p>23/32" sheets are drawn as 3/4". The difference is about 1/32" a layer and does not change any part.</p>',
f'<h2>Exploded view</h2>{exf}<p>The stop block, cut from strip W, is at the upper right.</p>',
f'<h2>Dimensions</h2><div style="width:80%;margin:0 auto">{front}{topv}</div><div class="two" style="grid-template-columns:1fr 1.5fr;align-items:end;width:82%;margin:0 auto">{sidev}{frm}</div>',
f'''<h2>2x4 cut diagram: {nb} boards</h2><p>{nb} is the fewest 8 ft boards these parts can come from. The diagram trims 1/2" off one end to square it, and allows a 1/8" kerf at every cut. Clamp a stop for repeat lengths.</p>{svg_boards(L1, stock)}''',
f'''<h2>Pine plywood cut diagrams</h2><p>Red numbers give the cut order. Every cut runs the full width of the piece in hand. Kerf is 1/8".</p><h3>Sheet 1</h3>{svg_sheet(p1, stock)}<h3>Sheet 2</h3>{svg_sheet(p2, stock)}<p>Make the four doors R the same size. If one comes out short, trim all four to match. Trim the narrow fence strips on the table saw with a push stick.</p>''',
f'''<h2>OSB and trim cut diagrams</h2><h3>23/32" OSB subfloor</h3><p>If it has a tongue, trim it off first. That leaves about 47 1/2" of width, which is what this shows.</p><div style="width:76%">{svg_sheet(o1, stock)}</div><h3>7/16" OSB sheathing</h3><p>Run the long side of each shelf P along the 8 ft side, its stronger way. Measure between your legs first, and trim to suit what you built.</p><div style="width:76%">{svg_sheet(t1, stock)}</div>
<h3>1x2 trim</h3>{svg_boards(L2, stock, 72, 0, 'Pine strip')}{svg_boards(L3, stock, 96, 0, 'Furring strip')}''',
f'''<h2>Shaped parts</h2><div class="two" style="grid-template-columns:1.25fr 1fr;align-items:start"><div>{platf}</div><div>{ul(['<b>Corners:</b> round the two front corners of M and N to a 2" radius.','<b>Leveling holes:</b> 3/8", 5/8" from the side edges, 2 1/2" and 34" from the back edge.','<b>Hold-down holes:</b> 1/4", on the same lines, 4 1/2" and 32" from the back.','<b>Saw bolt holes:</b> 3/8". Mark them from your saw\'s own feet in step 9, not from this drawing.'])}</div></div>
<div class="two"><div>{brf}</div><div>{stf}</div></div>
<h3>Fence slots and stop block</h3>{ul(['<b>Fence foot U:</b> two slots, 16" each side of center. Drill 5/16" holes centered 1 3/4" and 2 3/4" from the front edge. Join them with a jigsaw.','<b>Stop block:</b> cut 7/8", 3 5/16" and 4 1/8" lengths off one end of strip W. Hold only the long side of the strip, and let the blade stop before you lift it.','In the 3 5/16" piece, drill 5/16", centered, 2 1/16" below the top. Hammer in a T-nut from the inner side.','Glue the 7/8" piece between the other two, tops flush.'])}''',
f'''<h2>Assembly</h2>
{step(1, ['Lay two legs A flat, 54" apart outside to outside. Set a lower rail D across them, flush with the bottom ends and outer edges.','Glue, then drive two 2 1/2" screws at each leg.','Glue a spacer B to each leg, tight on the lower rail. Add the upper rail C, flush with the leg tops. The spacers carry the load, not the screws.','Check that both diagonals match. Drive four 2 1/2" screws in each spacer and two where the rail crosses a leg.','Build three more. Two are fronts and two are backs.'])}
{step(2, ['Have a helper hold the frames upright, screw heads facing out.','The four shelf joists F lie flat on the floor, evenly spaced, the outer two tight to the legs. The three joists E stand on edge, flush with the rail tops: one tight to each pair of legs, one in the middle.','Lay shelf P on its joists before the back frame goes on.','Glue and drill pilots. Drive two 3" screws through the rail into each joist end.','At the middle upper joist, put them 1 1/4" and 2 1/4" up from the rail\'s bottom edge, no lower. A low hole there weakens the rail.','Screw each shelf down with eight 1 5/8" screws. Check that both wings are square and the same height.'])}
{step(3, ['Drop a panel Q in from above, just inside the end joist, then push it against the legs. It stands on the shelf. A small gap at the top is normal.','Drive three 1" screws into the front leg and three into the back leg, 3/4" in from the panel\'s edges.','Do both ends of both wings. The wall closes the back.'])}
{step(4, [f'Stack each K and L pair, edges flush. Drill two 5/16" holes through both, {inch(FW-3)} from the back edge and 16" each side of center. Hammer a 1/4-20 T-nut into each from the underside of K.','Screw K down with fourteen 2" screws, back edge flush with the back rail. The front overhangs the rail by 1 1/4".','Spread glue all over and add L. Pass a bolt through the knob holes to line them up. Clamp the edges and weight the middle.','From below, drive sixteen 1 1/4" screws per wing.','Glue on front edges X with seven finish nails each. Sand flush and round the corners.'])}
{step(5, ['Screw cross pieces H between cradle sides G, ends flush: glue and two 3" screws at each corner. It must be square and 36" wide outside.','Stand the wings against the wall, 36" apart. Shim under the legs until both tops are level and line up under a long straightedge.',f'Hold the cradle between the wings with its top <b>{inch(HS+1.75)} below the bench top</b>. That is your saw\'s table height plus 1 3/4". Back ends are flush with the back rails.','Drive six 1/4" x 3" structural screws through each side: four into the front post, two into the back.'])}
{step(6, ['Find the studs. Turn off the breakers for that wall and check each spot with a live-wire detector. Move the hole if it finds a wire, or if you hit anything hard that is not wood.','Drill a 1/4" hole through each upper back rail in front of two studs, about mid-height.','Drive a 1/4" x 4" structural screw through each into the stud. Drywall anchors will not do.','This keeps the bench from tipping or shifting. Do not skip it.'])}
{step(7, [f'Screw rail J to the wall, level, its bottom edge {inch(ledge)} above the right bench top and its right end in line with the bench. Use a 1/4" x 4" structural screw in each stud, three at least. Follow the same wire checks as step 6, and keep clear of the braces.','Mark brace lines under shelf S: the middle, and 2" in from each end. Glue on braces T, notches at the back, with three 1 5/8" screws into each from above.','Glue lip Y to the front, bottoms flush, with six finish nails.','With a helper, slide the shelf onto the rail until the brace feet touch the wall. Drive five 2" screws down into the rail.','<b>This shelf is for the two router tables only, about 60 lb at most.</b> Do not lean on it.'])}
{step(8, ['Glue M and N, edges lined up. Drive twelve 1 1/4" screws from below, clear of the hole spots.','Drill the leveling and hold-down holes. Hammer the 5/16-18 T-nuts in from below and thread the set screws in from below.','Lower the platform onto the cradle with an even gap at both sides. Set the saw on it.','From above, turn the set screws until the saw\'s table lines up with both tops under the straightedge. Then lift the saw off.','Drill 3/16" pilots into the cradle through the hold-down holes. Drive the washer-head screws snug, not hard. Recheck the level.'])}
{step(9, [f'Unplug the saw. Lift it on in one piece, with a helper. Set its fence {inch(FW)} from the wall, square to the bench.','Slide and swing it fully to check that it clears the wall.','Mark through the four feet, drill 3/8", and bolt it down with washers and lock nuts. Check first that your marks miss the cradle.','Plug it straight into a wall outlet, not a wound-up cord reel, which can overheat.'])}
{step(10, ['Clamp each face V to the front edge of its foot U, bottoms flush. Glue, then six 1 5/8" screws through the face. Check for square.','Knob both fences on, with a fender washer under each knob.','Hold the straightedge along the saw\'s fence and slide each fence to touch it. A hair behind the saw\'s fence is fine. In front is not.','Drop the stop over the right fence and turn in the short knob. Cut a test piece and measure it before a batch.'])}
{step(11, ['Sand the tops to 180 grit. Apply two thin coats of polyurethane, with the garage open. Coat both faces of each door alike, to help it stay flat. Let it dry.','Unplug every tool. The planer and jointer weigh about 75 to 80 lb each, so lift them with a helper.','Tip each tool over the front lip and set it flat on the shelf. The shop vac rolls under the saw.','Carry a tool out to a steady surface before you use it. Do not run or charge anything behind closed doors.'])}
{step(12, ['Pulls: mark 1 1/2" in from the opening edge, 3 1/2" and 7 1/4" down from the top. Check that against your pull\'s holes. Drill 3/16" with scrap clamped behind.','Screw the hinges to the back of each door, centered 4" from the top and bottom. Make two left doors and two right.','Clamp a straight board to the lower rail, its top edge 1/2" below the opening, and rest the doors on it.','Lap each door 1/2" over the frame, with about 1/4" between the pair. Drill pilots and screw the hinges to the frame.','Stick a felt bumper inside each opening corner. The inner doors stop near the platform, so open them gently.'])}
<h3>Using the saw safely</h3>{ul(['Hold the wood tight to the fence, and keep your hands at least 6" from the blade.','Use a stop on one side of the blade only. A piece trapped between a stop and the blade can be thrown.','Let the blade stop before you raise it. Make the first cuts on scrap.'])}''']
sketch_views(f'{OUT}/workbench-miter-station.excalidraw', 'Garage Workbench with Miter Saw Station: 12 ft long, 24 in deep, 38 in at the saw', 'Fasten the bench to the wall studs before you use the saw. Tools are not drawn.',
    {'front': 'FRONT', 'side': 'SIDE', 'top': 'TOP'}, {'lumber': '2x4', 'ply': 'plywood', 'osb': 'OSB', 'pine': 'pine edge', 'paint': 'painted fence', 'metal': 'hardware'}, size=26)
pdf(TITLE, sections, f'{OUT}/plan.pdf', tmp); print(' pdf ok', tmp)
