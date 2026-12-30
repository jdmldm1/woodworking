"""Shared tools: CAD parts, checks, cut layouts, renders, viewer, PDF pages. Units are inches."""
import base64, html, json, math, os, pathlib, random, subprocess  # nosec B404  # used only to run Edge for PDF printing
from dataclasses import dataclass
import cadquery as cq
import vtk
from vtk.util.numpy_support import vtk_to_numpy

KERF = 0.125
HERE = os.path.dirname(os.path.abspath(__file__))
COL = {'lumber': '#d6a96b', 'ply': '#ecd3a2', 'metal': '#8d949b', 'saw': '#56616b', 'old': '#dcdad3',
       'osb': '#c99a5b', 'birch': '#ecd3a2', 'pine': '#e9cf9c', 'paint': '#6f9c86', 'tool': '#8a9aa8', 'label': '#e0b03a',
       'cream': '#f0e7d3', 'stain': '#a87349', 'poplar': '#dfd3a8', 'bronze': '#51463e', 'oak': '#cf9f6b', 'black': '#3b3b3e', 'oakstain': '#9c6338'}
REF = ('saw', 'tool')   # stand-ins for tools you own: drawn, but not checked or exported

def fr(v):
    n = round(v * 16)
    w, r = divmod(n, 16)
    if r == 0: return f'{w}'
    g = math.gcd(r, 16)
    f = f'{r//g}/{16//g}'
    return f'{w} {f}' if w else f
def inch(v): return fr(v) + '"'

# ---------- parts ----------
@dataclass
class Part:
    key: str; solid: object; step: int; mat: str = 'lumber'
    ex: tuple = (0, 0, 0); tag: str = ''
    mesh: tuple = None; edges: list = None; box: tuple = None
    def bb(self):
        if self.box is None: b = self.solid.BoundingBox(); self.box = (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)
        return self.box
    def tess(self):
        if self.mesh is None:
            v, t = self.solid.tessellate(0.02, 0.3)
            self.mesh = ([(p.x, p.y, p.z) for p in v], t)
            self.edges = []
            for e in self.solid.Edges():
                n = 1 if e.geomType() == 'LINE' else 16
                self.edges.append([e.positionAt(i / n).toTuple() for i in range(n + 1)])
        return self.mesh

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0)).val()
def cyl(c, r, h, d=(0, 0, 1)):
    return cq.Solid.makeCylinder(r, h, cq.Vector(*c), cq.Vector(*d))
def prism_x(pts, x0, x1):   # pts are (y, z)
    return cq.Workplane('YZ').polyline(pts).close().extrude(x1 - x0).translate((x0, 0, 0)).val()
def cut(a, *bs):
    for b in bs: a = a.cut(b)
    return a.Solids()[0] if len(a.Solids()) == 1 else a
def fuse(*s):
    a = s[0]
    for b in s[1:]: a = a.fuse(b)
    return a

# ---------- checks ----------
def check(parts, stock, layouts1d, layouts2d):
    log = []
    real_stock = {k: s for k, s in stock.items() if not s.get('strip')}   # strips are cut into small parts later
    wood = [p for p in parts if p.key in real_stock]
    for p in wood:
        b = p.bb(); d = sorted([b[1]-b[0], b[3]-b[2], b[5]-b[4]]); s = sorted(stock[p.key].get('env', stock[p.key]['dim']))   # env: finished outline, when dim is a rough size
        assert all(abs(x-y) < 1e-4 for x, y in zip(d, s)), (p.key, d, s)
    n = {}
    for p in wood: n[p.key] = n.get(p.key, 0) + 1
    for k, s in real_stock.items(): assert n.get(k) == s.get('n', s['qty']), (k, n.get(k), s['qty'])   # n: finished parts, when qty counts glue-up layers
    n = {k: s['qty'] for k, s in stock.items()}
    log.append(f'{len(wood)} wood parts match the cut list in size and count')
    got = {}
    for length, trim, boards in layouts1d:
        for b in boards:
            assert sum(stock[k]['dim'][0] for k in b) + KERF*(len(b)-1) <= length - trim + 1e-6, b
            for k in b: got[k] = got.get(k, 0) + 1
    for l in layouts2d:
        for (x, y, w, h, k) in l['rects']:
            assert x > -1e-6 and y > -1e-6 and x+w <= l['size'][0]+1e-6 and y+h <= l['size'][1]+1e-6
            assert sorted([round(w, 4), round(h, 4)]) == sorted(round(v, 4) for v in stock[k]['dim'][:2]), (k, w, h)
            got[k] = got.get(k, 0) + 1
        R = l['rects']
        for i in range(len(R)):
            for j in range(i):
                a, c = R[i], R[j]
                gx = max(a[0]-c[0]-c[2], c[0]-a[0]-a[2]); gy = max(a[1]-c[1]-c[3], c[1]-a[1]-a[3])
                assert max(gx, gy) >= KERF - 1e-6, (a, c)
    assert got == n, (got, n)
    log.append('every part appears on the cut diagrams exactly once, with room for a 1/8" kerf')
    real = [p for p in parts if p.mat not in REF]
    for i, p in enumerate(real):
        a = p.bb(); touch = False
        for j, q in enumerate(real):
            if i == j: continue
            b = q.bb()
            if all(a[2*k] <= b[2*k+1]+1e-3 and b[2*k] <= a[2*k+1]+1e-3 for k in range(3)):
                if j < i and all(a[2*k] < b[2*k+1]-1e-3 and b[2*k] < a[2*k+1]-1e-3 for k in range(3)):
                    v = p.solid.intersect(q.solid).Volume()
                    assert v < 1e-3, ('overlap', p.key, p.tag, q.key, q.tag, v)
                if not touch and p.solid.distance(q.solid) < 1e-3: touch = True
        assert touch, ('floating', p.key, p.tag)
    log.append('no two parts overlap, and no part floats unsupported')
    return log

