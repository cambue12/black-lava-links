/** Missions: three jobs per chapter, and a new chapter opens as you level up. Two jobs count what you do from the moment the chapter opens; the third is a match of its own that you start from here. */
import { BoxKind, giveBox, keep, level, save } from './save'; import type { Rules } from '../sim/game';
/** how a match went for you */
export interface Result { place: number; of: number; /** strokes against par, holes given up count in full */ over: number; downs: number; pens: number; kos: number; }
export interface Count { t: string; k: string; n: number; } export interface Dare { t: string; r: Partial<Rules>; ok: (r: Result) => boolean; }
export interface Chapter { id: string; lv: number; name: string; c: string; box: BoxKind; jobs: [Count, Count]; dare: Dare; }
const C = (t: string, k: string, n: number): Count => ({ t, k, n }); const race = (holes: number[], bots: number, botLevel: 0 | 1 | 2 | 3, o: Partial<Rules> = {}): Partial<Rules> => ({ mode: 'race', holes, bots, botLevel, items: 2, bump: true, twists: false, breeze: 1, ...o });
const won = (r: Result) => r.place === 1, par = (n: number) => (r: Result) => r.over <= n;
export const CHAPTERS: Chapter[] = [
  { id: 'first', lv: 1, name: 'Fresh grass', c: 'lava', box: 'gear', jobs: [C('Finish 3 holes', 'holes', 3), C('Open 3 crates', 'crates', 3)], dare: { t: 'Play hole 17 on your own in 5 hits or fewer', r: race([17], 0, 0, { breeze: .4 }), ok: par(2) } },
  { id: 'elbows', lv: 2, name: 'Elbows out', c: 'lava', box: 'gear', jobs: [C('Knock down 4 rivals', 'kos', 4), C('Use 5 items', 'items', 5)], dare: { t: 'Win a two hole race against three easy golfers', r: race([5, 16], 3, 0, { breeze: .6 }), ok: won } },
  { id: 'cold', lv: 3, name: 'Cold feet', c: 'snow', box: 'gear', jobs: [C('Finish 4 holes at Frostbite Fjord', 'h_snow', 4), C('Hit 3 pure shots', 'pure', 3)], dare: { t: 'Play two frozen holes in 2 over par or better', r: race([20, 21], 2, 0, { items: 0 }), ok: par(2) } },
  { id: 'windmill', lv: 4, name: 'Small ball', c: 'lava', box: 'gear', jobs: [C('Finish 2 minigolf matches', 'minis', 2), C('Hole 3 putts from 8 feet or more', 'putt10', 3)], dare: { t: 'Be the last one left in a Knockout', r: race([2, 8, 13], 3, 0, { mode: 'knockout' }), ok: won } },
  { id: 'canyon', lv: 5, name: 'Mind the gap', c: 'mesa', box: 'gold', jobs: [C('Finish 4 holes at Red Canyon', 'h_mesa', 4), C('Use 6 course gadgets', 'gadgets', 6)], dare: { t: 'Win three canyon holes against sharp golfers', r: race([28, 30, 33], 3, 1), ok: won } },
  { id: 'wings', lv: 6, name: 'Wings', c: 'sky', box: 'gear', jobs: [C('Hit 4 rivals from above as a seagull', 'splats', 4), C('Be first in the hole 3 times', 'firsts', 3)], dare: { t: 'Win a Party race, where every hole has a twist', r: race([4, 23, 38], 4, 0, { twists: true }), ok: won } },
  { id: 'night', lv: 7, name: 'Night shift', c: 'neon', box: 'gear', jobs: [C('Finish 5 holes at Neon Rooftops', 'h_neon', 5), C('Make 4 birdies', 'birdies', 4)], dare: { t: 'Finish three rooftop holes with no penalty strokes', r: race([37, 40, 43], 3, 1), ok: r => r.pens === 0 } },
  { id: 'gale', lv: 8, name: 'Weather warning', c: 'storm', box: 'gold', jobs: [C('Finish 3 holes at Stormbreak', 'h_storm', 3), C('Set off 3 bomb balls', 'u_bomb', 3)], dare: { t: 'Hold on through two storm holes in 3 over par or better', r: race([55, 56], 2, 0), ok: par(3) } },
  { id: 'sharp', lv: 9, name: 'Sharpshooter', c: 'lava', box: 'gear', jobs: [C('Hit 8 pure shots', 'pure', 8), C('Stop 4 full shots within 12 feet', 'close', 4)], dare: { t: 'Go round three holes at par or better, no items', r: race([3, 9, 16], 0, 0, { mode: 'classic', items: 0 }), ok: par(0) } },
  { id: 'clouds', lv: 10, name: 'Thin air', c: 'sky', box: 'gold', jobs: [C('Finish 6 holes at Cloud Nine', 'h_sky', 6), C('Land 10 full shots on the green', 'greens', 10)], dare: { t: 'Win three sky holes against five sharp golfers', r: race([46, 49, 52], 5, 1), ok: won } },
  { id: 'fire', lv: 12, name: 'Into the fire', c: 'core', box: 'gold', jobs: [C('Finish 3 holes at The Furnace', 'h_core', 3), C('Knock down 15 rivals', 'kos', 15)], dare: { t: 'Get through two Furnace holes in 3 over par or better', r: race([64, 65], 2, 1), ok: par(3) } },
  { id: 'crew', lv: 14, name: 'Wrecking crew', c: 'mesa', box: 'gear', jobs: [C('Use Volcano fury 3 times', 'u_fury', 3), C('Send out 4 rolling stones', 'u_roller', 4)], dare: { t: 'Knock down 8 rivals in one three hole match', r: race([6, 12, 17], 7, 0), ok: r => r.kos >= 8 } },
  { id: 'steel', lv: 16, name: 'Cold steel', c: 'snow', box: 'gold', jobs: [C('Win 4 matches', 'wins', 4), C('Finish 15 holes with no penalty', 'dry', 15)], dare: { t: 'Beat five ruthless golfers over three fjord holes', r: race([19, 23, 26], 5, 2), ok: won } },
  { id: 'chaser', lv: 18, name: 'Storm chaser', c: 'storm', box: 'gold', jobs: [C('Finish 9 holes at Stormbreak', 'h_storm', 9), C('Make 10 birdies', 'birdies', 10)], dare: { t: 'Win three storm holes against ruthless golfers', r: race([57, 59, 61], 3, 2), ok: won } },
  { id: 'machine', lv: 20, name: 'The machine', c: 'neon', box: 'myth', jobs: [C('Make 2 eagles or better', 'eagles', 2), C('Hole 6 putts from 15 feet or more', 'putt15', 6)], dare: { t: 'Beat one Impossible golfer, just the two of you, over three holes', r: race([5, 8, 17], 1, 3), ok: won } },
  { id: 'untouch', lv: 23, name: 'Untouchable', c: 'sky', box: 'gold', jobs: [C('Be first in the hole 12 times', 'firsts', 12), C('Win 2 Knockouts', 'kowins', 2)], dare: { t: 'Win without being knocked down once', r: race([10, 32, 48], 4, 1), ok: r => won(r) && !r.downs } },
  { id: 'king', lv: 26, name: 'King of the Furnace', c: 'core', box: 'myth', jobs: [C('Finish 9 holes at The Furnace', 'h_core', 9), C('Win 8 matches', 'wins', 8)], dare: { t: 'Win three Furnace holes against ruthless golfers', r: race([66, 68, 71], 5, 2), ok: won } },
  { id: 'legend', lv: 30, name: 'Black lava legend', c: 'core', box: 'myth', jobs: [C('Make 25 birdies', 'birdies', 25), C('Open 30 crates', 'crates', 30)], dare: { t: 'Beat three Impossible golfers inside the volcano', r: race([69, 70, 72], 3, 3), ok: won } }];
