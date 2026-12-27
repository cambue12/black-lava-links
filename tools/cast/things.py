"""python tools/cast/things.py [name ...]  sculpts everything that is not a golfer and arrived with the missions update: items, course machines, mythic charms, scenery, the gift box -> public/pack/things.bin
Axes as in the kit: +x left, -y towards the viewer, z up. Each piece is saved round its own origin."""
import sys; from kit import *
sm = smin
def bx(p, c, h, r=.02): q = np.abs(p - A(*c)) - (A(*h) - r); return (np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r).astype(F)
def turn(p, d, ax='z'): return rz(p, d) if ax == 'z' else rx(p, d) if ax == 'x' else ry(p, d)
def rz(p, d): a = np.radians(d); c, s = np.cos(a), np.sin(a); return np.c_[p[:, 0] * c + p[:, 1] * s, -p[:, 0] * s + p[:, 1] * c, p[:, 2]].astype(F)
def rx(p, d): a = np.radians(d); c, s = np.cos(a), np.sin(a); return np.c_[p[:, 0], p[:, 1] * c + p[:, 2] * s, -p[:, 1] * s + p[:, 2] * c].astype(F)
def ry(p, d): a = np.radians(d); c, s = np.cos(a), np.sin(a); return np.c_[p[:, 0] * c - p[:, 2] * s, p[:, 1], p[:, 0] * s + p[:, 2] * c].astype(F)
def fan_(p, n): a = np.arctan2(p[:, 1], p[:, 0]); k = 2 * np.pi / n; a2 = (a + k / 2) % k - k / 2; r = np.hypot(p[:, 0], p[:, 1]); return np.c_[r * np.cos(a2), r * np.sin(a2), p[:, 2]].astype(F)
def ring(p, c, R_, r, ax=2): q = p - A(*c); o = [i for i in range(3) if i != ax]; return (np.hypot(np.hypot(q[:, o[0]], q[:, o[1]]) - R_, q[:, ax]) - r).astype(F)
def disc(p, c, R_, h, e=.02, ax=2): q = p - A(*c); o = [i for i in range(3) if i != ax]; return smax(np.hypot(q[:, o[0]], q[:, o[1]]) - R_, np.abs(q[:, ax]) - h, e)
def flame(p, c, s, w=1): q = (p - A(*c)) / s; z = q[:, 2]; b = .34 * w * np.clip(1 - z, 0, 1) ** .7 * np.clip(z + .42, 0, 1) ** .5 * 1.5; return ((np.hypot(q[:, 0] + .10 * np.sin(z * 5), q[:, 1]) - b) * .6 * s).astype(F)
G = GLOW; Pq = PLASTIC; W, K = '#fffdf6', '#1a141c'; un = lambda *a: np.min(a, 0)
# ------------------------------------------------ items
def poi(p): d = smax(ell(p, (0, 0, .02), (.30, .30, .22)), p[:, 2] - .10, .02); return sm(d, ring(p, (0, 0, .095), .272, .020), .012)
poi_g = lambda p: ell(p, (0, 0, .115), (.255, .255, .055)); poi_d = lambda p: un(ell(p, (.02, 0, .17), (.12, .10, .06)), rod(p, (.10, .02, .16), (.24, .05, .44), .022, .030))
def hive(p):
    d = 1e9
    for z, r, h in ((-.20, .17, .065), (-.09, .25, .075), (.04, .275, .080), (.17, .23, .075), (.28, .14, .065)): q = np.abs(np.c_[np.hypot(p[:, 0], p[:, 1]), p[:, 2] - z]); d = sm(d, ell(np.c_[p[:, 0], p[:, 1], p[:, 2] - z], (0, 0, 0), (r, r, h)), .018)
    return sm(d, rod(p, (0, 0, .30), (.03, 0, .44), .030, .022), .02)
