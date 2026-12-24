"""Garage shop layout, in feet. x runs from the left wall, y from the garage door. Edit the numbers and run: python shop_layout.py"""
import tempfile, os
from wplib import pdf, ul, table, HERE
W, D = 20.0, 21.0                       # inside size, estimated from 21 x 22 outside
GDOOR = (2.0, 16.0)                     # garage door opening: x of its left side, width (assumed)
CAR = (11.0, 0.5, 6.5, 16.0)            # x, y, width, length: parked 6 in from the garage door
HOUSE = (16.5, 3.0)                     # door into the house on the back wall: x of its left side, width
P38, SW = 38/12, 2.0                    # saw platform depth, cabinet door swing
BENCH = dict(bench=(0, D-2, 12, 2), platform=(4.5, D-P38, 3, P38), doors1=(0, D-4, 4.5, SW), doors2=(7.5, D-4, 4.5, SW), rack=(0, 3.5, 2, 4), boards=(.15, 1.5, .6, 8))
SHOP = dict(BENCH, fridge=(12.15, D-2.75, 3, 2.75))   # fridge stays beside the bench; its size is assumed
def hit(a, b): return a[0] < b[0]+b[2]-1e-6 and b[0] < a[0]+a[2]-1e-6 and a[1] < b[1]+b[3]-1e-6 and b[1] < a[1]+a[3]-1e-6
def clashes(o, car):
    o = dict(o, car=car, cdoor=(car[0]-3, car[1]+4.5, 3, 4))
    for k, r in o.items(): assert min(r[:2]) >= 0 and r[0]+r[2] <= W and r[1]+r[3] <= D, k
    own = [{'bench', 'platform'}, {'rack', 'boards'}, {'car', 'cdoor'}]; k = list(o)
    return [(a, b) for i, a in enumerate(k) for b in k[i+1:] if {a, b} not in own and hit(o[a], o[b])]
assert clashes(SHOP, (11, 1.5, 6.5, 16)) == [('doors2', 'car')]   # why the car has to move back
assert clashes(SHOP, CAR) == []
assert GDOOR[0] <= CAR[0] and CAR[0]+CAR[2] <= GDOOR[0]+GDOOR[1]   # the car lines up with the garage door
FRONT = CAR[1]+CAR[3]; GB = D-2-FRONT; GD = D-4-FRONT; GW = D-FRONT; GF = SHOP['fridge'][1]-FRONT; RF = SHOP['fridge'][0]-6
print('clear. car to bench', GB, 'to open cabinet door', GD, 'to back wall', GW, 'to fridge', GF, 'board right of blade', RF)

K = 40
def R(r, fill, stroke='#22201d', dash='', op=1): return f'<rect x="{r[0]*K:.1f}" y="{(D-r[1]-r[3])*K:.1f}" width="{r[2]*K:.1f}" height="{r[3]*K:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="2.5" stroke-dasharray="{dash}" fill-opacity="{op}"/>'
def T(x, y, s, size=24, rot=0, c='#22201d'): return f'<text transform="translate({x*K:.1f},{(D-y)*K:.1f}) rotate({rot})" font-size="{size}" fill="{c}" text-anchor="middle" font-weight="600" dy=".35em">{s}</text>'
def dim(x0, y0, x1, y1, s):
    a, b, c, d = x0*K, (D-y0)*K, x1*K, (D-y1)*K; v = x0 == x1; mx, my = (a+c)/2, (b+d)/2; w = len(s)*13+10
    bx = f'<rect x="{mx-(14 if v else w/2)}" y="{my-(w/2 if v else 14)}" width="{28 if v else w}" height="{w if v else 28}" fill="#fff"/>'
    t = ''.join(f'<line x1="{p-7}" y1="{q+7}" x2="{p+7}" y2="{q-7}" stroke="#1d4f7c" stroke-width="3"/>' for p, q in ((a, b), (c, d)))
    return f'<line x1="{a}" y1="{b}" x2="{c}" y2="{d}" stroke="#1d4f7c" stroke-width="2"/>{t}{bx}<text transform="translate({mx},{my}) rotate({-90 if v else 0})" font-size="23" class="dt" dy=".35em">{s}</text>'
