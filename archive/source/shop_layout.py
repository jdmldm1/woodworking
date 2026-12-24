"""Garage shop layout, in feet. x runs from the left wall, y from the garage door. Edit the numbers and run: python shop_layout.py"""
import tempfile, os
from wplib import pdf, ul, table, HERE
W, D = 20.0, 21.0                       # inside size, estimated from 21 x 22 outside
CAR = (11.0, 1.5, 6.5, 16.0)            # x, y, width, length
HOUSE = (16.5, 3.0)                     # door into the house on the back wall: x of its left side, width
BLADE = 10.5                            # blade position along the left wall
BENCH = (0, BLADE - 33/12, 2.5, 8.0)
RACK = (2.75, D - 2, 4.0, 2.0)
SHEET = (RACK[0] + 4, D - 2, 4.0, 2.0)  # clear space to slide plywood into the rack
BOARD = (15/12 - 5.5/12, .5, 5.5/12, 20.0)   # path of a board through the saw, 36" off the floor
DOOR = (CAR[0] - 3, CAR[1] + 4.5, 3.0, 4.0)  # driver door swing
TS = (5.6, 8.5, 5.0, 2.5); RIP = (6.6, 1.0, 2.0, 18.0)   # table saw out, and an 8 ft rip through it
def hit(a, b): return a[0] < b[0]+b[2]-1e-6 and b[0] < a[0]+a[2]-1e-6 and a[1] < b[1]+b[3]-1e-6 and b[1] < a[1]+a[3]-1e-6
fixed = dict(bench=BENCH, rack=RACK, car=CAR, door=DOOR, sheet=SHEET, board=BOARD, ts=TS, rip=RIP)
for k, r in fixed.items(): assert r[0] >= 0 and r[1] >= 0 and r[0]+r[2] <= W and r[1]+r[3] <= D, k
ok = [('bench', 'car'), ('bench', 'rack'), ('bench', 'door'), ('rack', 'car'), ('rack', 'door'), ('sheet', 'car'), ('board', 'rack'), ('board', 'car'), ('ts', 'bench'), ('ts', 'rack'), ('rip', 'bench'), ('rip', 'rack')]
for a, b in ok: assert not hit(fixed[a], fixed[b]), (a, b)
walk = (RACK[0]+RACK[2], D-3, HOUSE[0]+HOUSE[1]-RACK[0]-RACK[2], 3.0)   # 3 ft walkway along the back wall
assert HOUSE[0]+HOUSE[1] <= W and not hit(walk, CAR) and not hit(walk, RACK)
aisle = DOOR[0] - 2.5; print('clear; aisle to open car door', aisle, 'ft; feed', BLADE, D-BLADE, 'rip room', TS[1]+1.25, D-TS[1]-1.25)

K = 40
def R(r, fill, stroke='#22201d', dash='', op=1): return f'<rect x="{r[0]*K:.1f}" y="{(D-r[1]-r[3])*K:.1f}" width="{r[2]*K:.1f}" height="{r[3]*K:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="2.5" stroke-dasharray="{dash}" fill-opacity="{op}"/>'
def T(x, y, s, size=24, rot=0, c='#22201d'): return f'<text transform="translate({x*K:.1f},{(D-y)*K:.1f}) rotate({rot})" font-size="{size}" fill="{c}" text-anchor="middle" font-weight="600" dy=".35em">{s}</text>'
def dim(x0, y0, x1, y1, s):
    a, b, c, d = x0*K, (D-y0)*K, x1*K, (D-y1)*K; v = x0 == x1; mx, my = (a+c)/2, (b+d)/2; w = len(s)*13+10
    bx = f'<rect x="{mx-(14 if v else w/2)}" y="{my-(w/2 if v else 14)}" width="{28 if v else w}" height="{w if v else 28}" fill="#fff"/>'
    t = ''.join(f'<line x1="{p-7}" y1="{q+7}" x2="{p+7}" y2="{q-7}" stroke="#1d4f7c" stroke-width="3"/>' for p, q in ((a, b), (c, d)))
    return f'<line x1="{a}" y1="{b}" x2="{c}" y2="{d}" stroke="#1d4f7c" stroke-width="2"/>{t}{bx}<text transform="translate({mx},{my}) rotate({-90 if v else 0})" font-size="23" class="dt" dy=".35em">{s}</text>'