# ---------- 1D optimizer: fewest boards, then biggest single offcut ----------
def pack1d(stock, keys, length=96, trim=0.5, tries=4000):
    cap = length - trim + KERF
    items = [(stock[k]['dim'][0] + KERF, k) for k in keys for _ in range(stock[k]['qty'])]
    lb = math.ceil(sum(i[0] for i in items) / cap - 1e-9)
    rnd = random.Random(7); best = None  # nosec B311  # seeded layout search, not security
    for t in range(tries):
        o = sorted(items, key=lambda i: -i[0] * (1 if t == 0 else rnd.uniform(.6, 1.4)))
        bins = []
        for L, k in o:
            c = [b for b in bins if b[0] + L <= cap + 1e-9]
            if c: b = max(c, key=lambda b: b[0])
            else: b = [0, []]; bins.append(b)
            b[0] += L; b[1].append(k)
        kinds = len({tuple(sorted(b[1])) for b in bins})
        score = (len(bins), kinds, -max(cap - b[0] for b in bins))
        if best is None or score < best[0]: best = (score, bins)
    out = [sorted(b[1], key=lambda k: -stock[k]['dim'][0]) for b in best[1]]
    out.sort(key=lambda b: (b, len(b)))
    return out, lb

# ---------- 2D guillotine tree ----------
def sheet(tree, size=(96, 48)):
    """tree: part key, or ('V'|'H', [(size, subtree), ...]). V cuts across the 96" length, H cuts along it."""
    R, C, W = [], [], []
    def go(t, x, y, w, h):
        if t is None: W.append((x, y, w, h)); return
        if isinstance(t, str): R.append((x, y, w, h, t)); return
        d, kids = t; p = 0; full = w if d == 'V' else h; todo = []
        for s, sub in kids:
            if s is None: s = full - p
            assert p + s <= full + 1e-6, (t, p, s, full)
            todo.append((sub, p, s)); p += s
            if full - p > 1e-6:
                C.append((x+p+KERF/2, y, x+p+KERF/2, y+h) if d == 'V' else (x, y+p+KERF/2, x+w, y+p+KERF/2)); p += KERF
        if full - p > .25: W.append((x+p, y, full-p, h) if d == 'V' else (x, y+p, w, full-p))
        for sub, p0, s in todo:
            go(sub, *((x+p0, y, s, h) if d == 'V' else (x, y+p0, w, s)))
    go(tree, 0, 0, *size)
    return {'size': size, 'rects': R, 'cuts': C, 'waste': W}