def bee(p): return un(ell(p, (0, 0, 0), (.095, .135, .090)), ell(p, (0, -.13, .02), (.068, .062, .066)))
def beew(p): q = mir(p); return ell(rz(ry(q - A(.05, .01, .085), -34), 14), (.085, 0, 0), (.095, .060, .012))
def wheel(p): d = disc(p, (0, 0, 0), .46, .155, .05, 0); d = smax(d, -un(disc(p, (.165, 0, 0), .30, .030, .015, 0), disc(p, (-.165, 0, 0), .30, .030, .015, 0)), .015); return sm(d, disc(p, (0, 0, 0), .115, .175, .02, 0), .012)
def squid(p):
    d = sm(ell(p, (0, .02, .20), (.165, .15, .26)), ell(p, (0, -.02, -.02), (.185, .17, .13)), .06); f = smax(ell(p, (0, .05, .36), (.27, .035, .13)), -p[:, 2] + .28, .03); d = sm(d, f, .04)
    for i in range(6): a = i / 6 * 6.283 + .5; c, s = np.cos(a), np.sin(a); d = sm(d, tube(p, [(.10 * c, .10 * s, -.08), (.16 * c, .16 * s, -.20), (.15 * c + .05 * s, .15 * s - .05 * c, -.31), (.22 * c + .05 * s, .22 * s - .05 * c, -.36)], [.050, .042, .032, .016], n=10), .025)
    return d
sq_e = lambda p: ell(mir(p), (.085, -.150, .02), (.062, .045, .066)); sq_p = lambda p: ell(mir(p), (.075, -.190, .012), (.030, .03, .038))
def gtee(p): r = np.hypot(p[:, 0], p[:, 1]); d = cone(p, (0, 0, -.36), (0, 0, .10), .016, .052); d = sm(d, smax(cone(p, (0, 0, .05), (0, 0, .19), .05, .155), p[:, 2] - .16, .012), .02); return smax(d, -ell(p, (0, 0, .27), (.155, .155, .155)), .01)
gball = lambda p: ell(p, (0, 0, .285), (.150, .150, .150))
def ray(p):
    d = sm(ell(p, (0, .06, .06), (.105, .20, .115)), rod(p, (0, -.10, .06), (0, -.30, .06), .055, .038), .05); d = sm(d, rod(p, (0, .14, .0), (0, .22, -.26), .058, .050), .03); d = un(d, ring(p, (0, -.17, .06), .088, .018, 1), ring(p, (0, -.24, .06), .072, .015, 1)); d = sm(d, rod(p, (0, .05, .15), (0, .09, .28), .022, .018), .02); return un(d, ell(p, (0, .095, .30), (.045, .045, .045)))
rayt = lambda p: ell(p, (0, -.335, .06), (.058, .058, .058))
def vol(p): r = np.hypot(p[:, 0], p[:, 1]); a = np.arctan2(p[:, 1], p[:, 0]); d = (r - (.34 - .55 * np.clip(p[:, 2] + .30, 0, .5) + .018 * np.sin(a * 7))) * .8; d = smax(d, p[:, 2] - .06, .03); return smax(d, -p[:, 2] - .30, .04)
vol_e = lambda p: rod(mir(p), (.055, -.200, -.050), (.135, -.165, .000), .036, .026); vol_m = lambda p: tube(p, [(-.12, -.225, -.150), (-.05, -.265, -.185), (.05, -.265, -.185), (.12, -.225, -.150)], [.022, .040, .040, .022], n=12)
def vflame(p): return un(flame(p, (0, 0, .16), .36, 1.15), flame(p, (.115, .02, .10), .22), flame(p, (-.12, .01, .11), .24)); 
def dimp(p, c, r, d=.008, n=40):
    q = p - A(*c); o = ell(p, c, (r, r, r)); i = np.arange(n) + .5; ph = np.arccos(1 - 2 * i / n); th = np.pi * (1 + 5 ** .5) * i; D = np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)].astype(F); u = q / np.maximum(np.linalg.norm(q, axis=1), 1e-6)[:, None]; m = (u @ D.T).max(1); return (o + d * np.clip((m - .972) / .028, 0, 1)).astype(F)
