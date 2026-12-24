"""Rolling scrap lumber rack. Run: python rack.py"""
import tempfile, os
from wplib import *
OUT = os.path.join(HERE, '..', 'scrap-lumber-rack'); TITLE = 'Rolling Scrap Lumber Rack'
os.makedirs(OUT, exist_ok=True); tmp = tempfile.mkdtemp()
def S(name, L, W, qty, mat='ply', note=''): return dict(name=name, dim=(L, W, 1.5 if mat == 'lumber' else .75), qty=qty, mat=mat, note=note)
stock = {
 'A': S('Base rail', 48, 3.5, 2, 'lumber', 'Lies flat'), 'B': S('Base crosspiece', 17, 3.5, 3, 'lumber', 'Lies flat'),
 'C': S('Deck', 48, 24, 1), 'D': S('Back', 48, 36, 1), 'E': S('Sheet divider', 46.5, 35, 1, note='2 dados, front face'),
 'F': S('Middle divider', 46.5, 23, 1, note='Dados on both faces'), 'G': S('Front', 46.5, 11, 1, note='3 dados, back face'),
 'H': S('Left end', 36, 23.25, 1, note='Sloped front corner'), 'J': S('Right end', 36, 23.25, 1, note='Sloped, with sheet opening'),
 'K': S('Tall bin divider', 20, 9, 2), 'L': S('Short bin divider', 10, 9, 3)}
P = []; Z = 7.25
def add(k, s, step, ex=(0,0,0)): P.append(Part(k, s, step, stock[k]['mat'], ex))
Lx = [.75+11.0625+i*11.8125 for i in range(3)]; Kx = [15.75, 31.5]
add('G', cut(box(.75, 47.25, 0, .75, Z, Z+11), *[box(x, x+.75, .5, .75, Z, Z+10.375) for x in Lx]), 1, (0, -24, 0))
add('F', cut(box(.75, 47.25, 9.25, 10, Z, Z+23), *[box(x, x+.75, 9.25, 9.5, Z, Z+10.375) for x in Lx], *[box(x, x+.75, 9.75, 10, Z, Z+20.375) for x in Kx]), 1)
add('E', cut(box(.75, 47.25, 18.5, 19.25, Z, Z+35), *[box(x, x+.75, 18.5, 18.75, Z, Z+20.375) for x in Kx]), 1, (0, 24, 0))
for x in Kx: add('K', box(x, x+.75, 9.75, 18.75, Z, Z+20), 1, (0, 12, 0))
for x in Lx: add('L', box(x, x+.75, .5, 9.5, Z, Z+10), 1, (0, -12, 0))
prof = [(0, Z), (23.25, Z), (23.25, Z+36), (17.5, Z+36), (0, Z+11)]
add('H', prism_x(prof, 0, .75), 2, (-14, 0, 0)); add('J', cut(prism_x(prof, 47.25, 48), box(47, 49, 19.25, 23.25, Z, Z+32)), 2, (14, 0, 0))
add('C', box(0, 48, 0, 24, 6.5, Z), 3, (0, 0, -9)); add('D', box(0, 48, 23.25, 24, Z, Z+36), 4, (0, 38, 0))
for y in (0, 20.5): add('A', box(0, 48, y, y+3.5, 5, 6.5), 5, (0, 0, -16))
for x in (0, 22.25, 44.5): add('B', box(x, x+3.5, 3.5, 20.5, 5, 6.5), 5, (0, 0, -16))
for x in (2.1, 45.9):
    for y in (2.35, 21.65):
        yy = y - .0; d = 1 if y < 12 else -1
        P.append(Part('Caster', fuse(box(x-2, x+2, y-2.25, y+2.25, 4.8, 5), box(x-.9, x-.72, y-.8, y+.8, 2, 4.8), box(x+.72, x+.9, y-.8, y+.8, 2, 4.8), cyl((x-.62, y, 2), 2, 1.24, (1, 0, 0)), cyl((x-.9, y, 2), .25, 1.8, (1, 0, 0))), 5, 'metal', (0, 0, -23)))
