import { CLUBS, PUTTER } from './clubs'; import { atan2, clamp, cos, hash, hyp, lerp, PI, sin } from './dmath'; import { Field, S, YD } from './field';
export const DT = 1 / 120, R = .035, CUP = .094, G = 9.8;
export interface Ball { x: number; y: number; z: number; vx: number; vy: number; vz: number; back: number; side: number; st: 0 | 1 | 2 | 3; t: number; hops: number; lip: number; ret: number; seed: number; lx: number; lz: number; apex: number; mg?: number; cd?: number; /** goes off where it lands: how wide, in metres */ bm?: number; /** struck with the secret club: where from, which way, and whether it runs along the ground */ ac?: [number, number, number, number] | null; }  // st 0 rest, 1 fly, 2 roll, 3 holed
export const newBall = (x: number, y: number, z: number): Ball => ({ x, y, z, vx: 0, vy: 0, vz: 0, back: 0, side: 0, st: 0, t: 0, hops: 0, lip: 0, ret: 1, seed: 1, lx: x, lz: z, apex: 0 });
export interface Wind { x: number; z: number; }
export interface Shot { club: number; aim: number; power: number; acc: number; back: number; side: number; }     // aim: radians, 0 = -z; acc: timing error -1..1; back, side: -1..1
const KD = .0032;
const LIFT = (loft: number) => lerp(.135, .03, clamp((loft - 12) / 34, 0, 1));
export const LIE: Record<number, number> = { [S.TEE]: 1, [S.FAIR]: 1, [S.CUT]: .95, [S.ROUGH]: .8, [S.GREEN]: 1, [S.SAND]: .75, [S.PATH]: 1, [S.LAVA]: .6, [S.WATER]: .6, [S.OOB]: .8, [S.ICE]: .95, [S.CLOUD]: .88 };
/** how this world, and this hole's twist, bend the rules */
export interface Mod { tau: number; cup: number; rest: number; wind: number; run: number; grav: number; /** charms only: pull of the cup in metres, grip on ice, easier sand */ mg?: number; ice?: number; sand?: number; /** turn towards the flag in the air, degrees a second */ home?: number; }
/** what charms take off a bad lie or an overswing, 0 to 1 */
export interface Ease { rough: number; sand: number; over: number; snap: number; rocket?: number; }
export const PLAIN: Mod = { tau: 1, cup: 1, rest: 1, wind: 1, run: 1, grav: 1 };
const ROLL = [2.8, 3, 4.6, 8, .92, 16, 1.2, 9, 20, 8, .75, 2.4], REST = [.34, .36, .30, .16, .34, .05, .52, .55, 0, .2, .30, .80], GRIP = [.72, .74, .62, .42, .74, .2, .85, .8, 0, .4, .93, .86];
/** one air step; returns nothing, mutates b */
function air(b: Ball, w: Wind | null, ground: number, D = DT) {
  const k = w ? (.45 + .55 * clamp((b.y - ground) / 10, 0, 1)) * 1.7 : 0, rx = b.vx - (w ? w.x * k : 0), rz = b.vz - (w ? w.z * k : 0), sp = Math.sqrt(rx * rx + b.vy * b.vy + rz * rz), hv = hyp(rx, rz); const d = KD * sp;
  const li = b.back * hv; const ux = hv > .1 ? rx / hv : 0, uz = hv > .1 ? rz / hv : 0; const sl = sp > .1 ? b.vy / sp : 0;           // lift acts at right angles to the flight
  const cs = b.side * hv * .085; b.vx += (-d * rx - ux * li * sl - uz * cs) * D; b.vz += (-d * rz - uz * li * sl + ux * cs) * D; b.vy += (-G - d * b.vy + li * hv / (sp + .01)) * D; b.x += b.vx * D; b.y += b.vy * D; b.z += b.vz * D; b.t += D;
}
// ---- calibration: launch speed for a wanted carry, on flat ground in calm air ----
function carryOf(v: number, loft: number) { const b = newBall(0, 0, 0), a = loft * PI / 180; b.vy = v * sin(a); b.vz = -v * cos(a); b.back = LIFT(loft); for (let i = 0; i < 1500; i++) { const pz = b.z, py = b.y; air(b, null, 0); if (b.y <= 0) { const t = py / (py - b.y); return { c: -(pz + (b.z - pz) * t), t: b.t, b }; } } return { c: 999, t: 99, b }; }
const P_STEPS = 23; const SPEED: number[][] = []; export const AIR: number[] = []; const RET: number[] = [];
for (let i = 0; i < PUTTER; i++) { const c = CLUBS[i], row: number[] = [0]; for (let p = 1; p < P_STEPS; p++) { const want = c.carry * YD * p * .05; let lo = 0, hi = 90; for (let k = 0; k < 30; k++) { const m = (lo + hi) / 2; if (carryOf(m, c.loft).c < want) lo = m; else hi = m; } row.push((lo + hi) / 2); } SPEED.push(row); AIR.push(carryOf(row[20], c.loft).t); }
export function speedFor(club: number, p: number) { const u = clamp(p, 0, 1.1) * 20, i = Math.min(P_STEPS - 2, Math.floor(u)); return lerp(SPEED[club][i], SPEED[club][i + 1], u - i); }
const FLAT = { height: () => 0, slope: () => ({ x: 0, z: 0 }), surf: () => S.FAIR, inside: () => true, tricks: [] } as unknown as Field;
function rollOf(i: number, ret: number) { const b = newBall(0, 0, 0); launch(b, { club: i, aim: 0, power: 1, acc: 0, back: 0, side: 0 }, S.FAIR, 1, 1); b.ret = ret; let c = 0; for (let k = 0; k < 4000 && b.st; k++) { step(b, FLAT, null, null); if (!c && b.hops) c = b.lz; } return (-b.z + c) / YD; }
/** putter: full power distance steps, chosen from the distance to the hole */
export const PUTT = [4, 9, 20]; export const puttRange = (m: number) => m < 3.1 ? PUTT[0] : m < 7.2 ? PUTT[1] : PUTT[2];
export function launch(b: Ball, s: Shot, lie: S, seed: number, range = PUTT[2], greenside = false, z?: Ease) {
  const c = CLUBS[s.club]; b.ac = null; b.lx = b.x; b.lz = b.z; b.t = 0; b.hops = 0; b.lip = 0; b.seed = seed; b.apex = b.y; if (z?.snap) s = { ...s, acc: s.acc * (1 - z.snap) }; let aim = s.aim, p = clamp(s.power, .02, 1.1);
  if (s.club === PUTTER) { const d = p * range * (lie === S.GREEN ? 1 : lie === S.SAND ? .3 : .55); const v = Math.sqrt(2 * ROLL[S.GREEN] * d); aim += s.acc * .06; b.vx = sin(aim) * v; b.vz = -cos(aim) * v; b.vy = 0; b.back = b.side = 0; b.st = 2; b.ret = 1; return; }
  let f = LIE[lie] * (lie === S.SAND && greenside ? .55 / .75 : 1); if ((lie === S.ROUGH || lie === S.SAND) && (c.kind === 'wood' || c.kind === 'driver')) f *= .85; if (c.id === 'sw' && lie === S.SAND) f = Math.max(f, .75);
  if (z) { if (lie === S.ROUGH) f += (1 - f) * z.rough; if (lie === S.SAND) f += (1 - f) * z.sand; }
  const over = Math.max(0, p - 1), wild = over * (1 - (z?.over ?? 0)); aim += s.acc * .035 + wild * (hash(seed, 3, 1) - .5) * .5; const v = speedFor(s.club, p * f * (1 - Math.abs(s.acc) * .10)) * (z?.rocket ? Math.pow(1 + z.rocket, .52) : 1), a = (c.loft + s.back * 3) * PI / 180; b.vx = sin(aim) * cos(a) * v; b.vz = -cos(aim) * cos(a) * v; b.vy = sin(a) * v; b.back = LIFT(c.loft) * (1 + s.back * .22); b.side = clamp(s.side + s.acc * .75 + wild * 6 * (hash(seed, 5, 1) - .5), -1.6, 1.6); b.y += R; b.st = 1; b.ret = (RET[s.club] ?? 1) * (1 - s.back * .55);
}
export interface Hit { k: 'bounce' | 'sand' | 'splash' | 'lava' | 'pin' | 'cup' | 'lip' | 'rest' | 'pad' | 'vent' | 'gong' | 'tree'; s?: S; v?: number; }
/** The secret club's ball. It leaves the way it was struck, bends round to the flag, lands just short, skips once and drops. Nothing can touch it, and where it is depends only on how long ago it was hit, so every screen draws the same flight */
const HOP = .36, TRICKLE = .26;
export const aceTime = (ac: [number, number, number, number], f: Field) => { const d = hyp(f.pin.x - ac[0], f.pin.z - ac[1]); return ac[3] ? .75 + d * .11 : 1.3 + d / 75 + HOP + TRICKLE; };
export function aceAt(ac: [number, number, number, number], f: Field, t: number): { x: number; y: number; z: number; leg: number } {
  const [x0, z0, a, run] = ac, p = f.pin, d = hyp(p.x - x0, p.z - z0), T = aceTime(ac, f), k = d * (run ? .3 : .5), cx = x0 + sin(a) * k, cz = z0 - cos(a) * k, q = (u: number, X: number, Z: number) => ({ x: (1 - u) * (1 - u) * x0 + 2 * u * (1 - u) * cx + u * u * X, z: (1 - u) * (1 - u) * z0 + 2 * u * (1 - u) * cz + u * u * Z });
  if (run) { const u = clamp(t / T, 0, 1), e = 1 - (1 - u) * (1 - u) * .8 - (1 - u) * .2, o = q(e, p.x, p.z); return { ...o, y: f.height(o.x, o.z) + R, leg: 0 }; }
  const l = hyp(p.x - cx, p.z - cz) || 1, ux = (p.x - cx) / l, uz = (p.z - cz) / l, s = Math.min(2.6, d * .35), m = s * .3, X = p.x - ux * s, Z = p.z - uz * s, T1 = T - HOP - TRICKLE;
  if (t < T1) { const u = clamp(t / T1, 0, 1), o = q(u, X, Z), g0 = f.height(x0, z0), g1 = f.height(X, Z); return { ...o, y: Math.max(f.height(o.x, o.z), g0 + (g1 - g0) * u + 4 * clamp(d * .24, 2.2, 45) * u * (1 - u)) + R, leg: 0 }; }
  const hop = t < T1 + HOP, u = hop ? (t - T1) / HOP : clamp((t - T1 - HOP) / TRICKLE, 0, 1), w = hop ? s + (m - s) * u : m * (1 - u), x = p.x - ux * w, z = p.z - uz * w; return { x, z, y: f.height(x, z) + R + (hop ? 4 * .3 * s * u * (1 - u) : 0), leg: hop ? 1 : 2 };
}
/** send a ball off with it, from wherever it lies */
export function ace(b: Ball, f: Field, aim: number) { const s = f.surf(b.x, b.z), d = hyp(f.pin.x - b.x, f.pin.z - b.z); b.ac = [b.x, b.z, aim, d < 14 && (s === S.GREEN || s === S.CUT) ? 1 : 0]; b.t = 0; b.hops = 0; b.back = b.side = 0; b.st = b.ac[3] ? 2 : 1; const o = aceAt(b.ac, f, DT); b.vx = (o.x - b.x) / DT; b.vz = (o.z - b.z) / DT; b.vy = b.ac[3] ? 0 : (o.y - b.y) / DT; }
function glide(b: Ball, f: Field): Hit | null { const c = b.ac!; b.t += DT; if (b.t >= aceTime(c, f)) { b.ac = null; b.st = 3; b.x = f.pin.x; b.z = f.pin.z; b.y = f.pin.y - .12; b.vx = b.vy = b.vz = 0; return { k: 'cup', v: 1 }; } const o = aceAt(c, f, b.t); b.vx = (o.x - b.x) / DT; b.vy = c[3] ? 0 : (o.y - b.y) / DT; b.vz = (o.z - b.z) / DT; b.x = o.x; b.y = o.y; b.z = o.z; b.st = c[3] || o.leg === 2 ? 2 : 1; if (o.leg > b.hops) { b.hops = o.leg; return { k: 'bounce', s: S.GREEN, v: 5 }; } return null; }
/** advance one 1/120 s step. pin is the live cup, or null. */
export function step(b: Ball, f: Field, w: Wind | null, pin: { x: number; y: number; z: number } | null, m: Mod = PLAIN): Hit | null {
  if (b.st === 0 || b.st === 3) return null; if (b.ac) return glide(b, f); let hit: Hit | null = null; const ox = b.x, oz = b.z, oy = b.y;
  if (b.st === 1) {
    const g0 = f.height(b.x, b.z); air(b, w && m.wind !== 1 ? { x: w.x * m.wind, z: w.z * m.wind } : w, g0, DT * m.tau); if (b.y > b.apex) b.apex = b.y; if (m.home && f.pin && !b.hops) { const dx = f.pin.x - b.x, dz = f.pin.z - b.z, e = atan2(b.vx * dz - b.vz * dx, b.vx * dx + b.vz * dz); if (hyp(dx, dz) > 3 && Math.abs(e) < .9) { const a = clamp(e, -m.home * .017453 * DT, m.home * .017453 * DT), c = cos(a), q = sin(a), X = b.vx * c - b.vz * q; b.vz = b.vx * q + b.vz * c; b.vx = X; } } const g = f.height(b.x, b.z);
    if (b.y <= g + R && b.t > .02) {
      const u = b.y - oy === 0 ? 1 : clamp((oy - g0 - R) / Math.max(1e-6, (oy - g0) - (b.y - g)), 0, 1); b.x = lerp(ox, b.x, u); b.z = lerp(oz, b.z, u); b.y = f.height(b.x, b.z) + R; const s = f.surf(b.x, b.z), sl = f.slope(b.x, b.z); if (!b.hops) { b.lx = b.x; b.lz = b.z; } b.hops++;
      const nl = Math.sqrt(1 + sl.x * sl.x + sl.z * sl.z), nx = -sl.x / nl, ny = 1 / nl, nz = -sl.z / nl, vn = b.vx * nx + b.vy * ny + b.vz * nz; let tx = b.vx - vn * nx, ty = b.vy - vn * ny, tz = b.vz - vn * nz; const imp = -vn;
      if (s === S.WATER) { b.st = 0; b.vx = b.vy = b.vz = 0; return { k: 'splash', v: imp }; }
      let e = Math.min(.9, REST[s] * (imp > 9 && s !== S.CLOUD ? .8 : 1) * m.rest), r = GRIP[s]; if (s === S.CLOUD && b.hops > 4) e = .25; if (m.rest > 1 && b.hops > 6) e = .2; if (s !== S.LAVA && b.hops <= 2) r *= b.ret; if (s === S.SAND) { hit = { k: 'sand', v: imp }; } else hit = { k: s === S.LAVA ? 'lava' : 'bounce', s, v: imp };
      if (s === S.LAVA) { const a = (hash(b.seed, b.hops, 11) - .5) * 1.7, c = cos(a), q = sin(a), X = tx * c - tz * q; tz = tx * q + tz * c; tx = X; e = .42 + hash(b.seed, b.hops, 12) * .35; r = .55 + hash(b.seed, b.hops, 13) * .4; }
      const out = Math.max(0, imp * e); b.vx = tx * r + nx * out; b.vy = ty * r + ny * out; b.vz = tz * r + nz * out; b.side *= .2; b.back *= .3; if (out < 1.0 || s === S.SAND) { b.st = 2; b.vy = 0; }
    }
  } else {
    const s = f.surf(b.x, b.z), sl = f.slope(b.x, b.z, .3); let v = hyp(b.vx, b.vz); if (s === S.WATER) { if (f.deep) { b.st = 1; b.vy = 0; b.t = .1; return null; } b.st = 0; b.vx = b.vz = 0; return { k: 'splash', v: 1 }; }
    const gk = s === S.GREEN ? 5.6 : s === S.SAND ? 1.2 : s === S.ROUGH ? 3.2 : 5, ax = -sl.x * gk, az = -sl.z * gk, fr = ROLL[s] * (v < .5 && s !== S.GREEN ? 1.5 : 1); b.t += DT;
    if (v < .07 && hyp(ax, az) < fr) { b.st = 0; b.vx = b.vz = 0; b.y = f.height(b.x, b.z) + R; return { k: 'rest', s }; }
    if (b.t > 24) { b.vx = b.vz = 0; b.st = 0; return { k: 'rest', s }; }
    if (b.mg && pin) { const mx = pin.x - b.x, mz = pin.z - b.z, md = hyp(mx, mz); if (md < 4.5 && md > .01) { const q = 3.4 * DT / md; b.vx += mx * q; b.vz += mz * q; v = hyp(b.vx, b.vz); if (v > 1.2) { b.vx *= 1 - .9 * DT; b.vz *= 1 - .9 * DT; } } } if (!b.mg && m.mg && pin && v < 2.4) { const mx = pin.x - b.x, mz = pin.z - b.z, md = hyp(mx, mz); if (md < m.mg && md > .01 && v > .05) { /* it steers and never pushes: a faster ball would jump the cup */ const q = (.06 + .15 * m.mg) * DT / md, on = Math.max(0, (mx * b.vx + mz * b.vz) / (v * v)); b.vx += (mx - b.vx * on) * q; b.vz += (mz - b.vz * on) * q; v = hyp(b.vx, b.vz); } } const dv = Math.min(v, fr * DT); if (v > 0) { b.vx -= b.vx / v * dv; b.vz -= b.vz / v * dv; } b.vx += ax * DT; b.vz += az * DT; b.x += b.vx * DT; b.z += b.vz * DT; const ng = f.height(b.x, b.z) + R, up = (ng - oy) / DT; if (b.vy - G * DT * 2.2 > up && v > 3.2) { b.st = 1; b.y = oy + b.vy * DT; if (b.y < ng) { b.y = ng; b.st = 2; } } else { b.y = ng; b.vy = up; }
    if (b.lip > 0) b.lip -= DT;
  }
  if (f.trees && (b.st === 1 || b.st === 2)) { const n = f.solid(b, R, b.y); if (n) { const d = b.vx * n.x + b.vz * n.z; if (d < 0) { b.vx -= 1.5 * d * n.x; b.vz -= 1.5 * d * n.z; b.vx *= .8; b.vz *= .8; hit = { k: 'tree', v: -d }; } } }
  if (pin) { // swept test of the cup and the flagstick
    const vx = b.x - ox, vz = b.z - oz, l2 = vx * vx + vz * vz, t = l2 > 0 ? clamp(((pin.x - ox) * vx + (pin.z - oz) * vz) / l2, 0, 1) : 0, cx = ox + vx * t, cz = oz + vz * t, dc = hyp(cx - pin.x, cz - pin.z), v = hyp(b.vx, b.vz), hy = lerp(oy, b.y, t) - pin.y, CUP_ = CUP * m.cup * (b.mg ? 1.5 : 1);
    if (b.st === 2 && dc < CUP_ && b.lip <= 0) { const lim = 1.35 * (m.cup > 1.5 || b.mg ? 1.7 : 1) * Math.sqrt(1 - (dc / CUP_) * (dc / CUP_) * .55); if (v < lim) { b.st = 3; b.x = pin.x; b.z = pin.z; b.y = pin.y - .12; b.vx = b.vy = b.vz = 0; return { k: 'cup', v }; } if (v < 3.6) { const sd = (b.vx * (pin.z - cz) - b.vz * (pin.x - cx)) >= 0 ? 1 : -1, a = sd * lerp(1.1, .15, clamp((v - lim) / 2, 0, 1)), c = cos(a), q = sin(a), X = b.vx * c - b.vz * q; b.vz = (b.vx * q + b.vz * c) * .72; b.vx = X * .72; b.lip = .25; return { k: 'lip', v }; } }
    else if (b.st === 1 && hy < 2.2 && dc < .075 && b.lip <= 0) { b.lip = .2; if (hash(b.seed, 77) < .35 && v < 14 || v < 5) { b.vx = b.vz = 0; b.vy = Math.min(0, b.vy) * .2; b.x = pin.x; b.z = pin.z; b.st = 3; b.y = pin.y - .12; return { k: 'cup', v }; } const a = (hash(b.seed, 78) - .5) * 1.6 + PI; const c = cos(a), q = sin(a), X = b.vx * c - b.vz * q; b.vz = (b.vx * q + b.vz * c) * .28; b.vx = X * .28; b.vy *= .4; return { k: 'pin', v }; }
    else if (b.st === 1 && hy < .16 && dc < CUP_ * .9 && b.vy < 0) { b.st = 3; b.x = pin.x; b.z = pin.z; b.y = pin.y - .12; b.vx = b.vy = b.vz = 0; return { k: 'cup', v }; }
  }
  return hit;
}
for (let i = 0; i < PUTTER; i++) { let lo = .02, hi = 2.2; for (let k = 0; k < 16; k++) { const m = (lo + hi) / 2; if (rollOf(i, m) < CLUBS[i].roll) lo = m; else hi = m; } RET[i] = (lo + hi) / 2; }
export const aimTo = (ax: number, az: number, bx: number, bz: number) => atan2(bx - ax, -(bz - az));