def bball(p): return sm(dimp(p, (0, 0, 0), .27), disc(p, (0, 0, .255), .075, .055, .015), .012)
fuse = lambda p: tube(p, [(0, 0, .28), (.02, 0, .36), (.09, 0, .41), (.15, 0, .39)], [.018, .018, .016, .016], n=12); spark = lambda p: un(*[rod(p, (.16, 0, .385), (.16 + .11 * np.cos(a), .04 * np.sin(a * 3), .385 + .11 * np.sin(a)), .022, .004) for a in np.arange(8) * .785])
# ------------------------------------------------ on the course
def poipud(p): a = np.arctan2(p[:, 1], p[:, 0]); r = np.hypot(p[:, 0], p[:, 1]); R0 = 1.42 + .14 * np.sin(a * 5 + .6) + .11 * np.sin(a * 8 + 2) + .09 * np.sin(a * 3); d = smax((r - R0) * .7, np.abs(p[:, 2]) - .045, .04); return sm(d, un(ell(p, (.3, .2, .03), (.42, .36, .10)), ell(p, (-.5, -.35, .02), (.32, .28, .085)), ell(p, (-.2, .7, .02), (.26, .22, .07)), ell(p, (.6, -.6, .02), (.22, .24, .07))), .08)
def post(p): d = disc(p, (0, 0, .10), .54, .10, .05); d = sm(d, rod(p, (0, 0, .1), (0, 0, .95), .30, .26), .10); return sm(d, smax(ell(p, (0, 0, .98), (.50, .50, .26)), -p[:, 2] + .92, .05), .06)
bump_r = lambda p: ring(p, (0, 0, .56), .40, .165); post_t = lambda p: disc(p, (0, 0, 1.24), .20, .10, .03)
def blower(p): d = smax(np.abs(np.hypot(p[:, 0], p[:, 2] - 1.02) - .82) - .10, np.abs(p[:, 1]) - .34, .05); d = un(d, disc(p, (0, .16, 1.02), .20, .16, .04, 1)); 
def blower(p):
    d = smax(np.abs(np.hypot(p[:, 0], p[:, 2] - 1.02) - .82) - .10, np.abs(p[:, 1]) - .34, .05); q = fan_(np.c_[p[:, 0], p[:, 2] - 1.02, p[:, 1]], 3); d = sm(d, rod(q, (.1, 0, .27), (.80, 0, .27), .045, .045), .04); d = sm(d, disc(p, (0, .26, 1.02), .20, .10, .04, 1), .03); return sm(d, sm(bx(p, (0, 0, .12), (.62, .40, .12), .05), rod(mir(p), (.34, 0, .16), (.40, 0, .42), .10, .10), .06), .05)
def blades(p): q = fan_(np.c_[p[:, 0], p[:, 2], p[:, 1]], 5); d = ell(rx(q, 32), (.40, 0, 0), (.33, .19, .030)); return sm(d, ell(p, (0, 0, 0), (.17, .15, .17)), .04)
def fist(p):
    d = bx(p, (0, .05, .78), (.92, .72, .62), .26)
    for i in range(4): x = -.69 + i * .46; d = sm(d, tube(p, [(x, -.60, 1.18), (x, -.92, .86), (x, -.88, .40), (x, -.50, .20)], [.25, .26, .25, .22], n=12), .035)
    d = sm(d, tube(p, [(-.92, .10, .70), (-.98, -.50, .52), (-.55, -1.02, .36), (-.12, -1.08, .34)], [.24, .24, .22, .20], n=14), .04); d = sm(d, rod(p, (0, .10, 1.2), (0, .10, 3.9), .52, .86), .12); d = sm(d, ring(p, (0, .10, 1.62), .60, .13), .04); return smax(d, (p[:, 2] - 3.7 - .28 * np.sin(p[:, 0] * 5 + 1) - .22 * np.cos(p[:, 1] * 6)), .03)
def crack(p): return un(tube(p, [(-.5, -.9, 1.05), (-.32, -1.1, .80), (-.42, -1.12, .60)], [.03, .045, .02], n=8), tube(p, [(.62, -1.1, .95), (.50, -1.15, .70), (.66, -1.1, .5)], [.02, .045, .03], n=8), tube(p, [(.10, -.48, 2.0), (-.14, -.58, 2.45), (.16, -.64, 2.9), (-.04, -.70, 3.3)], [.03, .055, .05, .02], n=12))
def spire(h, w, s): 
    def f(p): z = np.clip(p[:, 2] / h, 0, 1); a = np.arctan2(p[:, 1] - .3 * z * s, p[:, 0] - .5 * z * z * s); r = np.hypot(p[:, 0] - .5 * z * z * s, p[:, 1] - .3 * z * s); fa = np.cos((a + z * .8 * s) % (np.pi / 3) - np.pi / 6); d = (r * fa - w * (1 - z) ** .8 * (1 + .12 * np.sin(z * 17 + s))) * .7; d = smax(d, p[:, 2] - h, .05); d = smax(d, -p[:, 2] - .4, .05); q = p - A(w * .9 * s, .2, 0); z2 = np.clip(q[:, 2] / (h * .5), 0, 1); r2 = np.hypot(q[:, 0] - .25 * z2 * s, q[:, 1]); return sm(d, smax((r2 - w * .55 * (1 - z2) ** .8) * .7, -q[:, 2] - .4, .05), .06)
    return f