def ft(v): f = int(v+1e-6); i = round((v-f)*12); return (f"{i%12}\"") if v < .99 else f"{f+i//12}' {i%12}\""
def plan(o):
    g = ''.join(f'<path d="M{i*K} 0V{D*K}" stroke="#e8e5dd"/>' for i in range(1, int(W))) + ''.join(f'<path d="M0 {i*K}H{W*K}" stroke="#e8e5dd"/>' for i in range(1, int(D)))
    gx, gw = GDOOR; s = g + f'<rect width="{W*K}" height="{D*K}" fill="none" stroke="#22201d" stroke-width="12"/><path d="M{gx*K} {D*K}H{(gx+gw)*K}" stroke="#fff" stroke-width="13"/><path d="M{gx*K} {D*K}H{(gx+gw)*K}" stroke="#22201d" stroke-width="3" stroke-dasharray="14 8"/>'
    hx, hw = HOUSE; s += f'<path d="M{hx*K} 0H{(hx+hw)*K}" stroke="#fff" stroke-width="13"/><path d="M{hx*K} 0H{(hx+hw)*K}" stroke="#22201d" stroke-width="3"/>' + T(hx+hw/2, D-.6, 'house door', 20)
    cd = (CAR[0]-3, CAR[1]+4.5, 3, 4); cx = CAR[0]+CAR[2]/2
    s += R(CAR, '#cfd8de') + T(cx, 9, 'Car') + T(cx, 8.1, '6 1/2 x 16 ft', 20) + R(cd, 'none', '#6b665c', '8 6') + T(cd[0]+1.5, cd[1]+2, 'car door', 19, c='#6b665c')
    for k in ('doors1', 'doors2'):
        if k in o: s += R(o[k], 'none', '#6b665c', '8 6')
    s += R(o['bench'], '#ecd3a2') + R(o['platform'], '#e2bd80') + R(o['rack'], '#d6a96b') + R(o['boards'], '#b3372b', '#b3372b', '8 6', .3)
    s += T(6, D-1.9, 'Saw') + T(2.25, D-1, 'Bench') + T(9.75, D-1, 'Bench') + T(2.25, D-3, 'door swing', 18, c='#6b665c') + T(9.3, D-3, 'door swing', 18, c='#6b665c')
    r = o['rack']; s += T(1.3, r[1]+2, 'Scrap rack', 21, -90) + dim(3, 1.5, 3, 9.5, "8' boards")
    f = o['fridge']; s += R(f, '#eef1f3') + T(f[0]+f[2]/2, f[1]+f[3]/2, 'Fridge', 22)
    s += dim(13.65, FRONT, 13.65, f[1], ft(GF)) + dim(16.2, FRONT, 16.2, D, ft(GW))
    s += dim(11.5, FRONT, 11.5, D-2, ft(GB))
    s += T(10, -.75, 'GARAGE DOOR (assumed)', 21) + T(8, D+.65, 'HOUSE SIDE', 21)
    return f'<svg viewBox="-20 -55 {W*K+40} {D*K+110}" style="width:100%">{s}</svg>'
s1 = f'''<h1>Garage Shop Layout</h1><p>The 12 ft bench on the back wall between the left wall and the fridge, with one car parked on the right. Seen from above. Each grid square is 1 ft.</p>
<div style="width:80%;margin:0 auto">{plan(SHOP)}</div>{ul([
f'<b>Car:</b> stop with the rear {ft(CAR[1])} from the garage door. Fix a wheel stop to the floor so you hit the same spot every time.',
f'<b>Cabinets:</b> every door opens fully, with {ft(GD)} to spare at the car.',
f'<b>Fridge:</b> {ft(GF)} is left between it and the car. That is enough to edge past to the house door, but the fridge opens only part way until the car is out.',
'<b>Long boards:</b> only about 6 ft fits on each side of the blade. See the next page before you plan cuts in 8 ft lumber.',
f'<b>Rack:</b> on the left wall, with room for 8 ft boards to stick out both ends (red).'])}'''
s2 = f'''<h2>Working between the wall and the fridge</h2>{ul([
'<b>Long boards are limited.</b> The blade has 6 ft to the left wall and about 6 ft 2 in to the fridge. No piece can stick out past the blade more than that.',
'<b>What that means for 8 ft boards:</b> you can cut them near the middle, from about 2 to 6 ft from either end. You cannot trim an end or cut a short piece off a full 8 ft board at this saw.',
'<b>Workaround:</b> first cut the board to 6 ft or less with a circular saw, at one of the cuts you already need. Then finish at the miter saw. Boards of 6 ft and under can be cut anywhere.',
'<b>Big loads or groceries:</b> pull the car out before you need the fridge fully open.',
'<b>Do not box the fridge in.</b> Leave the gap its maker asks for at the sides, so it can shed heat. The drawing shows 2" at the bench.'])}
<h3>Measure these before you commit</h3>{table(['Check','What it needs to be'],[['Left wall to fridge','At least 12 ft 2 in. If it is less, the bench has to be shortened before you cut anything.'],['Fridge depth','33" or less with its handles. Each extra inch narrows the '+ft(GF)+' path.'],['Car length',f'16 ft or less, bumper to bumper. Each extra inch comes off the {ft(GD)} at the cabinet doors and the {ft(GF)} at the fridge.'],['Inside depth','21 ft, garage door to back wall. This is an estimate from 22 ft outside.'],['Breaker panel','Not drawn, because its position is unknown. Keep the floor in front of it clear: 36" out, 30" wide. The bench and rack cannot go there.'],['Garage door','Drawn 16 ft wide and centered, opposite the house'],['Door into the house','Right side of the back wall, 3 ft wide, opening into the house']])}'''
pdf('Garage Shop Layout', [s1, s2], os.path.join(HERE, '..', 'garage-shop-layout.pdf'), tempfile.mkdtemp())