# ---------- renders ----------
def _rgb(h): return tuple(int(h[i:i+2], 16) / 255 for i in (1, 3, 5))
def render(path, items, view, size=(1500, 1000), zoom=1.0, ortho=None, marks=()):
    """items: [(part, colour, offset, opacity)]. ortho: (u0,u1,v0,v1) window for a scaled view.
    Returns the pixel position of each 3D point in marks."""
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetMultiSamples(8); win.SetSize(*size); win.AddRenderer(ren)
    for p, colr, off, op in items:
        v, t = p.tess()
        pts = vtk.vtkPoints(); [pts.InsertNextPoint(q) for q in v]
        ca = vtk.vtkCellArray()
        for a in t:
            ca.InsertNextCell(3); [ca.InsertCellPoint(i) for i in a]
        pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(ca)
        nf = vtk.vtkPolyDataNormals(); nf.SetInputData(pd); nf.SetFeatureAngle(25); nf.ConsistencyOn(); nf.AutoOrientNormalsOn()
        m = vtk.vtkPolyDataMapper(); m.SetInputConnection(nf.GetOutputPort())
        m.SetResolveCoincidentTopologyToPolygonOffset(); m.SetRelativeCoincidentTopologyPolygonOffsetParameters(2, 2)
        a = vtk.vtkActor(); a.SetMapper(m); a.SetPosition(*off); pr = a.GetProperty()
        pr.SetColor(*_rgb(colr)); pr.SetAmbient(.62 if ortho else .42); pr.SetDiffuse(.5 if ortho else .72); pr.SetSpecular(.04); pr.SetOpacity(op); ren.AddActor(a)
        ep = vtk.vtkPoints(); ec = vtk.vtkCellArray()
        for e in p.edges:
            ec.InsertNextCell(len(e)); [ec.InsertCellPoint(ep.InsertNextPoint(q)) for q in e]
        ed = vtk.vtkPolyData(); ed.SetPoints(ep); ed.SetLines(ec)
        em = vtk.vtkPolyDataMapper(); em.SetInputData(ed); ea = vtk.vtkActor(); ea.SetMapper(em); ea.SetPosition(*off)
        ea.GetProperty().SetColor(.23, .18, .13); ea.GetProperty().SetLineWidth(1.7); ea.GetProperty().LightingOff()
        ea.GetProperty().SetOpacity(op); ren.AddActor(ea)
    ren.AutomaticLightCreationOff()
    for pos, i in (((-.5, -1, 1.5), .78), ((1.2, -.5, .5), .34), ((0, 1, .4), .22)):
        l = vtk.vtkLight(); l.SetLightTypeToSceneLight(); l.SetPosition(*[c*1000 for c in pos]); l.SetFocalPoint(0, 0, 0); l.SetIntensity(i); ren.AddLight(l)
    cam = ren.GetActiveCamera()
    if ortho:
        u0, u1, v0, v1 = ortho; cu, cv = (u0+u1)/2, (v0+v1)/2; cam.ParallelProjectionOn()
        f, d, up = {'front': ((cu, 0, cv), (0, -1, 0), (0, 0, 1)), 'side': ((0, cu, cv), (1, 0, 0), (0, 0, 1)), 'top': ((cu, cv, 0), (0, 0, 1), (0, 1, 0)),
                    'back': ((cu, 0, cv), (0, 1, 0), (0, 0, 1))}[view]
        cam.SetFocalPoint(*f); cam.SetPosition(*[a+500*b for a, b in zip(f, d)]); cam.SetViewUp(*up); cam.SetParallelScale((v1-v0)/2)
    else:
        cam.SetViewAngle(22); cam.SetFocalPoint(0, 0, 0); cam.SetPosition(*view); cam.SetViewUp(0, 0, 1); ren.ResetCamera(); cam.Zoom(.98*zoom)
        ss = vtk.vtkSSAOPass(); ss.SetRadius(6); ss.SetBias(.05); ss.SetKernelSize(96); ss.BlurOn()
        ss.SetDelegatePass(vtk.vtkRenderStepsPass())
        if all(i[3] == 1 for i in items): ren.SetPass(ss)
    ren.ResetCameraClippingRange(); win.Render()
    g = vtk.vtkWindowToImageFilter(); g.SetInput(win); g.ReadFrontBufferOff(); g.Update()
    out = []
    for q in marks:
        c = vtk.vtkCoordinate(); c.SetCoordinateSystemToWorld(); c.SetValue(*q); x, y = c.GetComputedDoubleDisplayValue(ren); out.append((x, size[1]-y))
    img = g.GetOutput(); d = img.GetDimensions(); arr = vtk_to_numpy(img.GetPointData().GetScalars()).reshape(d[1], d[0], -1)[::-1]
    from PIL import Image, ImageChops
    im = Image.fromarray(arr[:, :, :3].copy()); dx = dy = 0
    if not ortho:
        bb = ImageChops.difference(im, Image.new('RGB', im.size, 'white')).getbbox(); pad = 24
        bb = (max(0, bb[0]-pad), max(0, bb[1]-pad), min(d[0], bb[2]+pad), min(d[1], bb[3]+pad)); im = im.crop(bb); dx, dy = bb[:2]
    im.save(path); win.Finalize()
    return [(x-dx, y-dy) for x, y in out], im.size

def uri(p): return 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
def fig(path, size, body='', cap='', style=''):
    return (f'<figure style="{style}"><svg viewBox="0 0 {size[0]} {size[1]}"><image href="{uri(path)}" width="{size[0]}" height="{size[1]}"/>{body}</svg>'
            + (f'<figcaption>{cap}</figcaption>' if cap else '') + '</figure>')

def callouts(pts, keys, r=21, small=''):
    P = [[p[0]+(58 if k in small else 0), p[1]-(34 if k in small else 0)] for p, k in zip(pts, keys)]
    for _ in range(400):
        for i in range(len(P)):
            for j in range(i):
                dx, dy = P[i][0]-P[j][0], P[i][1]-P[j][1]; d = math.hypot(dx, dy) or .1
                if d < 2.3*r:
                    s = (2.3*r-d)/2/d; dx = dx or .1; P[i][0] += dx*s; P[i][1] += dy*s; P[j][0] -= dx*s; P[j][1] -= dy*s
    o = ''
    for a, b in zip(pts, P):
        if math.dist(a, b) > r*.6: o += f'<line x1="{a[0]:.0f}" y1="{a[1]:.0f}" x2="{b[0]:.0f}" y2="{b[1]:.0f}" stroke="#1d4f7c" stroke-width="2"/><circle cx="{a[0]:.0f}" cy="{a[1]:.0f}" r="4" fill="#1d4f7c"/>'
    for b, k in zip(P, keys):
        o += f'<circle cx="{b[0]:.0f}" cy="{b[1]:.0f}" r="{r}" fill="#fff" stroke="#1d4f7c" stroke-width="2.5"/><text x="{b[0]:.0f}" y="{b[1]+9:.0f}" class="ct" font-size="26">{k}</text>'
    return o