def snag(h, s):
    def f(p):
        d = tube(p, [(0, 0, -.3), (.05 * s, 0, h * .35), (-.12 * s, .06, h * .7), (.10 * s, 0, h)], [.24, .17, .11, .03], n=16)
        for z, a, l in ((.38, .6, 1.2), (.52, 2.6, 1.35), (.66, 4.4, 1.0), (.78, 1.4, .75), (.60, 5.6, .9)): c, q = np.cos(a * s), np.sin(a * s); d = sm(d, tube(p, [(0, 0, h * z), (c * l * .45, q * l * .45, h * z + .22), (c * l, q * l, h * z + .75)], [.085, .060, .014], n=10), .05)
        return d
    return f
def stack(h, w, s): return lambda p: (smax(np.hypot(p[:, 0], p[:, 1]) * np.cos((np.arctan2(p[:, 1], p[:, 0]) + .3 * np.round(p[:, 2] * 1.1)) % (np.pi / 2.5) - np.pi / 5) - w * (1 + .16 * np.sin(np.round(p[:, 2] * 1.1) * 2.3 + s)) * (1 - .35 * np.clip(p[:, 2] / h, 0, 1)), np.maximum(p[:, 2] - h, -p[:, 2] - .4), .06) * .8).astype(F)
def lamp(p): d = sm(disc(p, (0, 0, .25), 1.0, .3, .06), smax((np.hypot(p[:, 0], p[:, 1]) - (.86 - .075 * p[:, 2])) * .97, np.maximum(p[:, 2] - 5.6, -p[:, 2]), .05), .08); d = sm(d, disc(p, (0, 0, 5.7), .74, .12, .05), .03); d = un(d, disc(p, (0, 0, 7.05), .56, .09, .04), smax((np.hypot(p[:, 0], p[:, 1]) - .60 * np.clip((7.9 - p[:, 2]) / .85, 0, 1)) * .75, -p[:, 2] + 7.05, .03)); return un(d, rod(fan_(p, 6), (.50, 0, 5.7), (.50, 0, 7.0), .045, .045))
lampg = lambda p: disc(p, (0, 0, 6.35), .40, .60, .05); stripes = lambda p: np.abs((p[:, 2] + np.arctan2(p[:, 1], p[:, 0]) * .30) % 1.88 - .94) - .47
# ------------------------------------------------ the gift box
def boxb(p): d = bx(p, (0, 0, .36), (.50, .50, .36), .06); return smax(d, -bx(p, (0, 0, .46), (.435, .435, .36), .04), .012)
def boxl(p): d = bx(p, (0, 0, .10), (.555, .555, .11), .05); return smax(d, -bx(p, (0, 0, -.02), (.515, .515, .07), .02), .012)
rib = lambda p: np.abs(p[:, 0]) - .095; rib2 = lambda p: np.abs(p[:, 1]) - .095
def bow(p):
    q = mir(p); d = smax(np.abs(ell(ry(q - A(.23, 0, .36), -24), (0, 0, 0), (.22, .105, .125))) - .026, np.abs(q[:, 1]) - .10, .02); d = sm(d, ell(p, (0, 0, .30), (.095, .105, .080)), .02); return un(d, smax(tube(np.c_[q[:, 0], q[:, 1] * .35, q[:, 2]], [(.02, -.02, .28), (.20, -.07, .235), (.42, -.12, .245)], [.030, .032, .030], n=10), np.abs(p[:, 1] + .12) - .10, .01))
