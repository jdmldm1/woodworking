"""Workbench with miter saw station. Run: python bench.py [saw table height, default 4] [output folder]"""
import sys, tempfile, os
from wplib import *
HS = float(sys.argv[1]) if len(sys.argv) > 1 else 4.0   # height of the miter saw's table above its own feet
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', 'workbench-miter-station'); TITLE = 'Workbench with Miter Saw Station'
os.makedirs(OUT, exist_ok=True); tmp = tempfile.mkdtemp()

def S(name, L, W, qty, mat='ply', note='', T=None): return dict(name=name, dim=(L, W, T or (1.5 if mat == 'lumber' else .75)), qty=qty, mat=mat, note=note)
lum = lambda n, L, q, note='': S(n, L, 3.5, q, 'lumber', note)
stock = {
 'A': lum('Leg, full-length half', 33.5, 8, 'Pick the straightest stock'),
 'B': lum('Leg, middle filler', 22.5, 8, 'Sets the gap between rails'),
 'C': lum('Leg, foot filler', 4, 8, 'Cut from offcuts'),
 'D': lum('Depth rail', 25, 8, 'Cut all 8 on one stop'),
 'E': lum('Long stretcher', 95, 2, 'Straight, full board each'),
 'F': lum('Right apron', 42, 2), 'G': lum('Left apron', 12, 2),
 'H': lum('Joist', 22, 2), 'J': lum('Saw deck cleat', 25, 2, 'Same stop as D'),
 'K': S('Right top layer', 48, 30, 2), 'L': S('Left top layer', 30, 18, 2, note='Grain runs the 18" way'),
 'M': S('Saw deck layer', 30, 29.5, 2, note='1/2" narrower than the bay'),
 'N': S('Lower shelf', 95, 17.875, 1), 'P': S('Back panel', 47.75, 17.875, 1, note='Braces the bench end to end'),
 'Q': S('Right fence face', 47.75, 4, 1, note='T-track groove'), 'R': S('Right fence base', 47.75, 4, 1, note='3 bolt slots'),
 'S': S('Left fence face', 18, 4, 1, note='T-track groove'), 'T': S('Left fence base', 18, 4, 1, note='2 bolt slots'),
 'U': S('Fence gusset', 3.25, 3.25, 6, note='Clip one corner at 45°'), 'V': S('Stop block half', 4, 3, 2, note='Glue into a pair')}
P = []
def add(k, s, step, ex=(0,0,0), tag='', mat=None): P.append(Part(k, s, step, mat or stock[k]['mat'], ex, tag))
# leg frames: x of left face, and which side the full-length half (A) is on
frames = [(0, 'L'), (15, 'R'), (48, 'L'), (93, 'R')]
for i, (x, side) in enumerate(frames):
    ax, bx = (x, x+1.5) if side == 'L' else (x+1.5, x); sx = [-16, -6, 6, 16][i]; t = f'f{i}'
    for y, ey in ((2, -7), (23.5, 7)):
        ea = -5 if side == 'L' else 5
        add('A', box(ax, ax+1.5, y, y+3.5, 1, 34.5), 1, (sx+ea, ey, 0), t)
        add('C', box(bx, bx+1.5, y, y+3.5, 1, 5), 1, (sx, ey, -4), t)
        add('B', box(bx, bx+1.5, y, y+3.5, 8.5, 31), 1, (sx, ey, 0), t)
        P.append(Part('Leveling foot', fuse(cyl((x+1.5, y+1.75, 0), .9, .4), cyl((x+1.5, y+1.75, .4), .19, .6)), 2, 'metal', (sx, ey, -8), t))
    for z, ez in ((5, -4), (31, 5)): add('D', box(bx, bx+1.5, 2, 27, z, z+3.5), 2, (sx, 0, ez), t)
