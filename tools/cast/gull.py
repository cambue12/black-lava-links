"""python tools/cast/gull.py  sculpts the seagull a golfer turns into, in loose pieces that the game hinges together -> public/pack/gull.bin
Same axes as the kit: +x is the bird's left, -y is forward, z is up. Each piece is saved around its own hinge."""
from kit import *
W_ = '#fdfbf4'; G_ = '#9fb2cf'; K_ = '#2a2633'; Y_ = '#ffc22e'; R_ = '#ff4d3d'; O_ = '#ff9148'; P_ = '#1a141c'
def feather(p, le, te, z, th, x0, x1):
    """a wing panel: front and back edge as rows of (x, y), a little arch, thin towards the back"""
    x = np.clip(p[:, 0], x0, x1); a = np.interp(x, *zip(*le)); b = np.interp(x, *zip(*te)); u = np.clip((p[:, 1] - a) / np.maximum(b - a, .02), 0, 1); mid = np.interp(x, *zip(*z)) + .030 * np.sin(u * np.pi * .9) - .012 * u; t = np.interp(x, *zip(*th)) * (1 - .62 * u) * (.75 + .5 * np.minimum(1, u * 6) * (1 - u * .3))
    d = smax((a - p[:, 1]) * .85, (p[:, 1] - b) * .85, .02); d = smax(d, np.maximum(x0 - p[:, 0], p[:, 0] - x1), .03); return smax(d, np.abs(p[:, 2] - mid) - t, .016).astype(F)
def under(p, le, te, z, x0, x1):
    """below the middle of the wing"""
    x = np.clip(p[:, 0], x0, x1); a = np.interp(x, *zip(*le)); b = np.interp(x, *zip(*te)); u = np.clip((p[:, 1] - a) / np.maximum(b - a, .02), 0, 1); return p[:, 2] - (np.interp(x, *zip(*z)) + .030 * np.sin(u * np.pi * .9) - .012 * u) + .004
def scal(rows, n, d, x0, x1):
    """a back edge cut into feather tips"""
    x = np.linspace(x0, x1, 60); y = np.interp(x, *zip(*rows)); u = (x - x0) / (x1 - x0) * n; return list(zip(x, y - d * np.abs(np.cos(u * np.pi)) ** 2.2))
H = A(0, -.335, .185)
def body(p):
    d = smin(ell(p, (0, .02, 0), (.185, .34, .165)), ell(p, (0, -.15, -.025), (.180, .20, .180)), .06); d = smin(d, cone(p, (0, -.17, .04), (0, -.31, .14), .135, .115), .07); q = p - A(0, .43, .015); w = .075 + .30 * np.clip(q[:, 1] + .13, 0, .3); tail = smax(smax(np.abs(q[:, 0]) - w, np.abs(q[:, 1]) - (.155 - .018 * np.abs(np.sin(p[:, 0] * 40))), .02), np.abs(q[:, 2] + .10 * q[:, 1]) - .017, .014); return smin(d, tail, .05)
def skull(p): q = p - H; return smin(smin(ell(q, (0, 0, 0), (.150, .158, .150)), ell(mir(q), (.055, -.070, -.045), (.082, .075, .070)), .04), ell(q, (0, .03, -.09), (.125, .13, .10)), .05)
def lid(p): q = mir(p - H); e = A(.076, -.118, .022); return smax(ell(q, e, (.076, .068, .078)), -((q - e) @ A(-.40, -.10, .91)) + .036, .008)   # heavy lids: it knows exactly what it is about to do
def eye(p): return ell(mir(p - H), (.076, -.118, .022), (.068, .060, .070))
def pupil(p): return ell(mir(p - H), (.064, -.180, .010), (.030, .03, .038))
def glint(p): return ell(p - H, (.078, -.178, .054), (.010, .03, .010)) if False else np.minimum(ell(p - H, (.076, -.182, .026), (.012, .035, .012)), ell(p - H, (-.052, -.182, .026), (.012, .035, .012)))
def beak(p):
    q = p - H; up = tube(q, [(0, -.110, -.020), (0, -.215, -.018), (0, -.305, -.034), (0, -.338, -.078)], [.060, .046, .034, .012], n=14); lo = tube(q, [(0, -.110, -.062), (0, -.205, -.072), (0, -.285, -.078)], [.044, .034, .013], n=10); return np.minimum(up, lo)