DRAWN = {}     # every scaled view made so far, so sketch_views() can reuse it
def drawing(tmp, name, items, view, win, dims, cap, ppi=16, fs=None):
    """Scaled orthographic view. dims: (axis 'h'|'v', a, b, position, [prefix]) in view inches; the text is measured from a and b."""
    DRAWN[name] = (items, view, win, dims, cap)
    u0, u1, v0, v1 = win; size = (int((u1-u0)*ppi), int((v1-v0)*ppi)); path = f'{tmp}/{name}.png'
    render(path, items, view, size, ortho=win)
    X = lambda u: (u-u0)*ppi
    Y = lambda v: (v1-v)*ppi
    fs = fs or 1.9*ppi; o = ''
    def tick(x, y): return f'<line x1="{x-7:.1f}" y1="{y+7:.1f}" x2="{x+7:.1f}" y2="{y-7:.1f}" stroke="#1d4f7c" stroke-width="3"/>'
    for dm in dims:
        ax, a, b, at = dm[:4]; pre = dm[4] if len(dm) > 4 else ''; t = pre + inch(abs(b-a)); w = len(t)*fs*.52
        if ax == 'h':
            y = Y(at); xm = (X(a)+X(b))/2; o += f'<line x1="{X(a)}" y1="{y}" x2="{X(b)}" y2="{y}" class="dl"/>' + tick(X(a), y) + tick(X(b), y)
            ty = y + fs*.35 if X(b)-X(a) > w+20 else y - fs*.45
            if ty > y: o += f'<rect x="{xm-w/2-4}" y="{y-fs/2}" width="{w+8}" height="{fs}" fill="#fff"/>'
            o += f'<text x="{xm}" y="{ty}" class="dt" font-size="{fs}">{t}</text>'
        else:
            x = X(at); ym = (Y(a)+Y(b))/2; o += f'<line x1="{x}" y1="{Y(a)}" x2="{x}" y2="{Y(b)}" class="dl"/>' + tick(x, Y(a)) + tick(x, Y(b))
            if abs(Y(a)-Y(b)) > w+20:
                o += f'<rect x="{x-fs/2}" y="{ym-w/2-4}" width="{fs}" height="{w+8}" fill="#fff"/><text transform="translate({x+fs*.35},{ym}) rotate(-90)" class="dt" font-size="{fs}">{t}</text>'
            else: o += f'<text x="{x+10}" y="{ym+fs*.35}" class="dt" style="text-anchor:start" font-size="{fs}">{t}</text>'
    return fig(path, size, o, cap)

# ---------- cut diagrams ----------
def svg_boards(boards, stock, length=96, trim=.5, word='Board'):
    o = ''; Y = 0
    groups = []
    for b in boards:
        if groups and groups[-1][0] == b: groups[-1][1] += 1
        else: groups.append([b, 1])
    n = 1; k = 10
    for b, q in groups:
        lab = f'{word} {n}' if q == 1 else f'{word}s {n} to {n+q-1}'; n += q; x = trim
        o += f'<text x="0" y="{Y+15}" class="bl">{lab}</text><rect x="0" y="{Y+22}" width="{length*k}" height="40" class="ws"/>'
        for i in b:
            L = stock[i]['dim'][0]; w = L*k; cx = (x+L/2)*k
            o += f'<rect x="{x*k}" y="{Y+22}" width="{w}" height="40" class="pt"/>'
            o += (f'<text x="{cx}" y="{Y+49}" class="pl"><tspan class="pk">{i}</tspan>  {inch(L)}</text>' if w > 90 else f'<text x="{cx}" y="{Y+48}" class="pl" style="font-size:15px">{i}</text>')
            x += L + KERF
        left = length - x
        if left > 9: o += f'<text x="{(x+left/2)*k}" y="{Y+48}" class="wt">offcut {fr(math.floor(left*4)/4)}"</text>'
        Y += 72
    return f'<svg class="bd" viewBox="-2 0 964 {Y}">{o}</svg>'

def svg_sheet(l, stock):
    k = 10; W, H = l['size']; o = f'<rect x="0" y="0" width="{W*k}" height="{H*k}" class="ws"/>'
    for x, y, w, h in l['waste']:
        if w >= 11 and h > 3: o += f'<text x="{(x+w/2)*k}" y="{(y+h/2)*k+5}" class="wt">{fr(math.floor(w*4)/4)} x {fr(math.floor(h*4)/4)}</text>'
    for x, y, w, h, p in l['rects']:
        cx, cy = (x+w/2)*k, (y+h/2)*k
        o += f'<rect x="{x*k}" y="{y*k}" width="{w*k}" height="{h*k}" class="pt"/>'
        t = f'{fr(w)} x {fr(h)}'
        if w >= 12 and h >= 6: o += f'<text x="{cx}" y="{cy-2}" class="pk" font-size="26" text-anchor="middle">{p}</text><text x="{cx}" y="{cy+20}" class="pl">{t}</text>'
        elif w >= 12: o += f'<text x="{cx}" y="{cy+6}" class="pl"><tspan class="pk">{p}</tspan>  {t}</text>'
        elif h >= 20: o += f'<text transform="translate({cx+6},{cy}) rotate(-90)" class="pl"><tspan class="pk">{p}</tspan>  {t}</text>'
        elif h >= 8: o += f'<text x="{cx}" y="{cy-2}" class="pk" font-size="22" text-anchor="middle">{p}</text><text x="{cx}" y="{cy+16}" class="pl" style="font-size:14px">{t}</text>'
        else: o += f'<text x="{cx}" y="{cy+6}" class="pk" font-size="17" text-anchor="middle">{p}</text>'
    for i, (a, b, c, d) in enumerate(l['cuts'], 1):
        o += f'<line x1="{a*k}" y1="{b*k}" x2="{c*k}" y2="{d*k}" class="ctl"/>'
        r = 7.5 if a == c and d-b < 6 else 10
        px, py = (a*k, b*k+r+1) if a == c else (a*k+r+1, b*k)
        o += f'<circle cx="{px}" cy="{py}" r="{r}" fill="#b3372b"/><text x="{px}" y="{py+r*.42}" class="cn" style="font-size:{r*1.2}px">{i}</text>'
    return f'<svg class="bd" viewBox="-12 -4 {W*k+24} {H*k+18}">{o}</svg>'

