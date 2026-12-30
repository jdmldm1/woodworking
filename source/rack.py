"""Rolling scrap wood rack, from the earlier 3D Builds design. Run: python rack.py [output folder]"""
import sys, tempfile, os
from wplib import *
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'scrap-lumber-rack'); TITLE = 'Rolling Scrap Wood Rack'
os.makedirs(OUT, exist_ok=True); tmp = tempfile.mkdtemp()
def S(name, L, W, qty, note='', mat='birch', T=.75, src='3/4 birch ply'): return dict(name=name, dim=(L, W, T), qty=qty, mat=mat, note=note, src=src)
IN = 46.5   # length of every panel between the sides
stock = {
 'A': S('Side', 42.4375, 23.75, 2, 'Stepped, 3 board windows'), 'B': S('Base', IN, 22.25, 1), 'C': S('Spine', IN, 35, 1, 'Tallest panel'),
 'D': S('Middle panel', IN, 22.75, 1), 'E': S('Front panel', IN, 14, 1), 'F': S('Board shelf', IN, 7.25, 2), 'G': S('Back apron', IN, 5.25, 1), 'H': S('Shelf lip', IN, 3.5, 2),
 'J': S('Tall bin divider', 26.8125, 7, 2, 'Sloped top'), 'K': S('Short bin divider', 15.5, 6.5, 3, 'Sloped top'), 'L': S('Caster rail', IN, 3.5, 2, 'Lies flat', 'lumber', 1.5, '2x4')}
P = []; C = 24.0; ZB = 7.25; HD = {}
def add(k, s, step, ex=(0,0,0), tag=''): P.append(Part(k, s, step, stock[k]['mat'], ex, tag))
def drill(s, k, pts, y=None, z=None):
    """Clearance holes. pts are (x from the left end of the panel, z) or, for the base, (x, y)."""
    HD[k] = pts; r = 11/128
    for a, b in pts: s = s.cut(cyl((C+a, y-.1, b), r, .95, (0, 1, 0)) if z is None else cyl((C+a, b, z-.1), r, .95))
    return s
X0, X1 = .75, 47.25
rail_x = (-20, -7, 7, 20); five = (-18, -9, 0, 9, 18); four = (-18, -6, 6, 18); kx = (-11.8125, 0, 11.8125); jx = (-7.875, 7.875)
add('B', drill(box(X0, X1, .75, 23, 6.5, ZB), 'B', [(x, y) for y in (2.5, 7.625, 15.375, 21.25) for x in four], z=6.5), 1)
for y in (.75, 19.5): add('L', box(X0, X1, y, y+3.5, 5, 6.5), 1, (0, 0, -8))
add('C', drill(box(X0, X1, 15, 15.75, ZB, 42.25), 'C', [(x, z) for z in (12, 26) for x in jx] + [(x, z) for z in (19.125, 31.125) for x in five], y=15), 2, (0, 14, 8))
for z in (18.75, 30.75): add('F', box(X0, X1, 15.75, 23, z, z+.75), 2, (0, 25, 8))
for x in jx: add('J', prism_x([(8, ZB), (15, ZB), (15, ZB+26.8125), (8, ZB+22.75)], C+x-.375, C+x+.375), 3, (0, 4, 8))
add('D', drill(box(X0, X1, 7.25, 8, ZB, 30), 'D', [(x, z) for z in (10, 18) for x in kx] + [(x, z) for z in (12, 24) for x in jx], y=7.25), 4, (0, -7, 8))
for x in kx: add('K', prism_x([(.75, ZB), (7.25, ZB), (7.25, ZB+15.5), (.75, ZB+11.75)], C+x-.375, C+x+.375), 4, (0, -17, 8))
add('E', drill(box(X0, X1, 0, .75, 5, 19), 'E', [(x, 5.75) for x in rail_x] + [(x, z) for z in (10, 16) for x in kx], y=0), 6, (0, -28, 0))
add('G', drill(box(X0, X1, 23, 23.75, 5, 10.25), 'G', [(x, 5.75) for x in rail_x] + [(x, 6.875) for x in (-13.5, 0, 13.5)], y=23), 7, (0, 36, 0))
for z in (18.75, 30.75): add('H', drill(box(X0, X1, 23, 23.75, z, z+3.5), 'H', [(x, z+.375) for x in five], y=23), 7, (0, 36, 8))
prof = [(0, 5), (23.75, 5), (23.75, 46.5), (22.75, 47.4375), (15, 42.9375), (15, 35.5), (7.25, 31), (7.25, 24.1875), (0, 20)]
SH = [(.375, 8), (.375, 12), (.375, 16), (5, 6.875), (11.5, 6.875), (18, 6.875), (7.625, 11), (7.625, 19), (7.625, 27), (15.375, 11), (15.375, 22), (15.375, 33), (15.375, 40), (23.375, 8.75), (23.375, 19.25), (23.375, 21), (23.375, 31.25), (23.375, 33)]
HH = [(8.5, 28), (14.5, 28)]; WIN = [(7.25, 17.25), (19.5, 29.5), (31.5, 41)]
def side(x):
    s = prism_x(prof, x, x+.75)
    for a, b in WIN: s = s.cut(cq.Workplane('XY').box(2, 6.25, b-a).edges('|X').fillet(.25).translate((x+.375, 19.125, (a+b)/2)).val())
    for y, z in SH: s = s.cut(cyl((x-.1, y, z), 11/128, .95, (1, 0, 0)))
    for y, z in HH: s = s.cut(cyl((x-.1, y, z), .1, .95, (1, 0, 0)))
    return s.Solids()[0]