def spot(p): return ell(p - H, (0, -.268, -.082), (.05, .030, .026))
def smirk(p): q = mir(p - H); return rod(q, (.052, -.128, -.046), (.030, -.262, -.056), .0062)
def visor(p):
    q = p - H; band = smax(np.abs(ell(q, (0, .002, .006), (.166, .174, .166))) - .013, np.abs(q[:, 2] - .112 + .06 * q[:, 1]) - .023, .010); r = np.sqrt((q[:, 0] / .172) ** 2 + ((q[:, 1] + .085) / .175) ** 2); br = smax((r - 1) * .18, np.abs(q[:, 2] - .112 + .04 * (q[:, 1] + .1) + 1.3 * q[:, 0] ** 2) - .010, .008); br = smax(br, q[:, 1] + .075, .010); br = smax(br, -ell(q, (0, .002, .006), (.160, .168, .20)), .008); return smin(band, br, .012)
def ball(p): return ell(p - H, (0, -.166, .148), (.028, .02, .028))
sh = A(.120, -.075, .070); wr = A(.60, -.150, .085)
IN = dict(le=[(0, -.03), (.12, -.045), (.48, -.075), (.56, -.07)], z=[(0, 0), (.5, .015), (.6, .015)], th=[(0, .030), (.5, .024), (.6, .022)]); ite = scal([(0, .235), (.25, .245), (.50, .215), (.56, .20)], 5, .030, 0, .54)
def wing_in(p): return smin(feather(p, IN['le'], ite, IN['z'], IN['th'], -.06, .53), cone(p, (0, 0, 0), (.48, -.062, .015), .042, .032), .025)
OL = [(-.06, -.005), (.12, -.022), (.34, .055), (.56, .210), (.68, .335)]; OT = scal([(-.06, .285), (.10, .300), (.30, .335), (.50, .385), (.68, .420)], 6, .044, -.04, .68)
def wing_out(p): return smin(feather(p, OL, OT, [(0, 0), (.4, .010), (.7, -.012)], [(0, .024), (.4, .017), (.7, .011)], -.06, .66), cone(p, (0, 0, 0), (.36, .070, .008), .032, .017), .02)
def ypos(p, rows): return np.interp(p[:, 0], *zip(*rows))
def feet(p):
    q = mir(p); d = rod(q, (.070, 0, 0), (.076, .030, -.105), .016, .013)
    for a in (-.42, .0, .42): d = smin(d, rod(q, (.076, .030, -.105), (.076 + np.sin(a) * .085, .030 - np.cos(a) * .085, -.128), .012, .009), .010)
    w = q - A(.076, .010, -.120); a = np.arctan2(w[:, 0], -w[:, 1] + .02); web = smax(smax(np.hypot(w[:, 0], w[:, 1] - .02) - .080, np.abs(a) - .44, .01), np.abs(w[:, 2]+.004) - .006, .006); return smin(d, web, .006)
def plop(p): return smin(ell(p, (0, 0, 0), (.085, .085, .080)), cone(p, (0, 0, .03), (.012, 0, .20), .060, .010), .03)
def curl(p): return tube(p, [(-.05, -.066, .02), (0, -.090, .045), (.055, -.066, .01)], [.012, .016, .010], n=8)
def dollop(p):
    """what it looks like on top of someone's head: a cap of it, with runs down the sides"""
    r = np.hypot(p[:, 0], p[:, 1]); a = np.arctan2(p[:, 1], p[:, 0]); d = ell(p, (0, 0, .02), (.150, .150, .062)); d = smin(d, ell(p, (.02, .01, .075), (.082, .082, .055)), .035); d = smin(d, cone(p, (.02, .01, .09), (.045, .0, .160), .044, .008), .025)
    for t, l, w in ((-1.95, .175, .026), (-1.15, .245, .031), (.1, .150, .026), (1.2, .190, .028), (2.35, .165, .026), (3.0, .220, .029)): d = smin(d, tube(p, [(.105 * np.cos(t), .105 * np.sin(t), .035), (.176 * np.cos(t), .176 * np.sin(t), -.02), (.196 * np.cos(t), .196 * np.sin(t), .03 - l)], [w, w * .85, w * 1.15], n=9), .022)
    return d