add('E', box(.5, 95.5, 5.5, 7, 8.5, 12), 3, (0, -16, 0)); add('E', box(.5, 95.5, 22, 23.5, 8.5, 12), 3, (0, 16, 0))
for y, ey in ((2, -16), (25.5, 16)):
    add('F', box(51, 93, y, y+1.5, 31, 34.5), 4, (6, ey, 6)); add('G', box(3, 15, y, y+1.5, 31, 34.5), 4, (-11, ey, 6))
for x in (64, 78.5): add('H', box(x, x+1.5, 3.5, 25.5, 31, 34.5), 4, (6, 0, 9))
add('N', box(.5, 95.5, 5.5625, 23.4375, 12, 12.75), 5, (0, 0, 5))
add('P', box(48.125, 95.875, 27, 27.75, 16.625, 34.5), 5, (6, 30, 0))
ct = 34.5 - HS
add('J', box(18, 19.5, 2, 27, ct-3.5, ct), 6, (4, 0, 0)); add('J', box(46.5, 48, 2, 27, ct-3.5, ct), 6, (-4, 0, 0))
for n in (0, 1):
    z = 34.5 + .75*n; e = 14 + 6*n
    add('K', box(48, 96, 0, 30, z, z+.75), 7, (8, 0, e)); add('L', box(0, 18, 0, 30, z, z+.75), 7, (-10, 0, e))
    z = ct + .75*n; add('M', box(18.25, 47.75, 0, 30, z, z+.75), 8, (0, 0, e))
FY = 15.0
def slot(x): return fuse(box(x-.16, x+.16, FY+2.1, FY+3.4, 35, 38))
def fence(face, base, x0, x1, bolts, guss, ex):
    add(face, cut(box(x0, x1, FY, FY+.75, 36, 40), box(x0, x1, FY, FY+.375, 38.625, 39.375)), 9, ex)
    add(base, cut(box(x0, x1, FY+.75, FY+4.75, 36, 36.75), *[slot(b) for b in bolts]), 9, (ex[0], ex[1]+8, ex[2]-4))
    for g in guss:
        y, z = FY+.75, 36.75; add('U', prism_x([(y, z), (y+3.25, z), (y+3.25, z+.75), (y+.75, z+3.25), (y, z+3.25)], g, g+.75), 9, (ex[0], ex[1]+8, ex[2]+5))
    P.append(Part('T-track', cut(box(x0, x1, FY, FY+.375, 38.625, 39.375), box(x0, x1, FY-.1, FY+.1, 38.87, 39.13), box(x0, x1, FY+.05, FY+.28, 38.75, 39.25)), 9, 'metal', (ex[0], ex[1]-5, ex[2])))
    for b in bolts: P.append(Part('Fence knob', fuse(cyl((b, FY+2.75, 36.75), .6, .7), cyl((b, FY+2.75, 36), .125, .8)), 9, 'metal', (ex[0], ex[1]+8, ex[2]+11)))
fence('Q', 'R', 48.125, 95.875, (54, 72, 90), (49, 62.5, 80.75, 94.25), (8, 0, 32)); fence('S', 'T', 0, 18, (5, 13), (.5, 16.75), (-10, 0, 32))
add('V', cut(box(74, 77, FY-.75, FY, 36, 40), cyl((75.5, FY+.1, 39), .14, 1, (0, -1, 0))), 9, (8, -9, 32)); add('V', cut(box(74, 77, FY-1.5, FY-.75, 36, 40), cyl((75.5, FY, 39), .14, 2, (0, -1, 0))), 9, (8, -13, 32))
# stand-in miter saw, reference only
b = ct + 1.5
saw = [box(21, 45, 5, 22, b, b+HS), cyl((33, 13, b+HS-1.2), 7.5, 1.2), box(31, 35, 1, 13, b+HS-2, b+HS-.3), box(21, 30.5, FY+.0, FY+1, 36, 39.5), box(35.5, 45, FY, FY+1, 36, 39.5),
       cyl((32.9, 13, 47), 6, .2, (1, 0, 0)), box(32, 34.2, 9, 24, 48, 53), cyl((34.2, 15, 49), 2.6, 7, (1, 0, 0)), box(31.5, 34.5, 21, 25, 34, 51), box(32.4, 33.8, 4, 9, 51, 52.4)]