def plan(car):
    g = ''.join(f'<path d="M{i*K} 0V{D*K}" stroke="#e8e5dd"/>' for i in range(1, int(W))) + ''.join(f'<path d="M0 {i*K}H{W*K}" stroke="#e8e5dd"/>' for i in range(1, int(D)))
    o = g + f'<rect width="{W*K}" height="{D*K}" fill="none" stroke="#22201d" stroke-width="12"/><path d="M{2*K} {D*K}H{18*K}" stroke="#fff" stroke-width="13"/><path d="M{2*K} {D*K}H{18*K}" stroke="#22201d" stroke-width="3" stroke-dasharray="14 8"/>'
    hx, hw = HOUSE; o += f'<path d="M{hx*K} 0H{(hx+hw)*K}" stroke="#fff" stroke-width="13"/><path d="M{hx*K} 0V-6M{(hx+hw)*K} 0V-6M{hx*K} 0H{(hx+hw)*K}" stroke="#22201d" stroke-width="3"/>' + T(hx+hw/2, D-.6, 'house door', 20)
    b = BENCH; o += R(b, '#ecd3a2') + R((0, b[1]+1.5, 2.5, 2.5), '#8d949b') + R(BOARD, '#b3372b', '#b3372b', '8 6', .22)
    o += f'<path d="M0 {(D-BLADE)*K}H{2.9*K}" stroke="#b3372b" stroke-width="3"/>' + T(3.6, BLADE, 'blade', 20, c='#b3372b') + T(1.95, 13.7, 'Bench', 23, -90) + R(RACK, '#d6a96b') + T(4.75, D-1, 'Scrap rack')
    o += R(SHEET, 'none', '#6b665c', '8 6') + T(8.75, D-.7, 'keep clear', 19, c='#6b665c') + T(8.75, D-1.35, 'for plywood', 19, c='#6b665c')
    o += T(10, -.75, 'GARAGE DOOR (assumed)', 21) + T(8, D+.65, 'HOUSE SIDE', 21)
    if car:
        o += R(CAR, '#cfd8de') + T(14.25, 10.5, 'Car') + T(14.25, 9.6, '6 1/2 x 16 ft', 20) + R(DOOR, 'none', '#6b665c', '8 6') + T(9.5, 9, 'car door', 19, c='#6b665c')
        o += dim(2.5, 5.2, CAR[0], 5.2, "8' 6\"") + dim(2.5, 7.7, DOOR[0], 7.7, "5' 6\"") + dim(CAR[0]+CAR[2], 5.2, W, 5.2, "2' 6\"") + dim(3.3, 0, 3.3, BENCH[1], "7' 9\"") + dim(4.7, 15.75, 4.7, 19, "3' 3\"") + dim(13, CAR[1]+CAR[3], 13, D, "3' 6\"")
    else:
        o += R(RIP, '#b3372b', '#b3372b', '8 6', .13) + R(TS, '#8d949b') + T(8.1, 9.35, 'Table saw') + T(13.6, 14, '8 ft board being ripped', 20, c='#b3372b') + T(13.6, 13.2, 'needs 18 ft front to back', 20, c='#b3372b') + dim(2.5, 7.6, TS[0], 7.6, "3' 1\"")
    return f'<svg viewBox="-20 -55 {W*K+40} {D*K+110}" style="width:100%">{o}</svg>'
s1 = f'''<h1>Garage Shop Layout</h1><p>Shop on the left, one car on the right, seen from above. Each grid square is 1 ft. The red strip along the bench is the path of a long board through the miter saw.</p>
<h3>Car parked</h3><div style="width:88%;margin:0 auto">{plan(True)}</div>'''
s2 = f'''<div class="two"><div><h3>Car out, table saw rolled into the open</h3>{plan(False)}</div><div><h3>Why it goes this way</h3>{ul([
'<b>Bench on the left wall.</b> The blade sits 10 1/2 ft from each end of the wall, so you can cut anywhere along a 10 ft board.',
'<b>Rack on the back wall, not beside the bench.</b> It is 43 1/4" tall and the bench is 36". Beside the bench it would block long boards.',
'<b>Short wing toward the garage door.</b> Facing the bench, its left end is 7 ft 9 in from the garage door wall.',
'<b>Work aisle.</b> You have 5 1/2 ft in front of the bench with the car door open, and 8 1/2 ft with it shut.',
'<b>Way to the house.</b> Park with the rear about 1 1/2 ft from the garage door. That leaves 3 1/2 ft between the car and the back wall to reach the house door.',
'<b>Big cuts.</b> Break down plywood and rip long boards with the car out.'])}</div></div>
<h3>Keep the board path open</h3><p>Anything on the left wall beside the bench must stay lower than 35", or hang well above it. Low cabinets and short rolling tools are fine there. A bandsaw or drill press is not.</p>
<h3>Measure these before you commit</h3>{table(['Check','This drawing assumes'],[['Inside width and depth','20 x 21 ft, estimated from 21 x 22 ft outside'],['Garage door','On the wall opposite the house'],['Car','6 1/2 ft wide without mirrors, 16 ft long, parked nose in, 2 1/2 ft from the right wall'],['Door into the house','Right side of the back wall, 3 ft wide, 6 inches from the corner, opening into the house. If it opens into the garage, or has steps, the space in front of the car gets tighter.'],['Left wall','No door, water heater or electrical panel behind the bench. A panel needs clear space in front of it, usually 3 ft deep.'],['Sliding miter saw','If its rails stick out behind the deck, move the bench out from the wall by that much. The aisle shrinks to match.']])}'''
pdf('Garage Shop Layout', [s1, s2], os.path.join(HERE, '..', 'garage-shop-layout.pdf'), tempfile.mkdtemp())