add('A', side(0), 8, (-16, 0, 0), 'l'); add('A', side(47.25), 8, (16, 0, 0), 'r')
for x in (3.5, 44.5):
    for y in (1.95, 21.8):
        P.append(Part('Caster', fuse(box(x-1.8125, x+1.8125, y-1.1875, y+1.1875, 4.9, 5), cyl((x, y, 4.3), 1.05, .6), box(x-1, x+.9, y-.875, y-.75, 2, 4.4), box(x-1, x+.9, y+.75, y+.875, 2, 4.4), cyl((x, y-.625, 2), 2, 1.25, (0, 1, 0)), cyl((x, y-.95, 2), .2, 1.9, (0, 1, 0))), 9, 'metal', (0, 0, -16)))
for x, d in ((0, -1), (48, 1)):
    h = [cyl((x, y, 28), .25, 1.6, (d, 0, 0)) for y, _ in HH] + [cyl((x+d*1.6, 8.25, 28), .25, 6.5, (0, 1, 0))]
    P.append(Part('Pull handle', fuse(*h), 10, 'metal', (d*24, 0, 0))); P.append(Part('Load label', box(min(x, x+d*.02), max(x, x+d*.02), 10, 13, 19.5, 24.5), 10, 'label', (d*24, 0, 0)))

boards, lb = pack1d(stock, 'L')
s1 = sheet(('V', [(IN, ('H', [(35, 'C'), (7.25, 'F'), (3.5, 'H')])), (None, ('H', [(22.25, ('V', [(IN, 'B')])), (7.25, ('V', [(IN, 'F')])), (5.25, ('V', [(IN, 'G')])), (3.5, ('V', [(IN, 'H')])), (6.5, ('V', [(15.5, 'K')]*3))]))]))
s2 = sheet(('V', [(42.4375, ('H', [(23.75, 'A')]*2)), (22.75, ('H', [(IN, 'D')])), (14, ('H', [(IN, 'E')])), (7, ('H', [(26.8125, 'J')])), (7, ('H', [(26.8125, 'J')]))]))
log = check(P, stock, [(96, .5, boards)], [s1, s2]); W = weight(P)
print('RACK', len(boards), 'boards, minimum possible', lb, '\n', '\n '.join(log), '\n wood weight', W)
STEPS = ['Screw the base to the rails', 'Fasten the spine to the shelves', 'Add the two tall dividers', 'Add the middle panel and short dividers', 'Attach the base', 'Attach the front panel', 'Add the back apron and lips', 'Screw on both sides', 'Bolt on the casters', 'Add the handles and load labels']
viewer(TITLE, P, stock, STEPS, f'{OUT}/3d-viewer.html', {'Caster': 'Swivel caster, 4" wheel, 5" tall', 'Pull handle': 'Pull handle, 6" between screws', 'Load label': 'Load label'}); print(' CAD solids', cad(P, stock, f'{OUT}/scrap-lumber-rack'))