for s in saw: P.append(Part('Miter saw (yours)', s, 8, 'saw', (0, 0, 30)))

L1, lb = pack1d(stock, 'ABCDEFGHJ')
top = lambda k: ('H', [(30, ('V', [(48, 'K'), (18, 'L'), (29.5, 'M')])), (17.875, k)])
s1 = sheet(top(('V', [(95, 'N')])))
s2 = sheet(top(('V', [(47.75, 'P'), (None, ('H', [(4, ('V', [(47.75, 'Q')])), (4, ('V', [(47.75, 'R')])), (4, ('V', [(18, 'S'), (18, 'T'), (3, 'V'), (3, 'V')])), (None, ('H', [(3.25, ('V', [(3.25, 'U')]*6))]))]))])))
log = check(P, stock, L1, [s1, s2])
print('BENCH', len(L1), 'boards, minimum possible', lb, '\n', '\n '.join(log)); W = weight(P); print(' wood weight', W)

STEPS = ['Glue up the eight legs', 'Join the legs into four frames', 'Tie the frames with the long stretchers', 'Add the aprons and joists', 'Slide in the shelf, fit the back panel', 'Set the saw deck cleats', 'Build the two tops', 'Fit the saw deck and saw', 'Build the fences and stop']
viewer(TITLE, P, stock, STEPS, f'{OUT}/3d-viewer.html', {'Miter saw (yours)': 'Miter saw, stand-in for yours', 'Leveling foot': 'Leveling foot, 3/8-16', 'Fence knob': 'Fence knob, 1/4-20', 'T-track': 'T-track, 3/4" x 3/8"'})
print(' CAD solids', cad(P, stock, f'{OUT}/workbench-miter-station'))

ISO = (-.55, -1.25, .72)
full = [(p, COL[p.mat], (0,0,0), 1) for p in P]
_, sz = render(f'{tmp}/hero.png', full, ISO, (2000, 1300)); hero = fig(f'{tmp}/hero.png', sz)
def stepimg(n, sel=None, new=None, view=ISO, zoom=1, size=(1300, 950)):
    sel = sel or (lambda p: p.step <= n); new = new or (lambda p: p.step == n)
    _, s = render(f'{tmp}/s{n}.png', [(p, COL[p.mat] if new(p) else COL['old'], (0,0,0), 1) for p in P if sel(p)], view, size, zoom); return fig(f'{tmp}/s{n}.png', s)
ex = [(p, COL[p.mat], p.ex, 1) for p in P if p.mat != 'saw']; seen, mk, kk = set(), [], []
for p in P:
    if p.key in stock and p.key not in seen:
        q = [r for r in P if r.key == p.key]; p = max(q, key=lambda r: (r.bb()[0]+r.ex[0])*.2-(r.bb()[2]+r.ex[1])) if p.key not in 'MKLDJ' else q[-1]
        b = p.bb(); seen.add(p.key); kk.append(p.key); f = .3 if p.key in 'KMLN' else .5
        mk.append((b[0]+(b[1]-b[0])*(.5 if p.key != 'E' else .33)+p.ex[0], b[2]+(b[3]-b[2])*(.12 if p.key in 'KLM' else .3)+p.ex[1], (b[4]+b[5])/2+p.ex[2]))
