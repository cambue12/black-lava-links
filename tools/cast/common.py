from kit import *
def z_(s, k): return float(s.j(k)[2])
def person(s, SK, legs=True, arms=True, neck=.060, hands=True, nose=True, ears=True, r=(.050, .044, .046, .038), lr=(.074, .058, .058, .050), hr=.0185, st=SKIN, a0=.012, bare=None):
    """head, neck, arms, hands and legs of someone with skin"""
    fl = [f for f, on in ((s.nose_, nose), (s.ears, ears)) if on]
    def hd(p):
        d = s._skull(p)
        for i, f in enumerate(fl): d = smin(d, f(p), .016 if f is s.nose_ else .010)
        return d
    s.facefn = lambda p: ell(s.hp(p), (0, .02, .225), (.215 * s.c.get('hw', 1), .24, .25 * s.c.get('hh', 1)))
    def nr(p):
        d = s.facefn(p)
        for f in fl: d = smin(d, f(p), .03)
        return d
    s.add('head', hd, SK, (*st[:3], .0157), 2100, part=0, nrm=nr); s.add('neck', lambda p: s.neck(p, neck), SK, st, 200, part=0, w='skin')
    if legs: s.add('legs', lambda p: s.legs(p, lr), SK, st, 700, w='legs', part=0)
    if arms: s.add('arms', lambda p: smax(s.arms(p, r), a0 - s.armt(p), .006), SK, st, 500, w='skin', part=0)
    if hands: s.add('hands', (lambda p: s.hands(p, hr)) if bare is None else (lambda p: smax(s.hands(p, hr), .02 - bare * p[:, 0], .004)), SK, st, 1600 if bare is None else 800, h=.0052, w='hands', part=0)
def scalp(s, t=.028, front=.30, side=.12, back=.02, wave=0., n=5, k=.45):
    """a head of hair as one volume: the hairline is high in front and drops behind the ears"""
    def f(p):
        q = s.hp(p); a = np.arctan2(np.abs(q[:, 0]), -q[:, 1]); line = np.interp(a, [0, .75, 1.25, 1.7, 2.4, 3.15], [front, front - .01, side + .09, side, back + .03, back]) + wave * np.cos(a * n * 2)
        return smax(s._skull(p) - t, (line - q[:, 2]) * .9, .018)
    return f
def tufts(s, L, k=.018):
    """clumps: each is (points in head space, radii)"""
    def f(p):
        q = s.hp(p); d = None
        for pts, r in L: e = tube(q, pts, r, n=9); d = e if d is None else smin(d, e, k)
        return d
    return f
def glovepair(s, col, r=.020, cuff=.05, tint=CLOTH, cc=None, part=1):
    s.add('gloves', lambda p: s.hands(p, r, 1.02), col, tint, 1500, h=.0054, w='hands', part=part); L = s.armlen(); s.add('cuffs', lambda p: smax(smax(s.arms(p) - .014, L - cuff - s.armt(p), .006), s.armt(p) - L - .004, .006), cc or col, tint, 260, w='skin', part=part)
def boots(s, col, sole='#3a2a26', top=.23, cuff=None, w=1.05, tint=LEATHER, heel=True):
    x = s.j('foot')[0] + .002; s.shoe(col, sole, w=w, hi=top - .07, lace=None, tint=tint, tris=1200)
    if cuff: s.add('bootcuff', lambda p: torus(mir(p), (x - .002, .018, top), .052 * w, .020), cuff, WHITE, 360, w='legs')
def belt(s, col, z=None, buckle='#ffd34a', gap=.026, **t):
    z = s.J['hips'][2] + .010 if z is None else z; s.add('belt', lambda p: smax(s.torso(p, **t) - gap, np.abs(p[:, 2] - z) - .019, .006), col, LEATHER, 380, w='hips' if False else 'legs')
    if buckle:
        def bf(p): y = -.125; q = p - A(0, 0, z); d = np.maximum(np.abs(q[:, 0]) - .034, np.abs(q[:, 2]) - .026); return np.maximum(np.maximum(d, s.torso(p, **t) - gap - .012), p[:, 1])
        s.add('buckle', bf, buckle, METAL, 160, h=.006, w='legs')