def cut_table(stock, order=None):
    o = '<table><tr><th>Part</th><th>Name</th><th>Qty</th><th>Finished size (T x W x L)</th><th>Stock</th><th>Notes</th></tr>'
    for k, s in stock.items():
        L, W, T = s['dim']
        o += f'<tr><td class="k">{k}</td><td>{s["name"]}</td><td class="n">{s["qty"]}</td><td class="n">{fr(T)} x {fr(W)} x <b>{inch(L)}</b></td><td>{s.get("src", "")}</td><td>{s.get("note","")}</td></tr>'
    return o + '</table>'

def table(head, rows): return '<table><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr>' + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows) + '</table>'
def ol(xs): return '<ol>' + ''.join(f'<li>{x}</li>' for x in xs) + '</ol>'
def ul(xs): return '<ul>' + ''.join(f'<li>{x}</li>' for x in xs) + '</ul>'

CSS = '''@page{size:letter;margin:.55in .6in .6in;@bottom-right{content:"Page " counter(page) " of " counter(pages);font:9pt "Segoe UI"}@bottom-left{content:"TITLE";font:9pt "Segoe UI"}}
*{box-sizing:border-box}body{font:10.3pt/1.42 "Segoe UI",sans-serif;color:#22201d;margin:0}
h1{font:600 27pt/1.08 Bahnschrift,"Segoe UI";margin:0 0 6pt}h2{font:600 17pt/1.15 Bahnschrift,"Segoe UI";margin:0 0 7pt;padding-bottom:4pt;border-bottom:1.5pt solid #22201d;break-after:avoid}
h3{font:600 12.5pt/1.2 Bahnschrift,"Segoe UI";margin:12pt 0 4pt;break-after:avoid}section{break-before:page}section:first-child{break-before:auto}
p{margin:0 0 7pt}ol,ul{margin:0 0 8pt;padding-left:18pt}li{margin-bottom:3.5pt}figure{margin:6pt 0;break-inside:avoid;text-align:center}figure svg{width:100%;max-height:100%;display:block}
figcaption{font-size:9pt;color:#5a554d;margin-top:3pt;text-align:left}table{border-collapse:collapse;width:100%;font-size:9.3pt;margin:4pt 0 10pt}tr{break-inside:avoid}
th{text-align:left;font-weight:600;border-bottom:1.2pt solid #22201d;padding:3pt 6pt 3pt 0}td{border-bottom:.5pt solid #cfcac0;padding:3pt 6pt 3pt 0;vertical-align:top}td.k{font:600 11pt Bahnschrift;color:#1d4f7c}td.n{white-space:nowrap;font-variant-numeric:tabular-nums}
.box{border:1.2pt solid #b3372b;padding:7pt 10pt;margin:8pt 0;break-inside:avoid}.box b:first-child{color:#b3372b}.step{break-inside:avoid;margin-bottom:12pt;display:grid;grid-template-columns:3.2in 1fr;gap:14pt;align-items:start}.step h3{margin-top:0}.step figure{margin:0 auto}
.two{display:grid;grid-template-columns:1fr 1fr;gap:14pt}.facts{display:flex;gap:26pt;margin:8pt 0 4pt}.facts div{font-size:9pt;color:#5a554d}.facts b{display:block;font:600 14pt Bahnschrift;color:#22201d}
.bd{width:100%;display:block;margin:4pt 0 8pt;break-inside:avoid}text{font-family:"Segoe UI"}.ws{fill:#eeece6;stroke:#22201d;stroke-width:1.2}.pt{fill:#f3ddb1;stroke:#22201d;stroke-width:1.2}.pl{font-size:16px;text-anchor:middle}.pk{font-weight:700;fill:#1d4f7c;font-family:Bahnschrift}
.wt{font-size:14px;fill:#6b665c;text-anchor:middle}.bl{font-size:15px;font-weight:600}.ctl{stroke:#b3372b;stroke-width:2;stroke-dasharray:7 4}.cn{fill:#fff;font-size:12px;font-weight:700;text-anchor:middle}
.dl{stroke:#1d4f7c;stroke-width:1.8}.dt{fill:#1d4f7c;font-weight:600;text-anchor:middle}.ct{font-weight:700;fill:#1d4f7c;text-anchor:middle;font-family:Bahnschrift}'''