pts, sz = render(f'{tmp}/ex.png', ex, (-.5, -1.25, .6), (2000, 1700), marks=mk); exf = fig(f'{tmp}/ex.png', sz, callouts(pts, kk, 24, 'UVCHJ'), 'Exploded view. Letters match the cut list.')
nos = [x for x in full if x[0].mat != 'saw']
front = drawing(tmp, 'front', nos, 'front', (-12, 108, -11, 47), [('h', 0, 18, 43.5), ('h', 18, 48, 43.5), ('h', 48, 96, 43.5), ('h', 0, 96, -7.5), ('v', 0, 36, -6.5), ('v', 36-HS, 36, 40), ('v', 0, 12.75, 33), ('v', 36, 40, 99.5), ('h', 3, 15, -3), ('h', 51, 93, -3)], 'Front view. The opening for the saw is 30" wide. The deck sits below the bench top by the height of your saw\'s table.')
side = drawing(tmp, 'side', nos, 'side', (-9, 38, -11, 44), [('h', 0, 30, -7.5), ('h', 2, 27, -3), ('v', 0, 36, 34.5), ('v', 0, 5, -4)], 'Right side view, front of the bench at left.', fs=30)
topv = drawing(tmp, 'top', [x for x in nos if x[0].step >= 7], 'top', (-9, 105, -8, 35), [('h', 0, 96, -5), ('v', 0, 30, -5), ('v', 0, FY, 100.5), ('h', 48, 74, -1.7, 'stop at ')], 'Top view. The fences are shown 15" from the front edge. Set yours to match your saw\'s fence.')
one = [p for p in P if p.tag == 'f0' and p.key in 'ABC' and p.bb()[2] < 5]
off = {'A': (-3.2, 0, 0), 'B': (0, 0, 0), 'C': (0, 0, 0)}; _, sz = render(f'{tmp}/leg.png', [(p, COL['lumber'], off[p.key], 1) for p in one], (.9, -1.2, .35), (700, 1100)); legf = fig(f'{tmp}/leg.png', sz, style='max-width:1.05in;margin:0 auto')
fr0 = lambda p: p.tag == 'f0'
imgs = {2: stepimg(2, fr0, lambda p: p.step == 2, (.9, -1.1, .5), 1, (900, 1000)).replace('style=""', 'style="max-width:2.1in;margin:0 auto"'), 3: stepimg(3), 4: stepimg(4), 5: stepimg(5, view=(-.6, 1.1, .75)), 6: stepimg(6), 7: stepimg(7), 8: stepimg(8), 9: stepimg(9)}
cs = [p for p in P if p.step == 9 and p.bb()[0] > 47]
secp = []
for p in cs:
    s = p.solid.intersect(box(62, 77, 0, 30, 30, 45))
    if s.Volume() > 1e-6: secp.append((Part(p.key, s, 9, p.mat), COL[p.mat], (0,0,0), 1))
_, sz = render(f'{tmp}/fence.png', secp, (1.1, -1, .5), (1000, 800)); fenf = fig(f'{tmp}/fence.png', sz, cap='Right fence, cut away. Base behind, face in front, T-track set flush, gusset in the corner.')
step = lambda n, im, xs: f'<div class="step"><div>{im}</div><div><h3>{n}. {STEPS[n-1]}</h3>{ol(xs)}</div></div>'

