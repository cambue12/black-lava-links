"""The cast kit: every newer golfer is sculpted from smooth signed-distance shapes on one of the four original skeletons,
so all the swings, dances and falls work on everyone. Blender axes: +x is the golfer's left, -y is forward, z is up. Metres."""
import sys, os, json, struct, gzip, pickle, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from person import *
import person as PM, face as FC
from face import hexc, INKC
import build as BD
from build import skinw, allweights, fingerw, smoothw, BONES, IX
CLOTH = (.64, .62, .84, 0); WHITE = (.72, .70, .90, 0); SKIN = (.79, .60, .62, 0); FUR = (.70, .62, .76, 0); HAIR = (.60, .56, .70, .22); METAL = (.60, .64, .84, 1.); PLASTIC = (.66, .66, .86, .55); LEATHER = (.66, .60, .68, .45); GLOW = (1, 1, 1, 0); DARK = (.70, .66, .84, .5)
R = rot
def mir(p): return np.c_[np.abs(p[:, 0]), p[:, 1:]].astype(F)
def rod(p, a, b, r, r2=None): return cone(p, a, b, r, r if r2 is None else r2)
def cyl(p, a, b, r, e=.006):
    """flat-ended cylinder with rounded edges"""
    a = A(*a); b = A(*b); ba = b - a; L = np.linalg.norm(ba); u = ba / L; q = p - a; t = q @ u; d = np.linalg.norm(q - t[:, None] * u, axis=1); x = np.maximum(d - r, 0) if False else d - (r - e); y = np.abs(t - L / 2) - (L / 2 - e)
    return np.minimum(np.maximum(x, y), 0) + np.sqrt(np.maximum(x, 0) ** 2 + np.maximum(y, 0) ** 2) - e
def torus(p, c, ra, r, ax='z', sq=1.):
    q = p - A(*c); i = 'xyz'.index(ax); o = [k for k in range(3) if k != i]; d = np.sqrt(q[:, o[0]] ** 2 + (q[:, o[1]] * sq) ** 2) - ra; return np.sqrt(d * d + q[:, i] ** 2) - r
def prof(p, rows, e=2.3):
    """a body of oval slices: rows of (z, half width, half depth, centre y)"""
    r = np.array(rows, float); z = p[:, 2]; a = spl(z, r[:, 0], r[:, 1]); b = spl(z, r[:, 0], r[:, 2]); c = spl(z, r[:, 0], r[:, 3]); k = (np.abs(p[:, 0] / a) ** e + np.abs((p[:, 1] - c) / b) ** e) ** (1 / e); d = (k - 1) * np.minimum(a, b)
    return smax(smax(d, r[0, 0] - z, .03), z - r[-1, 0], .03).astype(F)