def puddle(p):
    a = np.arctan2(p[:, 1], p[:, 0]); r = np.hypot(p[:, 0], p[:, 1]); R0 = .30 + .055 * np.sin(a * 5 + .6) + .045 * np.sin(a * 8 + 2) + .03 * np.sin(a * 3); d = smax((r - R0) * .7, np.abs(p[:, 2]) - .014, .012); d = smin(d, ell(p, (.02, .03, .012), (.12, .11, .040)), .03)
    for t, q, s in ((.5, .44, .045), (2.1, .47, .034), (3.6, .43, .050), (5.1, .46, .036)): d = np.minimum(d, ell(p, (q * np.cos(t), q * np.sin(t), .002), (s, s * .8, .015)))
    return d
C_ = '#fffdf2'; D_ = '#b9c48f'
# name, shape, box, cell, triangles, colour, feel, painted areas, hinge
Q = [('gbody', body, (-.30, -.52, -.30, .30, .66, .32), .0105, 1500, W_, CLOTH, [(lambda p: np.maximum(.045 + .10 * np.abs(p[:, 0]) - p[:, 2], np.maximum(-.13 - p[:, 1], p[:, 1] - .33)), G_, CLOTH), (lambda p: .515 - p[:, 1], K_, CLOTH)], (0, 0, 0)),
 ('ghead', skull, None, .0085, 1100, W_, CLOTH, [], H - A(0, -.09, .07)), ('glid', lid, None, .0060, 420, '#dfe6f2', CLOTH, [], H - A(0, -.09, .07)), ('geye', eye, None, .0060, 420, '#ffffff', GLOW, [(pupil, P_, GLOW), (glint, '#ffffff', GLOW)], H - A(0, -.09, .07)), ('gbeak', beak, None, .0060, 620, Y_, PLASTIC, [(spot, R_, PLASTIC), (smirk, '#c9761c', PLASTIC)], H - A(0, -.09, .07)), ('gvisor', visor, None, .0065, 900, '#ffffff', CLOTH, [], H - A(0, -.09, .07)), ('gknob', ball, None, .005, 160, '#ffffff', PLASTIC, [], H - A(0, -.09, .07)),
 ('gin', wing_in, (-.14, -.18, -.12, .68, .36, .16), .0095, 900, G_, CLOTH, [(lambda p: ypos(p, ite) - .058 - p[:, 1], W_, CLOTH), (lambda p: under(p, IN['le'], ite, IN['z'], -.06, .53), W_, CLOTH)], (0, 0, 0)),
 ('gout', wing_out, (-.14, -.16, -.12, .80, .54, .14), .0085, 1100, G_, CLOTH, [(lambda p: ypos(p, OT) - .050 - p[:, 1], W_, CLOTH), (lambda p: under(p, OL, OT, [(0, 0), (.4, .010), (.7, -.012)], -.06, .66), W_, CLOTH), (lambda p: .37 + .25 * p[:, 1] - p[:, 0] , K_, CLOTH), (lambda p: np.min([ell(p, (x, y, 0), (.030, .030, .3)) for x, y in ((.505, .285), (.590, .345))], 0), W_, CLOTH)], (0, 0, 0)),
 ('gfeet', feet, (-.22, -.12, -.17, .22, .12, .05), .0058, 700, O_, PLASTIC, [], (0, 0, 0)), ('gplop', plop, (-.13, -.13, -.12, .13, .13, .25), .008, 260, C_, WHITE, [(curl, D_, WHITE)], (0, 0, 0)), ('gmess', dollop, (-.26, -.26, -.28, .26, .26, .20), .0080, 900, C_, WHITE, [(lambda p: np.minimum(tube(p, [(-.06, -.10, .06), (.02, -.075, .115), (.09, -.04, .085)], [.010, .015, .010], n=9), tube(p, [(-.09, .06, .06), (-.01, .09, .085), (.08, .08, .05)], [.009, .013, .009], n=9)), D_, WHITE)], (0, 0, 0)), ('gpuddle', puddle, (-.56, -.56, -.05, .56, .56, .08), .012, 700, C_, WHITE, [(lambda p: tube(p, [(-.16, -.02, .02), (-.03, .10, .03), (.12, .04, .03), (.10, -.10, .02)], [.014, .022, .020, .010], n=12), D_, WHITE)], (0, 0, 0))]