nb = len(L1)
sections = [
f'''<h1>{TITLE}</h1><p>An 8 ft bench with a dropped bay for your miter saw. The saw table sits flush with the bench top, so the bench supports long boards on both sides. A sliding stop runs on the right fence for repeat cuts.</p>{hero}
<div class="facts"><div><b>96 x 30 x 36 in</b>length, depth, height</div><div><b>{nb} boards</b>2x4x8</div><div><b>2 sheets</b>3/4 plywood, 4x8</div><div><b>about {W} lb</b>wood only</div></div>
<div class="box"><b>Measure your saw before you cut.</b> Three checks decide whether this layout fits it:
{ul([f'<b>Table height:</b> from the saw\'s feet to the top of its table. This plan is drawn for {inch(HS)}. It only changes where you mount cleats J in step 6. No part changes size.', '<b>Width:</b> the base must fit a 30" opening. Swing the miter handle fully left and right, because it hangs below the table on most saws and must clear the bay sides.', '<b>Depth behind the fence:</b> the deck is 30" deep. Many sliding saws have rails that run out the back. Leave that much room between the bench and the wall.'])}</div>''',
f'''<h2>Tools and materials</h2><div class="two"><div><h3>Lumber and sheet goods</h3>{table(['Qty','Item'],[[nb,'2x4x8 construction lumber (1 1/2" x 3 1/2" actual), kiln dried. Two must be straight, for stretchers E.'],[2,'3/4" x 4x8 sanded plywood. Birch or maple gives a better top than pine.']])}
<h3>Hardware</h3>{table(['Qty','Item','Use'],[[80,'2 1/2" wood screws','Legs, rails'],[70,'2" wood screws','Top, shelf, back, fence'],[45,'1 1/4" wood screws','Second top and deck layers'],[40,'1/4" x 3 1/2" structural screws','Stretchers, joists, cleats, deck'],[16,'1/4" x 6" structural screws','Aprons, through the legs'],[8,'3/8-16 leveling feet with T-nuts','Leg bottoms'],[1,'48" T-track, 3/4" x 3/8"','Right fence'],[1,'24" T-track, cut to 18"','Left fence'],[5,'1/4-20 threaded inserts','Bench top'],[5,'1/4-20 x 1 1/4" stud knobs, washers','Fence bases'],[1,'1/4-20 x 2 1/2" T-bolt, knob, washer','Stop block'],[4,'Bolts, washers, nuts to fit your saw\'s feet','Saw to deck']])}</div>
<div><h3>Supplies</h3>{ul(['Wood glue, 16 oz','120 and 180 grit sandpaper','Finish for the top, about 1 pint','Paste wax'])}<h3>Tools</h3>{ul(['Table saw with a sharp 40T or finer blade','Miter saw with a stop block','Track saw or circular saw with a guide, to break down sheets','Router with a 3/4" straight bit, or a dado stack','Drill and driver, 1/4" and 7/16" bits, countersink. Drill bit sized for your inserts.','Drill press, helpful for the foot holes','At least 8 clamps, 6" or more','48" straightedge, square, tape'])}
<h3>Before you buy</h3>{ul(['Sight down each 2x4 and reject twist first, then bow. Twist is the fault that ruins a leg frame.','Let the lumber sit in the shop for several days, stacked with spacers.','Plywood sold as 3/4" usually measures 23/32". The bench still works: the top and the saw deck are the same two layers, so the difference cancels out. Overall height comes out about 1/16" lower, and the feet cover that.'])}</div></div>''',
f'<h2>Cut list</h2>{cut_table(stock)}<p>All sizes are finished sizes. Joints are glued and screwed, with rails housed in the leg, so there are no hidden tenon lengths to add.</p>',
f'<h2>Exploded view</h2>{exf}',
f'<h2>Dimensions</h2>{front}<div class="two" style="grid-template-columns:1.75fr 1fr;align-items:center">{topv}{side}</div>',
f'''<h2>2x4 cut diagram: {nb} boards</h2><p>{nb} is the fewest 8 ft boards these parts can come from. The diagram trims 1/2" off one end of each board to square it, and allows a 1/8" kerf at every cut.</p>{svg_boards(L1, stock)}''',
f'''<h2>Plywood cut diagram: 2 sheets</h2><p>Red numbers give the cut order. Each cut runs the full width of the piece in hand, so every one can be made with a table saw or track saw. Kerf is 1/8".</p><h3>Sheet 1</h3>{svg_sheet(s1, stock)}<h3>Sheet 2</h3>{svg_sheet(s2, stock)}
<p>Parts U and V are small. Leave their strips long, cut the pieces off at the miter saw with a clamp holding the work, and keep your hands at least 6" from the blade.</p>''',
f'''<h2>Cutting instructions</h2><h3>2x4 parts</h3>{ol(['Square one end of every board. Take off no more than 1/2".','Set aside the two straightest boards and cut stretchers E to 95".','Set a stop at 33 1/2" and cut all eight A. Reset to 25" and cut all eight D and both J without moving the stop. Matching lengths matter more here than hitting the exact number.','Cut the eight B at 22 1/2". Two rails (7") plus B (22 1/2") plus C (4") must equal A (33 1/2"). 2x4s vary in width, so lay out a set with your real rails and adjust B if needed before cutting the rest.','Cut F, G and H.','Cut the eight C at 4" from the ends of longer offcuts, never from a piece too short to hold safely. Follow the diagram, but do the C cuts while the board is still long.'])}
<h3>Plywood parts</h3>{ol(['Rip each full sheet once, 30" from the factory edge (cut 1). Support the whole sheet on foam or sawhorses and use a guide.','Crosscut the 30" pieces into K, L and M. Keep the factory edge at the front of the bench.','Trim shelf N to 95". It is the full 17 7/8" width left after the first cut.','From sheet 2, crosscut back panel P, then rip the 4" strips for the fences.','Cut the T-track groove in Q and S: 3/4" wide, 3/8" deep, with its center 1" down from the top edge. Test the fit with your track in scrap first.','Drill and saw the bolt slots in R and T: 5/16" wide, 1 1/4" long, running front to back and centered 2" from the front edge. On R, center them 5 7/8", 23 7/8" and 41 7/8" from the left end. On T, 5" and 13".','Clip one corner off each gusset U at 45°.'])}
<h3>Label as you go</h3><p>Write the part letter on masking tape on each piece. Mark the best face of K, L and M as the top.</p>''',
f'''<h2>Assembly</h2><div class="step"><div>{legf}</div><div><h3>1. {STEPS[0]}</h3>{ol(['Each leg is one A with a B and a C glued to its face. The gaps they leave are housings for the rails, so the bench carries its load on wood and not on screws.','Glue C flush with the bottom of A. Stand a scrap of 2x4 on edge against it as a spacer, then glue B tight to the spacer. Wax the spacer so it does not stick.','The space above B must fit a second 2x4 on edge, flush with the top of A.','Clamp, then drive five 2 1/2" screws per leg through the filler into A. Keep them 1" from the edges and clear of the center line at the bottom.','Knock out the spacer before the glue sets. Scrape the squeeze-out.','Drill a 7/16" hole, 2" deep, centered in the bottom of each leg for the feet. Seat the T-nuts.'])}</div></div>
{step(2, imgs[2], ['Lay two legs on a flat surface with the housings facing up. Glue a rail D into the top and bottom housings, ends flush with the outside of the legs.','Measure corner to corner both ways. Adjust until the two match, then drive two 2 1/2" screws at each joint.','Build four identical frames. Two get turned around when the bench goes together.','Thread in the leveling feet, about 1" out.'])}
{step(3, imgs[3], ['Mark both stretchers E together from the left end: 2 1/2", 14 1/2", 17 1/2", 47 1/2", 50 1/2" and 92 1/2". These are the faces of the leg frames.','Stand the frames up. At each end of the bench, and on both sides of the saw bay, the full-length halves A face outward or into the bay.','Rest the stretchers on the lower rails, tight against the inside of the legs, and clamp.','Check that the bay between frames 2 and 3 measures 30" at the top and at the bottom.','Drive one 3 1/2" structural screw through the stretcher into each half of the leg. That makes four screws per frame.'])}
{step(4, imgs[4], ['Set aprons F and G between the frames, flush with the top and with the outer face of the legs.','Pre-drill, then drive two 6" structural screws per joint. Go through the outside of the leg and into the end of the apron. Countersink the heads on the saw bay side, so they clear the deck.','Set joists H between the right aprons, 13" clear from each frame and from each other. Drive two 3 1/2" screws through the apron into each end.','Lay a straightedge across all four frames. Adjust the feet until the tops sit in one plane.'])}
{step(5, imgs[5], ['Slide shelf N in from one end, on top of the stretchers. You need 8 ft of clear floor at that end. Do this before the bench goes against a wall.','Fasten the shelf with 2" screws about every 16".','Square the bench front to back. Then fix back panel P to the back of the right frames and apron with 2" screws every 6". Its top edge is flush with the top of the legs.'])}
{step(6, imgs[6], ['Measure your saw\'s table height again, from feet to table.',f'On each bay leg, measure down from the top of the leg by exactly that amount and draw a line. <b>For a {inch(HS)} saw the line is {inch(HS)} down.</b>','Fix cleats J with their top edges on the lines, using three 3 1/2" structural screws into each leg.','This works because the deck and the bench top are the same thickness. The deck will sit below the bench top by exactly the height of the saw.'])}
{step(7, imgs[7], ['Position the first layer of K with 2" of overhang at the front and its edge flush with the bay. Fasten it to the frame with 2" screws every 10", heads sunk below the surface.','Spread glue over the whole face and lay on the second layer, best face up. Clamp the edges.','Drive 1 1/4" screws up from below through the first layer. No screws show in the finished top.','Repeat for L on the left side.','Round the edges over with a 1/8" bit or a sanding block.'])}
{step(8, imgs[8], ['Glue and screw the two M layers together from below, then set the deck on the cleats with a 1/4" gap at each side.','Put the saw in place and lay a 48" straightedge from its table over each top. Aim for the bench tops to be flush, or up to 1/32" lower. A higher top will catch the work.','Shim between deck and cleats with card or veneer to fine-tune. Then screw the deck down with two 3 1/2" structural screws into each cleat, heads countersunk.','Bolt the saw through the deck with washers and nuts. Clamping is not enough.'])}
{step(9, imgs[9], ['Glue face Q to base R, and S to T, at a true 90°. Add 2" screws through the face, below the groove. Glue in the gussets.','Screw the T-track into its groove, flush or slightly below the face.','Clamp a long straightedge to the saw\'s own fence and run it over both tops. Set the shop-made fences 1/32" behind that line, so the saw\'s fence always controls the cut.','Mark the slot centers, then drill and set the threaded inserts in the bench tops. Bolt down with knobs and washers.','Glue the V blocks into a pair and drill 1/4" through, 1" from the top. Hang it on the T-bolt.'])}''',
f'''<h2>Fence detail, setup and finish</h2><div style="width:62%;margin:0 auto">{fenf}</div>
<div class="two"><div><h3>Make a scale</h3><p>Cut a scrap against the stop, measure it, and mark that length on the fence. Stick on a tape measure to match. Check it again whenever you change blades.</p><h3>Clear the bench</h3><p>Undo the five knobs and both fences lift off. You then have a 48" x 30" work surface on the right.</p>
<h3>Finish</h3><p>Sand the top to 180 grit. Use two or three coats of wiping varnish or hardwax oil, then paste wax so glue does not stick. Leave the frame bare, or seal the leg bottoms if the floor gets damp. Lay oily rags flat outdoors to dry. Wadded up, they can catch fire on their own.</p></div>
<div><h3>Safety</h3>{ul(['Unplug the saw whenever you mount, level or adjust it.','Use a stop on one side of the blade only. A piece trapped between a stop and the blade can be thrown.','Support both ends of long stock. Keep hands at least 6" from the blade.','Do not work under the bench while the saw is only resting on the deck.','Wear eye and hearing protection, and a dust mask when cutting plywood.'])}
<h3>Good additions</h3>{ul(['A face vise on the right front corner. Block behind the apron to suit its bolts.','3/4" dog holes on a 4" grid, kept clear of the joists.','A dust hood behind the saw, screwed to the deck.','A sheet of 1/4" hardboard on top, held by a few brads and replaced when worn.'])}</div></div>''']
pdf(TITLE, sections, f'{OUT}/plan.pdf', tmp); print(' pdf ok', tmp)