# ------------------------------------------------ mythic charms, a hand's breadth tall
def heart(p): q = mir(p); return sm(ell(ry(q - A(.085, 0, .055), 26), (0, 0, 0), (.115, .085, .145)), ell(p, (0, 0, -.10), (.070, .070, .10)), .05)
horn = lambda p: tube(mir(p), [(.11, 0, .16), (.19, 0, .23), (.20, 0, .32)], [.036, .028, .006], n=10); wingh = lambda p: smax(un(*[rod(mir(p), (.14, .03, .02), (.32, .05, z), .030, .010) for z in (.13, .04, -.05)]), np.abs(p[:, 1] - .04) - .02, .01); heye = lambda p: rod(mir(p), (.035, -.080, .045), (.080, -.075, .075), .020, .015)
def comet(p): return un(tube(p, [(-.02, 0, .02), (.12, 0, .16), (.26, 0, .30)], [.10, .065, .008], n=12), tube(p, [(-.06, 0, .06), (.02, 0, .20), (.10, 0, .31)], [.07, .042, .006], n=10), tube(p, [(.03, 0, -.03), (.16, 0, .05), (.29, 0, .13)], [.07, .042, .006], n=10))
cball = lambda p: dimp(p, (-.075, 0, -.075), .125, .006, 34)
def inf_(p): t = np.linspace(0, 2 * np.pi, 49); return tube(p, [(.225 * np.cos(a) / (1 + np.sin(a) ** 2), .035 * np.sin(a), .40 * np.sin(a) * np.cos(a) / (1 + np.sin(a) ** 2)) for a in t], [.040] * 49, n=72)
def crn(p): a = np.arctan2(p[:, 1], p[:, 0]); r = np.hypot(p[:, 0], p[:, 1]); top = .02 + .15 * np.abs(((a / (2 * np.pi) * 5) % 1) - .5) * 2; d = smax(np.abs(r - .175 - .10 * np.clip(p[:, 2], 0, 1)) - .020, np.maximum(p[:, 2] - top, -p[:, 2] - .13), .012); d = sm(d, ring(p, (0, 0, -.115), .172, .030), .01); return un(d, *[ell(p, (.196 * np.cos(q), .196 * np.sin(q), .190), (.026, .026, .026)) for q in np.arange(5) * 1.2566])
def bolt_(p): P2 = [(.03, .33), (-.075, .11), (-.005, .11), (-.05, -.06), (.085, .16), (.015, .16), (.075, .33)]; q = np.c_[p[:, 0], p[:, 2]]; d = np.full(len(q), 1e9); s = np.ones(len(q));
def bolt_(p):
    P2 = [(.03, .33), (-.075, .11), (-.005, .11), (-.05, -.06), (.085, .16), (.015, .16), (.075, .33)]; q = np.c_[p[:, 0], p[:, 2]]; d = np.full(len(q), 1e9); s = np.ones(len(q)); n = len(P2)
    for i in range(n):
        a, b = np.array(P2[i]), np.array(P2[i - 1]); e = b - a; w = q - a; t = np.clip((w @ e) / (e @ e), 0, 1); d = np.minimum(d, ((w - t[:, None] * e) ** 2).sum(1)); c1 = q[:, 1] >= a[1]; c2 = q[:, 1] < b[1]; c3 = e[0] * w[:, 1] > e[1] * w[:, 0]; f = (c1 & c2 & c3) | (~c1 & ~c2 & ~c3); s = np.where(f, -s, s)
    return smax((s * np.sqrt(d)).astype(F), np.abs(p[:, 1]) - .028, .01)
def valve(p, d, s):
    q = rx(p - A(0, .15, -.06), d) + A(0, .15, 0); a = np.arctan2(q[:, 0], .22 - q[:, 1]); r = np.hypot(q[:, 0], (q[:, 1]) * 1.05); return smax(np.abs(ell(q, (0, 0, 0), (.25, .24, .11))) - .017 - .010 * np.cos(a * 13) * np.clip(r / .2, 0, 1), s * q[:, 2], .01).astype(F)
shellc = lambda p: un(valve(p, 0, 1), valve(p, -72, -1)); pearl = lambda p: ell(p, (0, -.03, .02), (.105, .105, .105))
def hand(p):
    d = bx(p, (0, 0, -.06), (.115, .055, .115), .05)
    for i, (l, dx) in enumerate(((.15, -.02), (.20, -.005), (.185, .01), (.13, .03))): x = -.085 + i * .057; d = sm(d, rod(p, (x, 0, .03), (x + dx, -.01, .05 + l), .032, .027), .010)
    d = sm(d, tube(p, [(.10, -.01, -.08), (.17, -.02, -.01), (.20, -.03, .07)], [.040, .036, .028], n=8), .015); return sm(d, disc(p, (0, 0, -.20), .100, .045, .02), .015)