def one(q):
    name, fn, bx, h, tris, col, tint, paint, at = q; lo, hi = (A(*bx[:3]), A(*bx[3:])) if bx else (H - .24, H + .24)
    if not bx and name == 'gbeak': lo = lo - A(0, .16, 0)
    if not bx and name == 'gvisor': lo = lo - A(0, .10, 0)
    V, T = mesh(fn, lo, hi, h); v, f = simplify(V, T, tris, 6); nm = grad(fn, v.astype(F), max(.0025, h * .7)); cols = [(col, tint)]; fc = np.zeros(len(f), int)
    for g_, c, t in paint:
        if fc.any():
            vs, ns, fs, gs, cs = [], [], [], [], []; o = 0
            for k in np.unique(fc): a, b, c_, d = refine(v, nm, f[fc == k], g_(v.astype(F)), g_, 2, .0022, 2600); vs.append(a); ns.append(b); fs.append(c_ + o); gs.append(d); cs.append(np.full(len(c_), k)); o += len(a)
            v, nm, f, g, fc = map(np.concatenate, (vs, ns, fs, gs, cs))
        else: v, nm, f, g = refine(v, nm, f, g_(v.astype(F)), g_, 3, .0022, 2600); fc = np.zeros(len(f), int)
        g = np.where(np.abs(g) < 1e-6, 1e-6, g); keep = np.isin((g[f] < 0).sum(1), (0, 3)); f2 = np.r_[fc[keep], np.repeat(fc[~keep], 3)]; v, nm, f, lab = cut(v, nm, f, g); cols.append((c, t)); f2[lab] = len(cols) - 1; fc = f2
    if name == 'gbody':   # nothing hidden inside the head is worth keeping
        cen = v[f].mean(1).astype(F); m = skull(cen) > -.02; f = f[m]; fc = fc[m]
    key = f * len(cols) + fc[:, None]; u, inv = np.unique(key.reshape(-1), return_inverse=True); vi = u // len(cols); ci = u % len(cols); v = v[vi] - A(*at); nm = nm[vi]; f = inv.reshape(-1, 3); ar = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); f = f[ar > 1e-9]
    return name, v, nm, f, np.array([hexc(c[0]) for c in cols])[ci], np.array([c[1] for c in cols], float)[ci]
blob = bytearray(); hd = {}
def put(a):
    while len(blob) % 4: blob.append(0)
    o = len(blob); blob.extend(a.tobytes()); return o
yup = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]]
for q in Q:
    n, v, nm, f, c, t = one(q); hd[n] = dict(n=len(v), t=len(f), p=put(np.round(yup(v) * 8192).astype(np.int16)), q=put(np.round(np.clip(yup(nm), -1, 1) * 127).astype(np.int8)), c=put(np.round(c * 255).astype(np.uint8)), k=put(np.round(t * 255).astype(np.uint8)), f=put(f.astype(np.uint16))); print(n, len(v), len(f))
j = json.dumps(hd, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); b = struct.pack('<I', len(j)) + j + bytes(blob); open('public/pack/gull.bin', 'wb').write(b); print(len(b) // 1024, 'KB,', len(gzip.compress(b, 9)) // 1024, 'KB packed')