def pdf(title, sections, out, tmp):
    h = f'<!doctype html><meta charset=utf-8><title>{html.escape(title)}</title><style>{CSS.replace("TITLE", title)}</style>' + ''.join(f'<section>{s}</section>' for s in sections)
    f = f'{tmp}/plan.html'; pathlib.Path(f).write_text(h, encoding='utf-8')
    edge = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
    if os.path.exists(out): os.remove(out)
    subprocess.run([edge, '--headless=new', '--disable-gpu', f'--user-data-dir={tmp}/edge', '--no-pdf-header-footer', f'--print-to-pdf={os.path.abspath(out)}', 'file:///' + os.path.abspath(f).replace('\\', '/')], check=True, capture_output=True, timeout=90)  # nosec B603  # fixed Edge path, argument list, local files
    assert os.path.exists(out)

# ---------- viewer + CAD ----------
def viewer(title, parts, stock, steps, out, extra_names):
    data = []
    for p in parts:
        v, t = p.tess(); s = stock.get(p.key)
        d = s and s.get('fin', s['dim']); lab = f'{p.key}  {s["name"]}: {fr(d[2])} x {fr(d[1])} x {inch(d[0])}' if s else extra_names.get(p.key, p.key)
        data.append(dict(k=p.key, l=lab, m=p.mat, s=p.step, e=p.ex, v=[round(c, 3) for q in v for c in q], t=[i for a in t for i in a],
                         g=[round(c, 3) for e in p.edges for a, b in zip(e, e[1:]) for c in (*a, *b)]))
    tpl = pathlib.Path(f'{HERE}/viewer_template.html').read_text(encoding='utf-8')
    js = pathlib.Path(f'{HERE}/vendor/three.min.js').read_text(encoding='utf-8') + '\n' + pathlib.Path(f'{HERE}/vendor/OrbitControls.js').read_text(encoding='utf-8')
    tpl = tpl.replace('/*TITLE*/', html.escape(title)).replace('/*DATA*/', json.dumps(dict(parts=data, steps=steps, col=COL)).replace('</', '<\\/')).replace('/*THREE*/', js)
    pathlib.Path(out).write_text(tpl, encoding='utf-8')

def cad(parts, stock, stem):
    import trimesh, numpy as np
    # STEP files are read as millimeters, so those solids are scaled from inches
    asm = cq.Assembly(name=os.path.basename(stem)); sc = trimesh.Scene(); n = {}
    for p in parts:
        if p.mat in REF: continue
        n[p.key] = n.get(p.key, 0) + 1; nm = (f'{p.key} {stock[p.key]["name"]}' if p.key in stock else p.key).replace(',', '').replace(' ', '_') + f'_{n[p.key]}'
        asm.add(p.solid.scale(25.4), name=nm, color=cq.Color(*_rgb(COL[p.mat])))
        v, t = p.tess(); m = trimesh.Trimesh(np.array(v), np.array(t), process=False)
        m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=p.mat, baseColorFactor=[int(255*c) for c in _rgb(COL[p.mat])]+[255]))
        sc.add_geometry(m, node_name=nm, geom_name=nm)
    asm.export(stem + '.step')
    d = trimesh.exchange.dae.export_collada([g.copy() for g in sc.geometry.values()])
    d = d.replace(b'<up_axis>Y_UP</up_axis>', b'<unit name="inch" meter="0.0254"/><up_axis>Z_UP</up_axis>')
    for i, nm in enumerate(sc.geometry): d = d.replace(f'id="node{i}" name="node{i}"'.encode(), f'id="node{i}" name="{nm}"'.encode())
    pathlib.Path(stem + '.dae').write_bytes(d)
    wood = cq.Compound.makeCompound([p.solid for p in parts if p.mat not in REF]); cq.exporters.export(cq.Workplane(obj=wood), stem + '.stl')
    return len(sc.geometry)

def weight(parts):
    w = sum(p.solid.Volume()/1728*{'lumber': 31, 'ply': 35, 'paint': 35, 'osb': 40, 'birch': 42, 'pine': 28, 'cream': 28, 'stain': 28, 'poplar': 28, 'oak': 44, 'black': 44, 'oakstain': 44}.get(p.mat, 0) for p in parts); return round(w/5)*5

def svg_planks(bs, first=1):
    """Ripped boards from sheet(): 10 px per inch along the board, 15 across, so narrow strips can be read."""
    o = ''; Y0 = 0; g = []; n = first; kx, ky = 10, 15
    for b in bs:
        if g and g[-1][0]['rects'] == b['rects']: g[-1][1] += 1
        else: g.append([b, 1])
    for b, q in g:
        BL, BW = b['size']; lab = f'Board {n}' if q == 1 else f'Boards {n} to {n+q-1}'; n += q
        o += f'<text x="0" y="{Y0+15}" class="bl">{lab}</text><rect x="0" y="{Y0+22}" width="{BL*kx}" height="{BW*ky}" class="ws"/>'
        for x, y, w, h, k in b['rects']:
            f = 11 if h < 1 else 15 if h < 3 else 17; t = f' {fr(w)} x {fr(h)}"' if w >= 12 else ''
            o += f'<rect x="{x*kx}" y="{Y0+22+y*ky}" width="{w*kx}" height="{h*ky}" class="pt"/><text x="{(x+w/2)*kx}" y="{Y0+22+(y+h/2)*ky+f*.36}" class="pl" style="font-size:{f}px"><tspan class="pk">{k}</tspan>{t}</text>'
        end = max(r[0]+r[2] for r in b['rects']); left = BL-end-KERF
        if left > 9: o += f'<text x="{(end+left/2)*kx}" y="{Y0+22+BW*ky/2+5}" class="wt">offcut {fr(math.floor(left*4)/4)}"</text>'
        Y0 += BW*ky+34
    return f'<svg class="bd" viewBox="-2 0 964 {Y0}">{o}</svg>'