L1, lb = pack1d(stock, 'AB')
s1 = sheet(('V', [(36, 'D'), (24, 'C'), (35, ('H', [(46.5, 'E')]))]))
s2 = sheet(('V', [(36, ('H', [(23.25, 'H'), (23.25, 'J')])), (23, ('H', [(46.5, 'F')])), (11, ('H', [(46.5, 'G')])), (20, ('H', [(9, 'K')]*2 + [(9, ('V', [(10, 'L')]))]*3))]))
log = check(P, stock, L1, [s1, s2]); W = weight(P)
print('RACK', len(L1), 'boards, minimum possible', lb, '\n', '\n '.join(log), '\n wood weight', W)
STEPS = ['Join the bins', 'Add the two ends', 'Fit the deck', 'Attach the back', 'Build the base and add casters']
viewer(TITLE, P, stock, STEPS, f'{OUT}/3d-viewer.html', {'Caster': 'Swivel caster, 4" wheel'}); print(' CAD solids', cad(P, stock, f'{OUT}/scrap-lumber-rack'))
ISO = (.75, -1.15, .75); full = [(p, COL[p.mat], (0,0,0), 1) for p in P]
import random as _r; rr = _r.Random(4); scr = []
def sc(x0, x1, y0, y1, h, m='lumber'): scr.append((Part('scrap', box(x0, x1, y0, y1, Z, Z+h), 0, m), {'lumber': '#c08f58', 'ply': '#e0c591'}[m], (0,0,0), 1))
for i in range(4):
    x = [.9, 12.7, 24.5, 36.3][i]
    for j in range(3): sc(x+j*3.5, x+j*3.5+[2.5, 3, 1.5][(i+j) % 3], 1.2+rr.random()*2, 6+rr.random()*2, 12+rr.random()*8)
for i in range(3):
    x = [.9, 16.7, 32.4][i]
    for j in range(5): sc(x+j*2.8, x+j*2.8+1.5, 10.6+rr.random()*2, 15+rr.random()*2.5, 28+rr.random()*17)
sc(2, 40, 19.5, 20.2, 29, 'ply'); sc(6, 47, 20.4, 21.1, 24, 'ply'); sc(1, 30, 21.3, 21.8, 31, 'ply')
_, sz = render(f'{tmp}/hero.png', full+scr, ISO, (1800, 1500)); hero = fig(f'{tmp}/hero.png', sz, style='max-width:5.4in;margin:0 auto')
def stepimg(n, view=ISO):
    _, s = render(f'{tmp}/s{n}.png', [(p, COL[p.mat] if p.step == n else COL['old'], (0,0,0), 1) for p in P if p.step <= n], view, (1100, 950)); return fig(f'{tmp}/s{n}.png', s, style='max-width:2.55in;margin:0 auto')
mk, kk = [], []
for k in stock:
    p = [r for r in P if r.key == k][0 if k in 'AEFGCJD' else -1]; b = p.bb(); kk.append(k); fx = {'E': .8, 'D': .85, 'F': .9, 'C': .8, 'A': .93}.get(k, .5)
    fz = {'E': .9, 'D': .9, 'F': .85, 'K': .85, 'L': .8}.get(k, .5); mk.append((b[0]+(b[1]-b[0])*fx+p.ex[0], b[2]+(b[3]-b[2])*(.35 if k == 'C' else .5)+p.ex[1], b[4]+(b[5]-b[4])*fz+p.ex[2]))
pts, sz = render(f'{tmp}/ex.png', [(p, COL[p.mat], p.ex, 1) for p in P], (.7, -1.1, .85), (1900, 1700), marks=mk); exf = fig(f'{tmp}/ex.png', sz, callouts(pts, kk, 24), 'Exploded view. Letters match the cut list.')
T = Z+36
front = drawing(tmp, 'front', full, 'front', (-9, 57, -9, 49), [('h', 0, 48, -6), ('v', 0, T, -5), ('v', Z, Z+11, 51), ('v', 0, Z, 51), ('v', Z, Z+23, 54.5)], 'Front view.', fs=34)
side = drawing(tmp, 'side', full, 'side', (-9, 33, -9, 49), [('h', 0, 24, -6), ('v', 0, T, 28.5), ('v', Z, Z+11, -4), ('h', 19.25, 23.25, 46), ('v', Z, Z+32, 21.25)], 'Right side view, front of the rack at left. Sheet goods slide in through the 4" x 32" opening.', fs=34)
topv = drawing(tmp, 'top', full, 'top', (-9, 57, -7, 29), [('h', 0, 48, -4), ('h', .75, Lx[0], 4.5), ('h', .75, Kx[0], 14), ('v', .75, 9.25, 51), ('v', 10, 18.5, 51), ('v', 19.25, 23.25, 51)], 'Top view. The numbers inside the bins are clear openings.', fs=30)
# dado and end layout drawings (view inches, from the parts themselves)
def panel(k, face, dims, cap):
    p = [r for r in P if r.key == k][0]; q = Part(k, p.solid.translate(cq.Vector(-.75, 0, -Z)), 0, 'ply'); b = q.bb(); h = b[5]
    if face == 'back': q = Part(k, q.solid.rotate(cq.Vector(23.25, 0, 0), cq.Vector(23.25, 0, 1), 180), 0, 'ply')
    return drawing(tmp, f'd{k}{face}', [(q, COL['ply'], (0,0,0), 1)], 'front', (-6, 52, -6, h+5), dims, cap, fs=30)