twk = lambda p: un(*[rod(p, (.13, -.06, .27), (.13 + .10 * np.cos(a) * (1 if i % 2 == 0 else .45), -.06, .27 + .10 * np.sin(a) * (1 if i % 2 == 0 else .45)), .020, .003) for i, a in enumerate(np.arange(8) * .7854)])
# name: [(shape, colour, feel, painted areas)], box, cell, triangles
B = {
 'poi': ([(poi, '#b9713a', CLOTH, []), (poi_g, '#b48ad8', Pq, []), (poi_d, '#c9a3e8', Pq, [(lambda p: .20 - p[:, 2], '#e8b878', CLOTH)])], .36, .009, 700), 'bees': ([(hive, '#f5b52e', CLOTH, [(lambda p: ell(p, (0, -.27, -.02), (.085, .10, .080)), '#3a2214', CLOTH), (lambda p: .30 - p[:, 2], '#8a5a2a', CLOTH)]), (lambda p: bee(p - A(.20, -.22, .16)) if False else bee((p - A(.17, -.25, .15)) * 1.25) / 1.25, '#ffd21f', Pq, [(lambda p: np.abs(((p[:, 1] + .25) * 1.25 - .035) % .10 - .05) - .024, K, Pq)]), (lambda p: beew((p - A(.17, -.25, .15)) * 1.25) / 1.25, '#e4f6ff', G, [])], .48, .010, 900),
 'roller': ([(wheel, '#8f8a96', CLOTH, [(lambda p: np.maximum(np.abs(np.hypot(p[:, 1], p[:, 2]) - .205) - .045, .11 - np.abs(p[:, 0])), '#ff8a2f', G), (lambda p: disc(p, (0, 0, 0), .06, .5, .01, 0), '#ff8a2f', G)])], .50, .011, 1100), 'ink': ([(squid, '#7a4fe0', Pq, [(sq_e, W, G), (sq_p, K, G), (lambda p: un(ell(p, (.05, -.12, .30), (.05, .1, .05)), ell(p, (-.07, -.12, .20), (.035, .1, .035)), ell(p, (.09, -.1, .18), (.025, .1, .025))), '#a884ff', Pq)])], .46, .011, 1300),
 'tee': ([(gtee, '#ffc61f', METAL, []), (lambda p: dimp(p, (0, 0, .285), .150, .006, 34), W, WHITE, [])], .46, .009, 900), 'tiny': ([(ray, '#ff5c97', Pq, [(lambda p: un(ring(p, (0, -.17, .06), .088, .022, 1), ring(p, (0, -.24, .06), .072, .019, 1), ell(p, (0, .095, .30), (.05, .05, .05))), '#ffd21f', Pq), (lambda p: np.maximum(p[:, 2] + .035, .10 - p[:, 1]), '#3a4468', CLOTH), (lambda p: ell(mir(p), (.10, .06, .08), (.05, .075, .05)), '#48e4ff', G)]), (rayt, '#8ff6ff', G, [])], .42, .0095, 1100),
 'fury': ([(vol, '#4a3a46', CLOTH, [(vol_e, '#ffe14a', G), (vol_m, '#ff7a1f', G), (lambda p:   .045 - p[:, 2] + .03 * np.sin(np.arctan2(p[:, 1], p[:, 0]) * 6), '#ff6a1f', G)]), (vflame, '#ff5a1f', G, [(lambda p: un(flame(p, (0, 0, .11), .25, 1.7), flame(p, (.115, .02, .07), .14, 1.8), flame(p, (-.12, .01, .07), .15, 1.8)), '#ffd93a', G)])], .56, .011, 900), 'bomb': ([(bball, W, WHITE, [(lambda p: .205 - p[:, 2] + 0 * p[:, 0], '#3a3a4a', CLOTH), (lambda p: rod(mir(p), (.055, -.25, .055), (.125, -.22, .02), .030, .024), K, G), (lambda p: tube(p, [(-.08, -.25, -.09), (0, -.27, -.115), (.08, -.25, -.09)], [.012, .018, .012], n=8), K, G)]), (fuse, '#c98a4a', CLOTH, []), (spark, '#ffb52a', G, [])], .52, .0085, 1200),
 'poipud': ([(poipud, '#a679d0', Pq, [(lambda p: un(ell(p, (.22, .10, .1), (.20, .15, .2)), ell(p, (-.55, -.42, .1), (.14, .10, .2)), ell(p, (.62, -.66, .1), (.09, .08, .2))), '#cba6ee', G)])], (1.9, 1.9, .2), .034, 1500), 'bee': ([(bee, '#ffd21f', Pq, [(lambda p: np.abs((p[:, 1] - .035) % .10 - .05) - .024, K, Pq), (lambda p: ell(mir(p), (.036, -.185, .038), (.022, .03, .026)), K, G)]), (beew, '#e4f6ff', G, [])], .27, .0075, 420),
 'bumper': ([(post, '#fff6e4', CLOTH, [(lambda p: p[:, 2] - .20, '#3a4468', CLOTH), (lambda p: np.maximum(.90 - p[:, 2], np.full(len(p), -1.0)), '#ff4a5c', Pq)]), (bump_r, '#ff4a5c', Pq, [(lambda p: np.abs((np.arctan2(p[:, 1], p[:, 0]) / 6.2832 * 8) % 1 - .5) - .25, W, Pq)]), (post_t, '#ffd21f', G, [])], (.7, .7, 1.45), .022, 1100), 'fan': ([(blower, '#ff9a2f', Pq, [(lambda p: np.abs(np.hypot(p[:, 0], p[:, 2] - 1.02) - .82) * 0 + np.maximum(np.abs(p[:, 1] + .30) - .06, .7 - np.hypot(p[:, 0], p[:, 2] - 1.02)), W, Pq), (lambda p: p[:, 2] - .17, '#3a4468', CLOTH)])], (1.05, .55, 2.05), .026, 1500), 'fanb': ([(blades, '#e8f0fa', METAL, [(lambda p: ell(p, (0, 0, 0), (.185, .3, .185)), '#ff4a5c', Pq)])], .80, .020, 800),
 'crush': ([(fist, '#7d7888', CLOTH, [(crack, '#ff7a1f', G)])], (1.4, 1.5, 4.4), .046, 2400), 'spire0': ([(spire(4.6, .85, 1), '#3a2a34', CLOTH, [])], (1.9, 1.6, 4.9), .11, 420), 'spire1': ([(spire(3.2, .70, -1), '#33242e', CLOTH, [])], (1.8, 1.5, 3.5), .095, 380), 'spire2': ([(spire(6.2, 1.0, .7), '#2e2029', CLOTH, [])], (2.1, 1.8, 6.5), .13, 440),
 'snag0': ([(snag(4.4, 1), '#5a5668', CLOTH, [])], (1.7, 1.7, 5.4), .040, 900), 'snag1': ([(snag(3.6, -1), '#4e4a5c', CLOTH, [])], (1.7, 1.7, 4.7), .038, 900), 'snag2': ([(snag(5.2, .7), '#565064', CLOTH, [])], (1.7, 1.7, 6.2), .044, 900), 'stack0': ([(stack(.9, .55, 0), '#4a5068', CLOTH, [])], (.9, .9, 1.3), .034, 300), 'stack1': ([(stack(1.3, .45, 2), '#434960', CLOTH, [])], (.8, .8, 1.6), .036, 300), 'stack2': ([(stack(.6, .7, 4), '#50566e', CLOTH, [])], (1.1, 1.1, 1.), .034, 260),
 'lamp': ([(lamp, W, CLOTH, [(stripes, '#d8404a', CLOTH), (lambda p: 5.55 - p[:, 2], '#3a4468', CLOTH)]), (lampg, '#fff2a0', G, [])], (1.2, 1.2, 8.1), .080, 1500),
 'boxb': ([(boxb, '#ffffff', CLOTH, [(rib, '#ffd21f', Pq), (rib2, '#ffd21f', Pq)])], (.62, .62, .85), .016, 1200), 'boxl': ([(boxl, '#ffffff', CLOTH, [(rib, '#ffd21f', Pq), (rib2, '#ffd21f', Pq)]), (bow, '#ffd21f', Pq, [])], (.62, .62, .62), .014, 1500),
 'c31': ([(heart, '#ff3a3a', Pq, [(heye, '#ffe14a', G)]), (horn, '#ffd21f', METAL, []), (wingh, '#b01f3a', CLOTH, [])], .36, .0085, 520), 'c32': ([(comet, '#ff8a2f', G, [(lambda p: un(ell(p, (.02, -.03, .04), (.11, .2, .09))), '#ffe14a', G)]), (cball, W, WHITE, [])], .36, .0085, 520), 'c33': ([(inf_, '#48f0d8', G, [(lambda p: np.abs((p[:, 0] * 2.6 + p[:, 2]) % .16 - .08) - .034, '#ffffff', G)])], .32, .0085, 700), 'c34': ([(crn, '#7a5cff', METAL, []), (bolt_, '#fff27a', G, [])], .37, .0085, 620), 'c35': ([(shellc, '#7fd8e8', Pq, []), (pearl, '#fff4fb', METAL, [])], .32, .0085, 620), 'c36': ([(hand, '#ffc61f', METAL, []), (twk, '#fffbe0', G, [])], .38, .0085, 620),
}
def one(name):
    parts, bxs, h, tris = B[name]; hi = A(*(bxs if isinstance(bxs, tuple) else (bxs,) * 3)); lo = -hi
    if isinstance(bxs, tuple): lo = A(-hi[0], -hi[1], -.5 if hi[2] > 1 else -.2)
    O = [[], [], [], [], []]; n0 = 0
    for fn, col, tint, paint in parts:
        V, T = mesh(fn, lo, hi, h); v, f = simplify(V, T, tris, 6); nm = grad(fn, v.astype(F), max(.0025, h * .7)); cols = [(col, tint)]; fc = np.zeros(len(f), int); tol = max(.0022, h * .25)
        for g_, c, t in paint:
            g = g_(v.astype(F)).astype(F)
            if not ((g < 0).any() and (g > 0).any()):
                if (g < 0).all(): cols.append((c, t)); fc[:] = len(cols) - 1
                continue
            if fc.any():
                vs, ns, fs, gs, cs = [], [], [], [], []; o = 0
                for k in np.unique(fc): a, b, c_, d = refine(v, nm, f[fc == k], g, g_, 2, tol, 2600); vs.append(a); ns.append(b); fs.append(c_ + o); gs.append(d); cs.append(np.full(len(c_), k)); o += len(a)
                v, nm, f, g, fc = map(np.concatenate, (vs, ns, fs, gs, cs))
            else: v, nm, f, g = refine(v, nm, f, g, g_, 3, tol, 2600); fc = np.zeros(len(f), int)
            g = np.where(np.abs(g) < 1e-6, 1e-6, g); keep = np.isin((g[f] < 0).sum(1), (0, 3)); f2 = np.r_[fc[keep], np.repeat(fc[~keep], 3)]; v, nm, f, lab = cut(v, nm, f, g); cols.append((c, t)); f2[lab] = len(cols) - 1; fc = f2
        key = f * len(cols) + fc[:, None]; u, inv = np.unique(key.reshape(-1), return_inverse=True); vi = u // len(cols); ci = u % len(cols); v = v[vi]; nm = nm[vi]; f = inv.reshape(-1, 3); ar = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); f = f[ar > 1e-9]
        O[0].append(v); O[1].append(nm); O[2].append(f + n0); O[3].append(np.array([hexc(c[0]) for c in cols])[ci]); O[4].append(np.array([c[1] for c in cols], float)[ci]); n0 += len(v)
    return [np.concatenate(o) for o in O]