class Sketch:
    """Writes an editable Excalidraw file. Coordinates are inches with y up; each view has its own origin on the page."""
    def __init__(self, scale=12): self.k = scale; self.el = []; self.o = (0, 0); self.g = []
    def view(self, x, y, group): self.o = (x, y); self.g = [group]     # page position, in pixels, of the view's 0,0
    def P(self, u, v): return self.o[0]+u*self.k, self.o[1]-v*self.k
    def _add(self, type, x, y, w, h, **k):
        n = len(self.el)+1
        e = dict(id=f'el{n}', type=type, x=round(x, 2), y=round(y, 2), width=round(w, 2), height=round(h, 2), angle=0, strokeColor='#1e1e1e', backgroundColor='transparent', fillStyle='solid', strokeWidth=1,
                 strokeStyle='solid', roughness=1, opacity=100, groupIds=list(self.g), frameId=None, index=None, roundness=None, seed=n*7919, version=1, versionNonce=n*104729, isDeleted=False, boundElements=[], updated=1, link=None, locked=False)
        e.update(k); self.el.append(e)
    def rect(self, u0, u1, v0, v1, fill='transparent', **k):
        x, y = self.P(min(u0, u1), max(v0, v1)); self._add('rectangle', x, y, abs(u1-u0)*self.k, abs(v1-v0)*self.k, backgroundColor=fill, **k)
    def line(self, pts, fill='transparent', type='line', **k):
        q = [self.P(*p) for p in pts]; x0, y0 = q[0]; r = [[round(x-x0, 2), round(y-y0, 2)] for x, y in q]
        xs, ys = [a[0] for a in r], [a[1] for a in r]
        self._add(type, x0, y0, max(xs)-min(xs), max(ys)-min(ys), points=r, lastCommittedPoint=None, startBinding=None, endBinding=None, startArrowhead=k.pop('sa', None), endArrowhead=k.pop('ea', None), backgroundColor=fill, **k)
    def text(self, u, v, t, size=20, color='#1e1e1e', align='center', **k):
        x, y = self.P(u, v); L = t.split('\n'); w = max(map(len, L))*size*.52; h = len(L)*size*1.25
        self._add('text', x-(w/2 if align == 'center' else 0), y-h/2, w, h, text=t, originalText=t, fontSize=size, fontFamily=2, textAlign=align, verticalAlign='top', containerId=None, lineHeight=1.25, autoResize=True, strokeColor=color, **k)
    def dim(self, ax, a, b, at, size=18, pre='', left=False):
        c = '#1971c2'; t = pre + inch(abs(b-a)); m = (a+b)/2
        self.line([(a, at), (b, at)] if ax == 'h' else [(at, a), (at, b)], type='arrow', sa='bar' if abs(b-a) < 4 else 'arrow', ea='bar' if abs(b-a) < 4 else 'arrow', strokeColor=c, roughness=0)
        if ax == 'h': self.text(m, at+1.1, t, size, c)
        else: self.text(at-.5-len(t)*size*.52/self.k if left else at+.5, m, t, size, c, align='left')
    def save(self, path):
        pathlib.Path(path).write_text(json.dumps(dict(type='excalidraw', version=2, source='woodworking plans', elements=self.el, appState=dict(viewBackgroundColor='#ffffff', gridSize=None), files={}), indent=1), encoding='utf-8')

def _outline(wire):
    """Corner points of a wire in order; curved edges get a few extra points."""
    from OCP.BRepTools import BRepTools_WireExplorer
    x = BRepTools_WireExplorer(wire.wrapped); out = []
    while x.More():
        e = cq.Edge(x.Current()); v = cq.Vector(*cq.Vertex(x.CurrentVertex()).toTuple()); out.append(v)
        if e.geomType() != 'LINE':
            n = 24 if e.IsClosed() else 8; q = [e.positionAt(i/n) for i in range(n+1)]
            if (q[0]-v).Length > (q[n]-v).Length: q.reverse()
            out += q[1:n]
        x.Next()
    return [p.toTuple() for p in out]

def _hull(pts):
    pts = sorted(set((round(a, 3), round(b, 3)) for a, b in pts))
    def half(ps):
        h = []
        for p in ps:
            while len(h) > 1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1]) - (h[-1][1]-h[-2][1])*(p[0]-h[-2][0]) <= 0: h.pop()
            h.append(p)
        return h[:-1]
    return half(pts) + half(pts[::-1])

def _area(q): return abs(sum(q[i-1][0]*q[i][1]-q[i][0]*q[i-1][1] for i in range(len(q))))/2