ISO = (.75, -1.15, .75); BACK = (.8, 1.1, .7); full = [(p, COL[p.mat], (0,0,0), 1) for p in P]
import random as _r; rr = _r.Random(4); front_scr, back_scr = [], []  # nosec B311  # seeded layout search, not security
def sc(L, x0, x1, y0, y1, z0, z1, c='#c08f58'): L.append((Part('scrap', box(x0, x1, y0, y1, z0, z1), 0), c, (0,0,0), 1))
for i in range(4):
    x = .95+11.8125*i
    for j in range(3): sc(front_scr, x+j*3.6, x+j*3.6+[2.5, 3.3, 1.5][(i+j) % 3], 2+rr.random(), 5+rr.random()*1.5, ZB, ZB+12+rr.random()*8)
for i in range(3):
    x = .95+15.75*i
    for j in range(4): sc(front_scr, x+j*3.6, x+j*3.6+[1.5, 2.5, .75, 3.3][(i+j) % 4], 9.2+rr.random(), 11.5+rr.random()*2.5, ZB, ZB+28+rr.random()*20, '#cfa66b')
for z, ln, w, t, c in ((ZB, 96, 5.5, 1.5, '#dcb27c'), (ZB+1.5, 84, 3.5, 1.5, '#c08f58'), (19.5, 84, 3.5, .75, '#b98652'), (20.25, 72, 5.5, .75, '#dcb27c'), (31.5, 72, 3.5, .75, '#b8704a')): sc(back_scr, 24-ln/2, 24+ln/2, 16.6, 16.6+w, z, z+t, c)
_, sz = render(f'{tmp}/hero.png', full+front_scr+back_scr, ISO, (2000, 1450)); hero = fig(f'{tmp}/hero.png', sz, style='max-width:6.3in;margin:0 auto')
_, sz = render(f'{tmp}/back.png', full+back_scr, (.6, 1.2, .5), (2000, 1300)); backf = fig(f'{tmp}/back.png', sz, cap='From the back. Long boards lie on three levels and slide out through the windows.', style='max-width:5.6in;margin:0 auto')
def stepimg(n, view=ISO):
    shown = [p for p in P if p.step <= n and not (n in (2, 3, 4) and p.step == 1)]; new = {5: (1,)}.get(n, (n,))
    _, s = render(f'{tmp}/s{n}.png', [(p, COL[p.mat] if p.step in new else COL['old'], (0,0,0), 1) for p in shown], view, (1100, 950)); return fig(f'{tmp}/s{n}.png', s, style='max-width:2.45in;margin:0 auto')
mk, kk = [], []
for k in stock:
    p = [r for r in P if r.key == k]; p = p[0] if k in 'BCDEG' else p[-1] if k != 'L' else p[0]; b = p.bb(); kk.append(k); fx = {'C': .85, 'D': .88, 'E': .85, 'B': .9, 'G': .97, 'H': .97, 'F': .95, 'L': .9}.get(k, .5); fz = {'C': .93, 'D': .85, 'J': .9, 'K': .85, 'A': .25}.get(k, .5)
    mk.append((b[0]+(b[1]-b[0])*fx+p.ex[0], b[2]+(b[3]-b[2])*({'B': .1}.get(k, .5))+p.ex[1], b[4]+(b[5]-b[4])*fz+p.ex[2]))