if __name__ == '__main__':
    from multiprocessing import Pool; import pickle, os; os.makedirs('build/things', exist_ok=True); L = sys.argv[1:] or list(B)
    def job(n):
        try: r = one(n); pickle.dump(r, open(f'build/things/{n}.pkl', 'wb')); return f'{n} {len(r[0])} {len(r[2])}'
        except Exception as e: import traceback; return f'{n} FAILED {traceback.format_exc()[-400:]}'
    with Pool(2) as P:
        for s in P.imap_unordered(job, L): print(s, flush=True)
    blob = bytearray(); hd = {}; yup = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]]
    def put(a):
        while len(blob) % 4: blob.append(0)
        o = len(blob); blob.extend(a.tobytes()); return o
    for n in B:
        q = f'build/things/{n}.pkl'
        if not os.path.exists(q): print('missing', n); continue
        v, nm, f, c, t = pickle.load(open(q, 'rb')); s = 8192 if np.abs(v).max() < 3.9 else 3600; hd[n] = dict(n=len(v), t=len(f), s=s, p=put(np.round(yup(v) * s).astype(np.int16)), q=put(np.round(np.clip(yup(nm), -1, 1) * 127).astype(np.int8)), c=put(np.round(c * 255).astype(np.uint8)), k=put(np.round(t * 255).astype(np.uint8)), f=put(f.astype(np.uint16)))
    j = json.dumps(hd, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); b = struct.pack('<I', len(j)) + j + bytes(blob); open('public/pack/things.bin', 'wb').write(b); print(len(b) // 1024, 'KB,', len(gzip.compress(b, 9)) // 1024, 'KB packed')