def flat_view(items, view, res=6):
    """Parts as flat polygons, back to front: [(part number, color, outline, holes)]. Faces nothing can see are left out."""
    import numpy as np
    to = {'front': lambda p: (p[0], p[2], -p[1]), 'side': lambda p: (p[1], p[2], p[0]), 'top': lambda p: (p[0], p[1], p[2])}[view]; F = []
    for i, (part, col, off, _) in enumerate(items):
        s = part.solid.translate(cq.Vector(*off)); fs = s.Faces()
        if sum(f.Area() for f in fs if f.geomType() != 'PLANE') > .4*sum(f.Area() for f in fs):      # rounded hardware: one simple outline
            q = [to(v.toTuple()) for v in s.tessellate(.05, .4)[0]]; h = _hull([a[:2] for a in q])
            if _area(h) > .1: F.append((max(a[2] for a in q), i, col, h, []))
            continue
        for f in fs:
            if f.geomType() != 'PLANE':
                if part.mat == 'metal':      # wheels and rods
                    q = [to(v.toTuple()) for v in f.tessellate(.02, .2)[0]]; h = _hull([a[:2] for a in q])
                    if _area(h) > .3: F.append((max(a[2] for a in q), i, col, h, []))
                continue
            nz = to(f.normalAt().toTuple())[2]
            if nz < .2: continue
            q = [to(p) for p in _outline(f.outerWire())]; o = [a[:2] for a in q]; A = _area(o); per = sum(math.dist(o[j-1], o[j]) for j in range(len(o)))
            if A < .15 or 2*A/per < (.06 if nz > .95 else .13): continue
            holes = [h for h in ([to(p)[:2] for p in _outline(w)] for w in f.innerWires()) if _area(h) > 2]
            F.append((max(a[2] for a in q), i, col, o, holes))
    F.sort(key=lambda f: round(f[0], 4))
    us, vs = [a for f in F for a, b in f[3]], [b for f in F for a, b in f[3]]; u0, v0 = min(us), min(vs)
    own = np.full((int((max(vs)-v0)*res)+2, int((max(us)-u0)*res)+2), -1); gy, gx = np.mgrid[:own.shape[0], :own.shape[1]]; gx = u0+(gx+.37)/res; gy = v0+(gy+.41)/res
    def inside(q):
        m = np.zeros(own.shape, bool)
        for (a, b), (c, d) in zip(q, q[1:]+q[:1]):
            if b != d: m ^= ((b > gy) != (d > gy)) & (gx < (c-a)*(gy-b)/(d-b)+a)
        return m
    for n, f in enumerate(F):
        m = inside(f[3])
        for h in f[4]: m &= ~inside(h)
        own[m] = n
    seen = np.bincount(own[own >= 0], minlength=len(F))
    return [f[1:] for n, f in enumerate(F) if seen[n] >= 2]

SKETCH_COL = {COL['black']: '#868e96', COL['bronze']: '#343a40'}
def sketch_views(path, title, note, names, legend, scale=12, size=20):
    """An editable Excalidraw file of the plan's own scaled views. names: view -> heading. 'top' goes under 'front', the rest in a row."""
    sk = Sketch(scale); x = 0; low = {}
    for name, head in names.items():
        items, view, (u0, u1, v0, v1), dims, cap = DRAWN[name]; under = view == 'top'
        X = low['front'][0] if under else x; Y = low['front'][1]+80+v1*scale if under else 140+max(DRAWN[n][2][3] for n in names if DRAWN[n][1] != 'top')*scale
        sk.view(X-u0*scale, Y, head)
        for i, col, o, holes in flat_view(items, view):
            sk.g = [f'{head} part {i}', head]; col = SKETCH_COL.get(col, col)
            if holes:
                q = list(o)
                for h in holes:
                    a, b = min(((a, b) for a in range(len(o)) for b in range(len(h))), key=lambda t: math.dist(o[t[0]], h[t[1]])); k = q.index(o[a])
                    q[k+1:k+1] = h[b:]+h[:b+1]+[o[a]]
                sk.line(q+q[:1], col, strokeColor='transparent', roughness=0)
                for w in [o]+holes: sk.line(w+w[:1], roughness=0)
            else: sk.line(o+o[:1], col, roughness=0)
        sk.g = [head]
        for d in dims: sk.dim(*d[:4], size=size, pre=d[4] if len(d) > 4 else '', left=d[0] == 'v' and d[3] < u0+.25*(u1-u0) and d[3] < 0)
        sk.text((u0+u1)/2, v0-1.5, cap, size)
        low[view] = (X, Y-(v0-3)*scale)
        if not under: x += (u1-u0)*scale+60
    y = max(b for a, b in low.values())+50; sk.view(0, y, 'notes'); s = size/scale
    sk.text(0, 0, note, size+2, '#c92a2a', align='left'); u = 0
    for mat, t in legend.items():
        c = COL[mat]; sk.rect(u, u+1.5*s, -3.4*s, -1.9*s, SKETCH_COL.get(c, c)); sk.text(u+2*s, -2.65*s, t, size, align='left'); u += (4+len(t)*.55)*s
    sk.view(0, 40, 'title'); sk.text(0, 0, title, size+14, align='left'); sk.text(0, -(size+22)/scale, 'Edit freely. The PDF plan has the exact cut list and steps; changes here do not update it.', size, '#868e96', align='left')
    sk.save(path); print(' Excalidraw elements', len(sk.el))