pts, sz = render(f'{tmp}/ex.png', [(p, COL[p.mat], p.ex, 1) for p in P], (.7, -1.1, .85), (1900, 1600), marks=mk); exf = fig(f'{tmp}/ex.png', sz, callouts(pts, kk, 24), 'Exploded view. Letters match the cut list.')
T = max(p.bb()[5] for p in P)
front = drawing(tmp, 'front', full, 'front', (-9, 57, -9, 52), [('h', 0, 48, -6), ('v', 0, T, -5), ('v', 5, 19, 51), ('v', 0, 5, 51), ('h', C-11.8125+.375, C-.375, 13)], 'Front view.', fs=34)
sidev = drawing(tmp, 'side', full, 'side', (-9, 33, -9, 52), [('h', 0, 23.75, -6), ('v', 0, T, 28.5), ('v', 0, 20, -4)], 'Right side view, front of the rack at left.', fs=34)
topv = drawing(tmp, 'top', full, 'top', (-9, 57, -7, 29), [('h', 0, 48, -4), ('h', .75, C-11.8125-.375, 4), ('h', .75, C-7.875-.375, 11.5), ('v', .75, 7.25, 51), ('v', 8, 15, 51), ('v', 15.75, 23, 51)], 'Top view. The numbers inside the bins are clear openings.', fs=30)
q = Part('A', [p for p in P if p.tag == 'r'][0].solid.translate(cq.Vector(0, 0, -5)), 0, 'birch'); H = lambda z: z-5
sideA = drawing(tmp, 'A', [(q, COL['birch'], (0,0,0), 1)], 'side', (-13, 38, -9, 50),
 [('h', 0, 23.75, -6), ('h', 0, 7.25, -2.5), ('h', 0, 15, 47.5), ('h', 15, 22.75, 47.5), ('v', 0, 15, -3), ('v', 0, H(24.1875), -7), ('v', 0, 26, -11), ('v', 0, H(35.5), 27), ('v', 0, H(42.9375), 30.5), ('v', 0, H(47.4375), 34), ('v', 0, 41.5, 37), ('h', 16, 22.25, 10), ('v', 14.5, 24.5, 19.1), ('v', 2.25, 12.25, 24.9)], 'Right side A, seen from outside. Heights run up from the bottom edge of the panel.', fs=30)
def dv(k, b0, w, dims, cap):
    p = [r for r in P if r.key == k][0]; q = Part(k, p.solid.translate(cq.Vector(0, -b0, -ZB)), 0, 'birch'); return drawing(tmp, f'd{k}', [(q, COL['birch'], (0,0,0), 1)], 'side', (-6, 14, -5, 28), dims, cap, fs=26)
dJ = dv('J', 8, 7, [('h', 0, 7, -2), ('v', 0, 22.75, -2), ('v', 0, 26.8125, 9.5)], 'J, tall divider'); dK = dv('K', .75, 6.5, [('h', 0, 6.5, -2.6), ('v', 0, 11.75, -2), ('v', 0, 15.5, 9)], 'K, short divider')
def places(k, z0, flt=lambda p: True):   # hole positions measured on the loose panel
    rows = {}
    for x, z in HD[k]:
        if flt((x, z)): rows.setdefault(z-z0, []).append(x+23.25)
    return '; '.join(f'<b>{inch(z)}</b> up: {", ".join(fr(x) for x in sorted(xs))}' for z, xs in sorted(rows.items()))
is5 = lambda p: p[0] in five; isj = lambda p: abs(p[0]) == 7.875; isk = lambda p: p[0] in kx
holes = table(['Panel', 'Holes: height above the bottom edge, then distances from the left end (in)', 'Countersink'], [
 ['B base', places('B', .75).replace(' up', ' from the front edge'), 'Rows at 1 3/4" and 20 1/2" on top. Rows at 6 7/8" and 14 5/8" underneath.'],
 ['C spine', places('C', ZB, is5) + '<br>' + places('C', ZB, isj), 'First two rows on the front face. Last two rows on the back.'],
 ['D middle panel', places('D', ZB, isk) + '<br>' + places('D', ZB, isj), 'First two rows on the back face. Last two rows on the front.'],
 ['E front panel', places('E', 5), 'Front face'], ['G back apron', places('G', 5), 'Back face'], ['H shelf lip', places('H', 30.75), 'Back face']])
