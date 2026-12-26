/** Deterministic maths. Only + - * / and sqrt, which every browser computes identically, so a shot replays the same everywhere. */
export const PI = 3.141592653589793, TAU = PI * 2;
export const clamp = (x: number, a: number, b: number) => x < a ? a : x > b ? b : x;
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const smooth = (a: number, b: number, x: number) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const hyp = (x: number, y: number) => Math.sqrt(x * x + y * y);
export function wrap(a: number) { a = a - TAU * Math.floor((a + PI) / TAU); return a; }
export function sin(x: number) { x = wrap(x); if (x > PI / 2) x = PI - x; else if (x < -PI / 2) x = -PI - x; const y = x * x; return x * (1 + y * (-1 / 6 + y * (1 / 120 + y * (-1 / 5040 + y * (1 / 362880 - y / 39916800))))); }
export const cos = (x: number) => sin(x + PI / 2);
export function atan2(y: number, x: number) { if (x === 0 && y === 0) return 0; const ax = Math.abs(x), ay = Math.abs(y); let a = Math.min(ax, ay) / Math.max(ax, ay); // two half-angle reductions, then a short series
  a = a / (1 + Math.sqrt(1 + a * a)); a = a / (1 + Math.sqrt(1 + a * a)); const s = a * a; let r = 4 * a * (1 + s * (-1 / 3 + s * (1 / 5 + s * (-1 / 7 + s * (1 / 9 - s / 11))))); if (ay > ax) r = PI / 2 - r; if (x < 0) r = PI - r; return y < 0 ? -r : r; }
export function hash(a: number, b: number, c = 0) { let h = Math.imul(a | 0, 374761393) ^ Math.imul(b | 0, 668265263) ^ Math.imul(c | 0, 2147483647 ^ 0x5bd1e995); h = Math.imul(h ^ (h >>> 13), 1274126177); h ^= h >>> 16; return (h >>> 0) / 4294967296; }
export function noise(x: number, y: number, s = 0) { const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return lerp(lerp(hash(i, j, s), hash(i + 1, j, s), u), lerp(hash(i, j + 1, s), hash(i + 1, j + 1, s), u), v) * 2 - 1; }
export const fbm = (x: number, y: number, s = 0) => noise(x, y, s) * .6 + noise(x * 2.1, y * 2.1, s + 1) * .3 + noise(x * 4.3, y * 4.3, s + 2) * .1;
/** cell noise: height of the nearest cell and distance to its border, for cracked lava plates */
export function cells(x: number, y: number, s = 0) { const i = Math.floor(x), j = Math.floor(y); let a = 9, b = 9, h = 0; for (let p = -1; p <= 1; p++) for (let q = -1; q <= 1; q++) { const cx = i + p + hash(i + p, j + q, s), cy = j + q + hash(i + p, j + q, s + 7), d = (cx - x) * (cx - x) + (cy - y) * (cy - y); if (d < a) { b = a; a = d; h = hash(i + p, j + q, s + 13); } else if (d < b) b = d; } return { h, edge: Math.sqrt(b) - Math.sqrt(a) }; }
export class Rng { constructor(public s: number) { } next() { this.s = (this.s + 0x6D2B79F5) | 0; let t = Math.imul(this.s ^ (this.s >>> 15), 1 | this.s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; } range(a: number, b: number) { return a + (b - a) * this.next(); } pick<T>(a: T[]) { return a[Math.floor(this.next() * a.length)]; } }