l0 = [x-.75 for x in Lx]; k0 = [x-.75 for x in Kx]
dF = panel('F', 'front', [('h', 0, l0[0], 16), ('h', 0, l0[1], 18.5), ('h', 0, l0[2], 21), ('v', 0, 10.375, -2.5), ('h', 0, 46.5, -3)], 'F, front face (short bins). Dimensions run from the left end to the left side of each dado.')
kb = [46.5-k-.75 for k in k0]
dFb = panel('F', 'back', [('h', 0, kb[1], 21.6), ('h', 0, kb[0], 26), ('v', 0, 20.375, -2.5)], 'F, back face (tall bins). E has the same two dados on its front face.')
def endp(k, dims, cap):
    p = [r for r in P if r.key == k][0]; q = Part(k, p.solid.translate(cq.Vector(0, 0, -Z)), 0, 'ply'); return drawing(tmp, f'e{k}', [(q, COL['ply'], (0,0,0), 1)], 'side', (-6, 29, -6, 41), dims, cap, fs=34)
eH = endp('H', [('h', 0, 23.25, -3), ('v', 0, 11, -3), ('v', 0, 36, 26.5), ('h', 0, 17.5, 38.5)], 'H, left end')
eJ = endp('J', [('h', 0, 19.25, -3), ('h', 19.25, 23.25, -3), ('v', 0, 32, 21.25), ('v', 32, 36, 26), ('v', 0, 11, -3), ('h', 0, 17.5, 38.5)], 'J, right end, seen from outside')
im = {1: stepimg(1), 2: stepimg(2), 3: stepimg(3, (.75, -1.1, -.45)), 4: stepimg(4, (.8, 1.1, .7)), 5: stepimg(5, (.75, -1.1, -.45))}
step = lambda n, xs: f'<div class="step"><div>{im[n]}</div><div><h3>{n}. {STEPS[n-1]}</h3>{ol(xs)}</div></div>'
nb = len(L1)
sections = [
f'''<h1>{TITLE}</h1><p>A cart that sorts offcuts by length, so you can see everything and dig for nothing. Short pieces stand at the front, longer ones behind them, and plywood offcuts slide in from the right end.</p>{hero}
<div class="facts"><div><b>48 x 24 x {fr(T)} in</b>length, depth, height</div><div><b>{nb} boards</b>2x4x8</div><div><b>2 sheets</b>3/4 plywood, 4x8</div><div><b>about {W} lb</b>wood only, empty</div></div>
<h3>What goes where</h3>{table(['Space','Clear size','Best for'],[['4 short bins','11 1/16" x 8 1/2", 10" to 11" high','Pieces about 8" to 24" long'],['3 tall bins','15" x 8 1/2", 20" to 23" high','Pieces about 2 to 5 ft long'],['Sheet slot','4" x 46 1/2"','Plywood up to 32" tall from the end. Taller pieces drop in from above.']])}''',
f'''<h2>Tools and materials</h2><div class="two"><div><h3>Lumber and sheet goods</h3>{table(['Qty','Item'],[[nb,'2x4x8 construction lumber (1 1/2" x 3 1/2" actual)'],[2,'3/4" x 4x8 plywood. Sanded pine or shop grade is fine.']])}<h3>Hardware</h3>{table(['Qty','Item','Use'],[[160,'2" wood screws','All panels and the base'],[4,'4" swivel casters, 5" mounted height, at least two with brakes','Corners'],[16,'5/16" x 1 1/2" lag screws, washers','Casters. Match to your plate holes.']])}<p>Choose casters rated for at least 200 lb each. Hardwood offcuts are heavy, and an uneven floor puts most of the load on three wheels.</p></div>
<div><h3>Supplies</h3>{ul(['Wood glue, 8 oz','120 grit sandpaper','Finish, optional'])}<h3>Tools</h3>{ul(['Table saw or track saw','Router with a 3/4" straight bit and a guide, or a dado stack','Bandsaw or jigsaw for the end panels','Drill and driver, 1/8" and 7/32" bits, countersink','Four or more clamps that open to 24"','Square, tape, long straightedge'])}
<h3>Plywood thickness</h3><p>Plywood sold as 3/4" is usually 23/32". Test your dado in scrap. If the divider rattles, use a 23/32" plywood bit. The other sizes do not need to change.</p></div></div>''',
f'<h2>Cut list</h2>{cut_table(stock)}<h2 style="margin-top:14pt">Exploded view</h2><div style="width:88%;margin:0 auto">{exf}</div>',
f'<h2>Dimensions</h2><div class="two" style="grid-template-columns:1.45fr 1fr;align-items:end">{front}{side}</div><div style="width:78%;margin:0 auto">{topv}</div>',
f'''<h2>Cut diagrams</h2><p>Red numbers give the cut order. Every cut runs the full width of the piece in hand. Kerf is 1/8". Both counts are the fewest boards and sheets these parts can come from.</p><div style="width:88%;margin:0 auto"><h3>Plywood sheet 1</h3>{svg_sheet(s1, stock)}<h3>Plywood sheet 2</h3>{svg_sheet(s2, stock)}</div><h3>2x4s</h3>{svg_boards(L1, stock)}''',
f'''<h2>Cutting instructions</h2>{ol(['Break both sheets down with the crosscuts first, in the numbered order. Support the sheet fully on foam or sawhorses.','Cut E, F and G to 46 1/2" together with one fence setting. All three must match, or the ends will not sit flat.','Set the fence to 9" and rip K and L from the 20" piece. Then crosscut the three L to 10".','Cut the 2x4s: two at 48", three at 17". The 17" pieces must match.'])}
<h3>Dados</h3><p>All dados are 3/4" wide and 1/4" deep. They start at the bottom edge and stop 3/8" above the divider, which leaves room for the rounded end the router makes. Clamp G to F, and F to E, bottom edges lined up, and mark across both so they agree. The three dados on the back of G match those on the front of F. The spacing is symmetrical, so it reads the same from either end.</p><div style="width:68%;margin:0 auto">{dF}{dFb}</div>''',
f'''<h2>End panels</h2><div class="two">{eH}{eJ}</div>{ol(['Lay out the slope on H: 11" up the front edge, and 17 1/2" in along the top. Join the marks.','Screw or tape H and J together, waste to waste, and cut both slopes at once on the bandsaw. Smooth the edge while they are still paired.','Separate them. On J only, lay out the sheet opening: 4" wide and 32" tall, open at the bottom and set at the back. It leaves a 4" arm at the top.','Drill a 1/2" hole in the inside corner of the opening before sawing. A sharp corner is where the arm would start to split.'])}
<p>The slope sits above the front, middle and sheet dividers at every point, so no divider edge sticks out past the ends.</p>''',
f'''<h2>Assembly</h2><p>Drill 1/8" pilot holes for every screw that enters a plywood edge. Use glue and 2" screws throughout.</p>
{step(1, ['Stand F on edge. Glue the two K dividers into its back face, bottoms flush, and drive three screws into each from the front.','Turn it around. Glue the three L dividers into the front face, with two screws into each from the back. The two sets are offset, so you can reach every screw.','Glue G onto the L dividers and E onto the K dividers. Screw through the faces.','Check that the bottom edges are level with each other. The deck relies on that.'])}
{step(2, ['Glue and screw H and J to the ends of G, F and E. Front edges and bottoms are flush.','Use a screw every 5" along each divider.','E sits at the front edge of the opening in J. Check that a piece of plywood slides past it freely.'])}
{step(3, ['Turn the assembly upside down with help. It is awkward for one person.','Set deck C in place, flush at the front and at both ends. It extends 3/4" past the ends at the back, and the back sits on that strip.','Glue, then screw through the deck into every panel, about every 6".'])}
{step(4, ['Turn the rack upright. Stand D on the back strip of the deck, against the back edges of H and J.','Screw through D into the full height of H, and into the arm of J with two screws and glue.','Lay the rack on its front. Drive screws through the deck into the bottom edge of D every 6".','The arm on J holds the open corner of the back steady. Do not leave it out.'])}
{step(5, ['Turn the rack upside down again. Lay out the flat base frame on the deck: rails A at front and back, crosspieces B at both ends and the middle.','Glue the frame down and drive 2" screws through the 2x4s into the deck, two rows, every 8". Two inches is the longest that will not come through.','Center a caster over each corner so its plate crosses the joint between A and B. Drill 7/32" pilots, 1 1/2" deep, and fasten with lag screws.','Put the braked casters at the front, where you can reach them.'])}
<h3>Finish and use</h3>{ul(['Ease every top edge with sandpaper or a 1/8" round-over. You will reach across them often.','Load heavy pieces low and spread them end to end. Set the brakes before you load or unload. A tall load at the back makes the rack easier to tip, so push it from the end and not from high on the back.','Keep boards over 5 ft on a wall rack. Standing here, they raise the center of gravity too far.','Set a rule for what stays. For example, give away or throw out anything under 8".'])}''']
pdf(TITLE, sections, f'{OUT}/plan.pdf', tmp); print(' pdf ok', tmp)