sh = {}
for y, z in SH: sh.setdefault(y, []).append(H(z))
sideh = table(['Distance from the front edge', 'Heights above the bottom edge (in)'], [[inch(y), ', '.join(fr(z) for z in zs)] for y, zs in sh.items()])
views = {1: (.75, -1.1, -.45), 2: BACK, 5: (.75, -1.1, -.45), 7: BACK, 9: (.75, -1.1, -.45)}; im = {n: stepimg(n, views.get(n, ISO)) for n in range(1, 11)}
step = lambda n, xs: f'<div class="step"><div>{im[n]}</div><div><h3>{n}. {STEPS[n-1]}</h3>{ol(xs)}</div></div>'
nscrew = sum(len(v) for v in HD.values()) + len(HD['H']) + 2*len(SH)
print(' screws', nscrew, 'height', T)
sections = [
f'''<h1>{TITLE}</h1><p>A cart that sorts scrap by length. Blocks stand in front, trim and strips stand behind them, and long boards lie flat across the back on three levels.</p>{hero}
<div class="facts"><div><b>48 x 23 3/4 x {fr(T)} in</b>length, depth, height</div><div><b>{len(boards)} board</b>2x4x8</div><div><b>2 sheets</b>3/4 birch plywood, 4x8</div><div><b>about {W} lb</b>wood only, empty</div></div>
<h3>What goes where</h3>{table(['Space','Clear size','Best for'],[['4 short bins','11 1/16" x 6 1/2", 11 3/4" high in front','Blocks and offcuts'],['3 tall bins','15" x 7", 22 3/4" high in front','Trim, strips and moldings'],['3 board levels','7 1/4" deep. Windows are 6 1/4" wide.','1x6 or 2x6 and narrower, up to about 8 ft, sticking out both ends']])}''',
f'''<h2>Tools and materials</h2><div class="two"><div><h3>Lumber and sheet goods</h3>{table(['Qty','Item'],[[2,'3/4" birch plywood, 4x8, sanded and flat'],[len(boards),'2x4x8, straight and dry']])}<h3>Hardware</h3>{table(['Qty','Item','Use'],[[nscrew,'#8 x 2" flat-head wood screws. Buy a box of 125 or more.','All joints'],[4,'4" swivel casters with total lock, 5" tall, rated 300 lb or more each','Corners'],[16,'1/4" x 1 1/4" hex lag screws, washers','Casters'],[2,'Pull handles, 6" between screws, with 10-32 x 1" machine screws','Sides'],[2,'Vinyl labels, 3" x 5"','Load limits']])}</div>
<div><h3>Supplies</h3>{ul(['Wood glue, 16 oz','120 and 180 grit sandpaper','Water-based polyurethane, 1 quart, optional'])}<h3>Tools</h3>{ul(['Circular or track saw with a plywood blade','Table saw and miter saw','Jigsaw with a fine wood blade','Drill and driver, #8 countersink bit (11/64")','1/8", 3/16", 13/64" and 1/2" bits, socket for the lags','Long straightedge, speed square, tape','4 or more bar clamps, 24" or longer','Eye, ear and dust protection'])}</div></div>
<h3>Check the plywood first</h3><p>Measure a sheet's edge. If it is 23/32" and not a full 3/4", rip base B 1/16" narrower than listed, so its back edge stays flush with the shelves.</p>{backf}''',
f'<h2>Cut list</h2>{cut_table(stock)}<p>Side A lists the smallest rectangle it comes from. The shape is on the "Sides and dividers" page.</p><h2 style="margin-top:12pt">Exploded view</h2><div style="width:74%;margin:0 auto">{exf}</div>',
f'<h2>Dimensions</h2><div class="two" style="grid-template-columns:1.45fr 1fr;align-items:end">{front}{sidev}</div><div style="width:78%;margin:0 auto">{topv}</div>',
f'''<h2>Cut diagrams</h2><p>Red numbers give the cut order. Every cut runs the full width of the piece in hand. Kerf is 1/8". Leave the factory edges on, and lay the sheet good face down for a circular or track saw.</p><div style="width:88%;margin:0 auto"><h3>Plywood sheet 1</h3>{svg_sheet(s1, stock)}<h3>Plywood sheet 2</h3>{svg_sheet(s2, stock)}</div><h3>2x4</h3>{svg_boards(boards, stock)}
<p>Cut every panel that spans between the sides (B, C, D, E, F, G, H) to {inch(IN)} with one setting. If they differ, the sides will not sit flat.</p>''',
f'''<h2>Sides and dividers</h2><div style="display:grid;grid-template-columns:2.9fr 1fr;gap:10pt;align-items:center;width:92%;margin:0 auto"><div>{sideA}</div><div>{dJ}{dK}</div></div>
{ol(['Draw one side: three 30° slopes, the clipped top corner and three windows. The windows start 16" from the front edge.','Tape both sides together, inside faces touching, lined up at the back and bottom.','Cut the steps with a jigsaw. Saw the long slopes against a straightedge.','For each window, drill 1/2" holes in the corners, centered 1/4" in from both lines. Jigsaw from hole to hole.',f'Windows, bottom to top: {inch(2.25)} to {inch(12.25)}, {inch(14.5)} to {inch(24.5)}, and {inch(26.5)} to {inch(36)} above the bottom edge.','Mark the slope on J and K, clamp each one down, and cut on the waste side. Match the others to the first.'])}''',
f'''<h2>Screw holes</h2><p>Drill 11/64" clearance holes through the faces now, with scrap behind. Drill the 1/8" pilot holes in the edges later, during assembly, using these as guides.</p>{holes}
<h3>Sides A</h3>{sideh}<p>Drill the two handle holes 13/64", 23" up and 8 1/2" and 14 1/2" from the front edge. Drill the taped pair together, then separate it and countersink the <b>outer</b> face of each, so you have a left and a right. Do not countersink the handle holes.</p>''',
f'''<h2>Assembly</h2><p>First sand every face to 180 grit and round over each edge that hands touch. At every joint: glue, clamp, drill a 1/8" pilot, then drive 2" screws until just flush.</p>
{step(1, ['Set both rails L flat, flush with the long edges of base B.','Glue, then screw down through the base: the two outer rows of holes.'])}
{step(2, ['Stand both shelves F on a long edge, like legs. Lay spine C on top of them, front face up.',f'Set the undersides of the shelves {inch(11.5)} and {inch(23.5)} from the bottom edge of the spine.','Check for square, then drive five screws into each shelf.'])}
{step(3, ['Stand dividers J on their front edges. Turn the spine over onto them, shelves up.',f'Center them {inch(23.25-7.875)} from each end, bottoms flush with the spine. That leaves three equal 15" bins.','Screw down through the spine, two screws each.'])}
{step(4, ['Stand dividers K on their front edges. Lay middle panel D on them, back face up.','Center one on the panel and the others 11 13/16" to each side, bottoms flush. Two screws each.','Rest the spine on its shelf edges, tall dividers up. Lay the middle panel on them, short dividers up.','Line up the ends and bottom edges. Drive two screws into each tall divider.'])}
{step(5, ['Leave the assembly lying on its shelf edges. Stand the base on its back edge and clamp it against the panel bottoms.','Line up the ends. Screw through the base into both panels, four screws each.'])}
{step(6, ['Lay front panel E on the short dividers, bottom edge flush with the bottom of the rail.','Screw into the rail and all three dividers.'])}
{step(7, ['With a helper, roll the assembly onto its front panel.','Set apron G flush with the bottom of the rail. Screw it to the rail and to the edge of the base.','Set each lip H flush with the underside of its shelf, and screw it on.'])}
{step(8, ['Stand each side A on its front edge, countersinks out.','Line it up with the front panel and the bottom of the rails. Clamp, and check that the panels sit square.','Drive all 18 screws per side. Let the glue dry overnight.'])}
{step(9, ['Keep the rack on its front. Set each caster plate on a rail, flush with the rail\'s outer long edge and 15/16" in from its end.','Mark your own caster\'s holes. Drill 3/16" pilots 1 1/4" deep, with tape on the bit as a stop.','Drive the lag screws snug with a socket.'])}
{step(10, ['Lock all four casters and tip the rack up with a helper.','Hold each handle outside and drive its screws from inside the bin.','Stick a load label under each handle. Add two coats of polyurethane if you like.'])}
<div style="break-inside:avoid"><h2 style="margin-top:14pt">Load it safely</h2>{table(['Level','Limit'],[['Bottom boards','150 lb'],['Middle shelf','75 lb'],['Top shelf','50 lb']])}{ul(['Load the bottom first. A top-heavy rack can tip.','Put some weight in the front bins to balance the boards at the back.','Keep long boards centered, so the ends stick out evenly. Mark the ends with tape. They sit at shin, thigh and waist height.','Test it: roll it a short way empty, then lightly loaded. Stop if it leans or a joint moves.','Lock the casters whenever it is parked, and before you slide boards in or out.'])}<p>The limits come from the earlier design and have not been load tested on a built rack.</p></div>''']
sketch_views(f'{OUT}/scrap-lumber-rack.excalidraw', f'Rolling Scrap Wood Rack: 48 x {inch(23.75)[:-1]} x {inch(T)[:-1]} in', 'Lock the casters before you load it. Put the heaviest boards at the bottom.',
    {'front': 'FRONT', 'side': 'SIDE', 'top': 'TOP'}, {'birch': '3/4" birch plywood', 'label': 'load label', 'metal': 'hardware'})
pdf(TITLE, sections, f'{OUT}/plan.pdf', tmp); print(' pdf ok', tmp)