def curvepts(pts, n=14):
    from scipy.interpolate import CubicSpline
    P = np.array(pts, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return CubicSpline(t, P)(np.linspace(0, t[-1], n)), np.linspace(0, 1, n)
def tube(p, pts, rad, k=0., n=12):
    """a smooth curved limb: pts are control points, rad a list of radii spread along it"""
    P, u = curvepts(pts, n); r = np.interp(u, np.linspace(0, 1, len(rad)), rad); return path(p, P, r, k)
def star(p2, r, n=5, k=.45, rot_=0.):
    a = np.arctan2(p2[:, 0], p2[:, 1]) + rot_; d = np.hypot(p2[:, 0], p2[:, 1]); s = np.pi / n; q = np.abs((a + s) % (2 * s) - s) / s; return d - r * (1 - (1 - k) * q)
def cut(v, n, f, g, snap=.10):
    """split triangles exactly along g = 0; returns new arrays and a flag per triangle: inside or not"""
    g = np.where(np.abs(g) < 1e-7, 1e-7, g).astype(float); V = [v]; N = [n]; edge = {}; nv = len(v); out = []; lab = []; s = g < 0; m = s[f]; k = m.sum(1); keep = (k == 0) | (k == 3); out.append(f[keep]); lab.append(k[keep] == 3); nx = []; nn = []; tr = []; tl = []
    def e(a, b):
        nonlocal nv
        key = (a, b) if a < b else (b, a); i = edge.get(key)
        if i is None:
            t = g[a] / (g[a] - g[b]); nx.append(v[a] + (v[b] - v[a]) * t); q = n[a] + (n[b] - n[a]) * t; nn.append(q / (np.linalg.norm(q) + 1e-9)); i = edge[key] = nv; nv += 1
        return i
    for t in f[~keep]:
        q = s[t]; i = int(np.where(q == (q.sum() == 1))[0][0]); a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; x, y = e(a, b), e(a, c); tr += [[a, x, y], [x, b, c], [x, c, y]]; one = bool(s[a]); tl += [one, not one, not one]
    if tr: V.append(np.array(nx)); N.append(np.array(nn)); out.append(np.array(tr)); lab.append(np.array(tl))
    return np.concatenate(V), np.concatenate(N), np.concatenate(out), np.concatenate(lab)
def refine(v, n, f, fn, g, rounds=2, tol=.0022, cap=3000):
    """add points only where a painted edge bends inside a triangle, so patterns come out sharp without a dense mesh"""
    for _ in range(rounds):
        if len(f) > cap: break
        e = np.sort(np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1); ue, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.ravel().reshape(3, -1).T; a, b = ue[:, 0], ue[:, 1]; mid = (v[a] + v[b]) / 2; L = np.linalg.norm(v[a] - v[b], axis=1); gm = g(mid.astype(F)); ga = fn[a]; gb = fn[b]; bad = (np.abs(gm - (ga + gb) / 2) > np.maximum(tol, L * .10)) & (np.minimum(np.minimum(np.abs(ga), np.abs(gb)), np.abs(gm)) < L * .8) & (L > .0085) | (np.minimum(np.minimum(np.abs(ga), np.abs(gb)), np.abs(gm)) < L * .55) & (L > .026)
        if not bad.any(): break
        idx = -np.ones(len(ue), int); idx[bad] = len(v) + np.arange(bad.sum()); nm = n[a[bad]] + n[b[bad]]; v = np.r_[v, mid[bad]]; n = np.r_[n, nm / (np.linalg.norm(nm, axis=1, keepdims=True) + 1e-9)]; fn = np.r_[fn, gm[bad]]; m = idx[inv]; c = (m >= 0).sum(1); out = [f[c == 0]]
        for t, q in zip(f[c > 0], m[c > 0]):
            k = (q >= 0).sum()
            if k == 3: out.append(np.array([[t[0], q[0], q[2]], [q[0], t[1], q[1]], [q[2], q[1], t[2]], [q[0], q[1], q[2]]]))
            elif k == 1: i = int(np.where(q >= 0)[0][0]); A_, B_, C_ = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; out.append(np.array([[A_, q[i], C_], [q[i], B_, C_]]))
            else: i = int(np.where(q < 0)[0][0]); A_, B_, C_ = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; p, w = q[(i + 1) % 3], q[(i + 2) % 3]; out.append(np.array([[A_, B_, p], [A_, p, w], [w, p, C_]]))
        f = np.concatenate(out)
    return v, n, f, fn
_P = {}
def base(n):
    if n not in _P:
        fn = f'/tmp/base_{n}.pkl'
        if os.path.exists(fn): _P[n] = pickle.load(open(fn, 'rb'))
        else:
            p = Person(CHARS[n]); p.mh = None; _P[n] = p; J = p.J; J['root'] = np.zeros(3); pickle.dump(p, open(fn, 'wb'))
    return _P[n]
class Cast:
    """one golfer. add() takes shapes; face() lays the drawn face on the head; save() writes the game file"""
    def __init__(s, id, name, base_='nalu', k=1., line='', col='#ffffff', kind='human', head=None, **c):
        s.id = id; s.name = name; s.b = base_; s.k = k; s.P0 = base(base_); s.J = {q: np.array(v, float) for q, v in s.P0.J.items()}; s.c = {**CHARS[base_], **c}; s.meta = dict(id=id, name=name, base=base_, k=k, line=line, col=col, kind=kind); s.parts = []; s.chains = []; s.H = s.J['head']; s.KW = allweights(s.P0); s.fc = None; s.solid = []; s.W = {}; s.hz = head
        for q in ('skull', 'nose', 'ear', 'front', 'limbs'): setattr(s, '_' + q, getattr(Person, q).__get__(s))
        s.skull = s._skull; s.front = s._front; s.nose_ = s._nose; s.ears = s._ear
    # ---- anatomy, in the pose of the chosen skeleton
    def h(s, *o): return s.H + np.array(o, float)
    def hp(s, p): return (p - A(*s.H)).astype(F)
    def j(s, k): return s.J[k + '.L'] if k + '.L' in s.J else s.J[k]
    def armt(s, p):
        """metres along the arm from the shoulder"""
        q = mir(p); u, h = s.j('upperarm'), s.j('hand'); d = (h - u) / np.linalg.norm(h - u); return (q - A(*u)) @ A(*d)
    def cuff(s, p, t, w=None):
        """paint field for the end of a sleeve past t metres, or a band of half width w. Never touches the body"""
        a = s.armt(p); return np.maximum(t - a if w is None else np.abs(a - t) - w, s.arms(p) - .055)
    def armlen(s): return float(np.linalg.norm(s.j('hand') - s.j('upperarm')))
    def arms(s, p, r=(.050, .044, .046, .038), k=.018):
        q = mir(p); u, f, h = s.j('upperarm'), s.j('forearm'), s.j('hand'); return path(q, [u + [-.012, 0, -.012], f, f * .55 + h * .45, h], r, k)
    def legs(s, p, r=(.078, .062, .062, .052), k=.03):
        q = mir(p); t, h, f = s.j('thigh'), s.j('shin'), s.j('foot'); return path(q, [t + [0, .004, -.02], h, h * .55 + f * .45 + [0, .006, 0], f], r, k)
    def torso(s, p, w=1., d=1., belly=0., chest=0., hip=0., e=2.25):
        J = s.J; z = J['hips'][2]; c = J['chest'][2]; n = J['neck'][2]; sh = J['upperarm.L'][0]
        return prof(p, [(z - .085, .100 * w + hip, .092 * d + hip * .6, .004), (z - .01, .122 * w + hip + belly * .5, .104 * d + hip * .6 + belly * .7, -belly * .25), ((z + c) / 2, .114 * w + belly, .098 * d + belly * 1.1, -belly * .55), (c + .02, .122 * w + chest + belly * .5, .096 * d + chest * .6 + belly * .5, -belly * .2), (n - .045, (sh - .030) * (.80 + .2 * w) + chest * .6, .078 * d + chest * .3, .006), (n + .012, .060, .056, .012)], e)
    def neck(s, p, r=.055): return cone(p, s.J['neck'] - [0, -.004, .05], s.H + [0, .014, .10], r * 1.12, r)
    def hands(s, p, r=.0185, fat=1., cut_=0., palm=1., claw=0., fing=(0, 1, 2, 3, 4), k=.010):
        """cartoon hands: a soft palm and thick fingers that follow the finger bones, so they really hold the club"""
        q = mir(p); J = s.J; ha = J['hand.L']; m = J['middle1.L']; i = J['index1.L']; o = J['ring1.L']; d = np.minimum(rod(q, ha, m, .036 * palm, .034 * palm), .9)
        d = smin(d, rod(q, ha * .35 + i * .65, i, .026 * palm, .024 * palm), .02); d = smin(d, rod(q, ha * .35 + o * .65, J['pinky1.L'], .026 * palm, .022 * palm), .02)
        for n in fing:
            f = FNG[n]; P = [J[f'{f}{x}.L'] for x in (1, 2, 3, 4)]; t = P[2] + (P[3] - P[2]) * (.55 - cut_); w = r * fat * (1.12 if n == 0 else .92 if n == 4 else 1); d = smin(d, path(q, [P[0], P[1], P[2], t], [w * 1.04, w * 1.02, w, w * .94]), k)
        return d
    def shoes(s, p, w=1., l=1., hi=.0, toe=1.):
        """a rounded sneaker: fat toe, snug heel, optional high top"""
        q = mir(p); f, t = s.j('foot'), s.j('toe'); x = f[0] + .004; d = ell(q, (x + .010, t[1] - .010, .050), (.066 * w, .098 * l, .056 * toe)); d = smin(d, ell(q, (x, .028, .058), (.054 * w, .066, .060)), .05); d = smin(d, ell(q, (x + .004, -.045, .066), (.050 * w, .075, .050)), .04)
        if hi: d = smin(d, rod(q, (x, .024, .07), (x - .002, .022, .07 + hi), .054 * w), .025)
        return smax(d, -q[:, 2], .012)
    def shoe(s, col, sole='#ffffff', w=1., l=1., hi=.0, toe=1., cap=None, lace='#ffffff', sock=None, tris=1100, tint=PLASTIC, solez=.026):
        x = s.j('foot')[0] + .004; fn = lambda p: s.shoes(p, w, l, hi, toe); f = s.j('foot'); ty = s.j('toe')[1]
        P = [(lambda p: p[:, 2] - solez, sole, WHITE)]
        if cap: P.insert(0, (lambda p: np.maximum(p[:, 1] - (ty + .020), -p[:, 1] - 9), cap, tint))
        s.add('shoes', fn, col, tint, tris, P, h=.0062, w='shoe', part=2)
        if lace:
            def lc(p):
                q = mir(p); d = np.full(len(p), .3, F)
                for i, y in enumerate((-.062, -.036, -.010)): zc = .108 + i * .010 + (hi > .02) * .004; d = np.minimum(d, rod(q, (x - .026, y, zc - .010), (x + .034, y - .004, zc - .010), .0075))
                return np.maximum(d, fn(p) - .008)
            s.add('laces', lc, lace, WHITE, 260, h=.0045, w='shoe', part=2, ink=.55)
        if sock: s.add('socks', lambda p: np.maximum(np.maximum(s.legs(p) - .006, f[2] - .05 - p[:, 2]), p[:, 2] - sock[1]), sock[0], WHITE, 420, sock[2] if len(sock) > 2 else [], w='legs')
    def paws(s, p, w=1., toes=3, r=.030):
        q = mir(p); f, t = s.j('foot'), s.j('toe'); x = f[0] + .004; d = ell(q, (x + .008, t[1] + .022, .046), (.064 * w, .098, .050)); d = smin(d, ell(q, (x, .026, .056), (.052 * w, .056, .058)), .05)
        for i in range(toes): a = (i - (toes - 1) / 2) / max(1, toes - 1) * 2; d = smin(d, ell(q, (x + .008 + a * .038 * w, t[1] - .066 + abs(a) * .016, .036), (r * w, .036, .034)), .012)
        return smax(d, -q[:, 2], .012)
    # ---- clothes. Each is a solid a finger's width bigger than what it covers
    def top(s, p, gap=.014, hem=None, sleeve=.13, neck=None, sr=.0, flare=0., **t):
        J = s.J; hem = J['hips'][2] - .02 if hem is None else hem; neck = J['neck'][2] - .005 if neck is None else neck; d = s.torso(p, **t) - gap - flare * sstep(J['chest'][2], hem, p[:, 2]) - .006 * sstep(hem + .03, hem, p[:, 2])
        if sleeve: a = s.arms(p) - gap * .9 - sr * sstep(0, sleeve, s.armt(p)); d = smin(d, smax(a, s.armt(p) - sleeve, .010), .030)
        return smax(smax(d, hem - p[:, 2], .008), p[:, 2] - neck, .012)
    def bottom(s, p, gap=.014, end=None, waist=None, loose=.0, **t):
        J = s.J; end = J['shin.L'][2] + .02 if end is None else end; waist = J['hips'][2] + .035 if waist is None else waist; l = s.legs(p) - gap - loose * sstep(J['thigh.L'][2], end, p[:, 2]); d = smin(s.torso(p, **t) - gap * .8, l, .03)
        return smax(smax(d, end - p[:, 2], .008), p[:, 2] - waist, .008)
    def skirt(s, p, zt, zb, rt, rb, n=0, amp=.010, cy=.004, th=.010, bulge=0.):
        x, y = p[:, 0], p[:, 1] - cy; r = np.sqrt(x * x + y * y * 1.12); u = np.clip((zt - p[:, 2]) / (zt - zb), 0, 1); R_ = rt + (rb - rt) * u ** .85 + bulge * np.sin(np.pi * u)
        if n: R_ = R_ + amp * u * np.cos(np.arctan2(x, -y) * n)
        return smax(smax((r - R_) * .86, zb - p[:, 2], .008), p[:, 2] - zt, .008)
    def collar(s, p, r=.075, z=None, th=.016, y=.010): z = s.J['neck'][2] - .004 if z is None else z; return torus(p, (0, y, z), r, th, 'z', 1.08)
    # ---- assembling
    def add(s, name, fn, col, tint=CLOTH, tris=900, paint=(), h=.0085, w='head', part=1, ink=1., solid=True, lod=(1, .30, .10), box=None, nrm=None):
        """paint: (field, colour, tint) — wherever the field is negative. w: how it follows the bones"""
        s.parts.append(dict(name=name, fn=fn, col=col, tint=tint, tris=tris, paint=list(paint), h=h, w=w, part=part, ink=ink, solid=solid, lod=lod, box=box, nrm=nrm)); return s
    def chain(s, name, parent, pts): s.chains.append(dict(name=name, parent=parent, pts=[[float(x) for x in q] for q in pts])); return name
    def face(s, **c):
        d = dict(skin='#ffffff', st=SKIN, skintint=SKIN, ez=.205, ex=.080, mz=.078, iris=['#3a1f14', '#8a5226', '#c98a45'], brow='#3a1f1a', browt=.010, browz=.094, lash=.0085, blush='#ee6a4a'); d.update(c); s.fc = d; return s
    def weights(s, w, v, m):
        n = len(v); nb = len(BONES) + sum(len(c['pts']) for c in s.chains); W = np.zeros((n, nb))
        if callable(w): w = w(v)
        if isinstance(w, np.ndarray): W[:, :w.shape[1]] = w; return W
        if isinstance(w, tuple):                                            # ('chain', parent bone, chain name, u along it 0..1)
            _, par, name, uf = w; o = len(BONES)
            for c in s.chains:
                if c['name'] == name: break
                o += len(c['pts'])
            u = np.clip(uf(v), 0, 1); k = len(c['pts']); x = u * k; a = np.minimum(x.astype(int), k - 1); t = x - a; t = t * t * (3 - 2 * t); idx = [IX[par]] + [o + i for i in range(k)]; idx = np.array(idx); W[np.arange(n), idx[a]] += 1 - t; W[np.arange(n), idx[a + 1]] += t; return W
        if w in IX: W[:, IX[w]] = 1; return W
        if w == 'shoe':
            for S, q in (('L', 1), ('R', -1)):
                k = v[:, 0] * q > 0; ty = s.J['toe.' + S][1]; tt = sstep(ty + .045, ty - .02, v[:, 1]) * .9; sn = sstep(s.J['foot.' + S][2] + .015, s.J['foot.' + S][2] + .05, v[:, 2]); W[k, IX['toe.' + S]] = (tt * (1 - sn))[k]; W[k, IX['shin.' + S]] = sn[k]; W[k, IX['foot.' + S]] = (1 - W[k, IX['toe.' + S]] - sn[k])
            return W
        if w == 'skirt':
            z = v[:, 2]; zt = s.J['hips'][2] + .02; k = np.clip((zt - z) / .20, 0, 1); an = np.arctan2(v[:, 0], -(v[:, 1] - .004)); W[:, IX['hips']] = 1 - k
            for b, c in (('skirtF', 0), ('skirtL', np.pi / 2), ('skirtB', np.pi), ('skirtR', -np.pi / 2)): d = np.abs((an - c + np.pi) % (2 * np.pi) - np.pi); W[:, IX[b]] = k * np.maximum(0, 1 - d / (np.pi / 2))
            return W / W.sum(1, keepdims=True)
        if w in IX: W[:, IX[w]] = 1; return W
        if '.LR' in w:
            for S, q in (('L', 1), ('R', -1)): W[v[:, 0] * q > 0, IX[w.replace('.LR', '.' + S)]] = 1
            return W
        q = skinw(s.P0, s.KW, v, 'body' if w in ('skin', 'hands') else w)
        if w in ('skin', 'hands'): q = fingerw(s.P0, v, smoothw(m, q, 2))
        else: q = smoothw(m, q, 3)
        W[:, :q.shape[1]] = q; return W
    def bounds(s, fn, box):
        if box is not None: return np.array(box[0], F), np.array(box[1], F)
        g = np.stack(np.meshgrid(np.arange(-.96, .97, .04), np.arange(-.72, .73, .04), np.arange(-.04, 2.2, .04), indexing='ij'), -1).reshape(-1, 3).astype(F); d = fn(g); k = d < .055
        if not k.any(): raise ValueError('nothing there')
        return g[k].min(0) - .045, g[k].max(0) + .045
    def build(s):
        t0 = time.time(); L = [[], [], []]
        for p in s.parts:
            lo, hi = s.bounds(p['fn'], p['box']); fn = p['fn']
            try: V, Fc_ = mesh(fn, lo, hi, p['h'])
            except Exception as e: print('  !!', s.id, p['name'], e); continue
            for l in range(3):
                n = int(p['tris'] * p['lod'][l])
                if n < 24 and l: continue
                v, f = simplify(V, Fc_, n, 6); nm = grad(fn if p['nrm'] is None else p['nrm'], v.astype(F), max(.0025, p['h'] * .7 * (1 + l)))
                C = [(np.ones(len(f), bool), p['col'], p['tint'])]; face_c = np.zeros(len(f), int); cols = [(p['col'], p['tint'])]
                for q in p['paint']:
                    if l == 2 and len(q) > 3 and q[3] == 'fine': continue
                    g = q[0](v.astype(F))
                    if l < 2:
                        # colours painted earlier must survive the extra points, so carry them by parent triangle
                        if face_c.any():
                            vs, ns, fs_, gs, cs = [], [], [], [], []; o = 0
                            for cc_ in np.unique(face_c): a_, b_, c_, d_ = refine(v, nm, f[face_c == cc_], g, q[0], 2 if l == 0 else 1, .0022 if l == 0 else .006, 3000 if l == 0 else 700); vs.append(a_); ns.append(b_); fs_.append(c_ + o); gs.append(d_); cs.append(np.full(len(c_), cc_)); o += len(a_)
                            v, nm, f, g, face_c = np.concatenate(vs), np.concatenate(ns), np.concatenate(fs_), np.concatenate(gs), np.concatenate(cs)
                        else: v, nm, f, g = refine(v, nm, f, g, q[0], 3 if l == 0 else 1, .0022 if l == 0 else .006, 3000 if l == 0 else 700); face_c = np.zeros(len(f), int)
                    g = np.where(np.abs(g) < 1e-6, 1e-6, g); v2, n2, f2, lab = cut(v, nm, f, g)
                    # carry each triangle's colour through the cut
                    keep = np.isin((g[f] < 0).sum(1), (0, 3)); fc = np.r_[face_c[keep], np.repeat(face_c[~keep], 3)]; cols.append((q[1], q[2] if len(q) > 2 and q[2] is not None else p['tint'])); fc[lab] = len(cols) - 1; v, nm, f, face_c = v2, n2, f2, fc
                # what is buried inside something else never needs drawing
                cen = v[f].mean(1).astype(F); hide = np.zeros(len(f), bool)
                for o in s.parts:
                    if o is p or not o['solid']: continue
                    d = o['fn'](cen); m = d < -.013
                    if m.any(): idx = np.where(m)[0]; dv = np.max([o['fn'](v[f[idx, i]].astype(F)) for i in range(3)], 0); hide[idx[dv < -.009]] = True
                f = f[~hide]; face_c = face_c[~hide]
                if not len(f): continue
                key = f * len(cols) + face_c[:, None]; u, inv = np.unique(key.reshape(-1), return_inverse=True); vi = u // len(cols); ci = u % len(cols); v = v[vi]; nm = nm[vi]; f = inv.reshape(-1, 3); cc = np.array([hexc(c[0]) for c in cols]); tt = np.array([c[1] for c in cols], float)
                a = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); f = f[a > 1e-9]; m = dict(v=v, f=f); L[l].append(dict(v=v, n=nm, f=f, col=cc[ci], tint=tt[ci], ink=np.full(len(v), p['ink']), part=np.full(len(v), p['part']), w=s.weights(p['w'], v, m)))
        out = []
        for q in L:
            o = 0; f = []
            for m in q: f.append(m['f'] + o); o += len(m['v'])
            r = {k: np.concatenate([m[k] for m in q]) for k in q[0] if k != 'f'}; r['f'] = np.concatenate(f); out.append(r)
        fm = mo = None
        if s.fc:
            keep = PM.facen; sm = getattr(s, 'facefn', s.skull); PM.facen = lambda P, v, n: (grad(sm, v.astype(F), .016), None); fm, mo, _ = FC.build(s, s.fc); PM.facen = keep; fm['w'] = s.weights('head', fm['v'], None); fm['part'] = np.zeros(len(fm['v'])); fm = {k: v for k, v in fm.items() if k in ('v', 'n', 'f', 'col', 'tint', 'ink', 'part', 'w')}
        s.out = out, fm, mo; print(f'{s.id:10s} {time.time() - t0:5.0f}s', [len(q['f']) for q in out], 'face', 0 if fm is None else len(fm['f'])); return s
    def save(s, dir='public/cast'):
        os.makedirs(dir, exist_ok=True); lods, fm, mo = s.out; blob = bytearray(); hd = dict(s.meta, chains=s.chains, lods=[], face=None, top=float(max(lods[0]['v'][:, 2]))); 
        yup = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]]
        def put(a):
            while len(blob) % 4: blob.append(0)
            o = len(blob); blob.extend(a.tobytes()); return o
        def planar(a): return a.T.copy()
        def order(m):
            """neighbours together: triangles along a space-filling curve, points in the order they are first used"""
            F0 = m['f']; e = np.r_[F0[:, [0, 1]], F0[:, [1, 2]], F0[:, [2, 0]]]; own = {}; T = len(F0)
            for x, (a, b) in enumerate(e.tolist()): own[(a, b)] = x % T
            seen = np.zeros(T, bool); out = []; L_ = F0.tolist(); start = np.argsort(m['v'][F0].mean(1)[:, 2]).tolist()
            for t0 in start:
                st = [t0]
                while st:
                    t = st.pop()
                    if seen[t]: continue
                    tri = L_[t]; en = None
                    while t is not None:
                        seen[t] = True; tri = L_[t]
                        if en is not None: k = next((k for k in range(3) if (tri[(k + 1) % 3], tri[k]) == en or (tri[k], tri[(k + 1) % 3]) == en), 0); tri = [tri[k], tri[(k + 1) % 3], tri[(k + 2) % 3]]
                        out.append(tri); nx = None
                        for a, b in ((tri[1], tri[2]), (tri[2], tri[0]), (tri[0], tri[1])):
                            o_ = own.get((b, a))
                            if o_ is not None and not seen[o_]:
                                if nx is None: nx = o_; en = (a, b)
                                else: st.append(o_)
                        t = nx
            f = np.array(out); k = np.argmin(f, 1); u, first = np.unique(f.reshape(-1), return_index=True); o = u[np.argsort(first)]; re = np.empty(len(m['v']), int); re[o] = np.arange(len(o)); return {**{k_: a[o] for k_, a in m.items() if k_ != 'f'}, 'f': re[f]}, o
        def delta(a): return np.diff(a, axis=0, prepend=np.zeros((1,) + a.shape[1:], a.dtype)).astype(a.dtype)
        def geo(m):
            P = np.round(yup(m['v']) * 4096).astype(np.int16); N = np.round(np.clip(yup(m['n']), -1, 1) * 63).astype(np.int8); W = m['w']; i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); w[w < .03] = 0; w /= w.sum(1, keepdims=True); i = np.where(w > 0, i, 0); w8 = np.round(w * 31).astype(int) * 8; w8 = np.minimum(w8, 248); w8[:, 0] = 255 - w8[:, 1:].sum(1)
            lk = np.c_[np.round(m['col'] * 255), np.round(m['tint'] * 255), np.round(m['ink'] * 255), m['part']].astype(np.uint8); u, inv = np.unique(lk, axis=0, return_inverse=True); inv = inv.ravel()
            f = m['f'].reshape(-1); assert len(P) < 65536; hw = np.r_[0, np.maximum.accumulate(f)[:-1] + 1]; hw[0] = 0; e = (hw - f).astype(np.uint16)   # 0 means a brand new point
            return dict(n=len(P), t=len(f) // 3, p=put(planar(delta(P))), q=put(planar(delta(N))), f=put(e), l=put(u), ln=len(u), li=put(inv.astype(np.uint8 if len(u) < 256 else np.uint16)), j=put(planar(i.astype(np.uint8))), w=put(planar(w8.astype(np.uint8))))
        # order triangles and points so neighbours sit together
        for m in lods: hd['lods'].append(geo(order(m)[0]))
        if fm is not None:
            fo, o = order(fm); g = geo(fo); g['m'] = [[k, put(planar(delta((np.round(yup(v[o]) * 2048) ).astype(np.int16))))] for k, v in mo.items()]; hd['face'] = g
        j = json.dumps(hd, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); b = struct.pack('<I', len(j)) + j + bytes(blob); open(f'{dir}/{s.id}.bin', 'wb').write(b); print('   ', len(b) // 1024, 'KB,', len(gzip.compress(b, 9)) // 1024, 'KB packed'); return s
def eyes_on(s, x, z, r=.05): return None