export const XP = (c: Chapter) => 50 + 10 * CHAPTERS.indexOf(c); export const BOX: Record<BoxKind, string> = { gear: 'Gear box', gold: 'Gold box', myth: 'Mythic box' };
export const open = (c: Chapter) => level().n >= c.lv;
/** where a chapter stands: what was on the clock when it opened, and which jobs are done */
const st = (c: Chapter) => save.ms[c.id] ??= { b: c.jobs.map(j => save.st[j.k] ?? 0) as [number, number], d: 0 };
export const have = (c: Chapter, i: number) => !open(c) ? 0 : save.ms[c.id]?.d >> i & 1 ? c.jobs[i].n : Math.max(0, Math.min(c.jobs[i].n, (save.st[c.jobs[i].k] ?? 0) - st(c).b[i]));
export const isDone = (c: Chapter, i: number) => !!((save.ms[c.id]?.d ?? 0) >> i & 1); export const whole = (c: Chapter) => save.ms[c.id]?.d === 7;
export interface News { t: string; xp: number; box?: BoxKind; }
const mark = (c: Chapter, i: number): News[] => { const s = st(c); if (s.d >> i & 1) return []; s.d |= 1 << i; const L: News[] = [{ t: i < 2 ? c.jobs[i].t : c.dare.t, xp: XP(c) * (i < 2 ? 1 : 2) }]; if (s.d === 7) { giveBox(1, c.box); save.st.chapters = (save.st.chapters ?? 0) + 1; L.push({ t: `“${c.name}” finished. ${BOX[c.box]} earned`, xp: 0, box: c.box }); } keep(); return L; };
/** looks at the counters; returns whatever was finished since last time */
export const check = (): News[] => CHAPTERS.filter(open).flatMap(c => c.jobs.flatMap((j, i) => have(c, i) >= j.n ? mark(c, i) : []));
export const dared = (id: string, r: Result): News[] => { const c = CHAPTERS.find(q => q.id === id); return c && c.dare.ok(r) ? mark(c, 2) : []; };
export const dareOf = (id: string) => CHAPTERS.find(c => c.id === id)!.dare;
/** jobs open right now */
export const waiting = () => CHAPTERS.filter(c => open(c) && !whole(c)).reduce((a, c) => a + [0, 1, 2].filter(i => !isDone(c, i)).length, 0);
export const line = () => { const n = waiting(), next = CHAPTERS.find(c => !open(c)); return n ? `${n} to do${next ? `, more at level ${next.lv}` : ''}` : next ? `All done. More at level ${next.lv}` : 'Every one of them done'; };
export const tally = (): [number, number] => [CHAPTERS.reduce((a, c) => a + [0, 1, 2].filter(i => isDone(c, i)).length, 0), CHAPTERS.length * 3];
