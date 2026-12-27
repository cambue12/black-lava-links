/** What each charm does. The same table drives the referee, every player's own prediction and the words on the bag page, so they can never disagree. */
export const PK = ['none', 'snap', 'wind', 'coco', 'thaw', 'prick', 'run', 'star', 'xp', 'luck', 'up', 'jump', 'sweet', 'key', 'duck', 'heart', 'slow', 'cup', 'gad', 'mag', 'rough', 'over', 'sand', 'bump', 'phx', 'bolt', 'home', 'rocket', 'hole', 'chest', 'glass', 'dragon', 'comet', 'again', 'crown', 'ward', 'midas'] as const;
export type Perks = Record<typeof PK[number], number>;
const pc = (v: number) => Math.round(v * 100) + '%', se = (v: number) => `${v} second${v === 1 ? '' : 's'}`;
/** in the order of the charms themselves: strength at levels 1, 2 and 3, and what that means in words */
export const POWERS: { v: [number, number, number]; say: (v: number) => string }[] = [
  { v: [0, 0, 0], say: () => 'An empty ring' },
  { v: [.30, .45, .60], say: v => `Better accuracy. A near miss on the power bar is corrected by ${pc(v)}` },
  { v: [.15, .24, .34], say: v => `Wind moves your ball ${pc(v)} less` },
  { v: [.25, .40, .60], say: v => `Your coconuts fly ${pc(v)} faster and find rivals from further away` },
  { v: [.35, .50, .70], say: v => `Being frozen ends ${pc(v)} sooner, and your shoes grip on ice` },
  { v: [2, 3, 4], say: v => `Whoever knocks you down gets a shaky power bar for ${se(v)}` },
  { v: [.04, .06, .09], say: v => `Run ${pc(v)} faster` },
  { v: [1.5, 2.2, 3], say: v => `Land a full shot on the fairway or green for a ${v} second speed burst` },
  { v: [.10, .16, .25], say: v => `Earn ${pc(v)} more XP` },
  { v: [.12, .20, .30], say: v => `Crates give you better items, as if you were ${pc(v)} further behind` },
  { v: [.20, .30, .42], say: v => `Get back up ${pc(v)} sooner after a knockdown` },
  { v: [.10, .16, .24], say: v => `Jump ${pc(v * 2)} higher` },
  { v: [.25, .40, .60], say: v => `Shave ice and speed bursts last ${pc(v)} longer` },
  { v: [.35, .55, .80], say: v => `Grab crates from ${pc(v)} further away` },
  { v: [1, 2, 3], say: v => `Your first ${v === 1 ? 'ball' : v + ' balls'} in the water each match cost${v === 1 ? 's' : ''} no stroke` },
  { v: [.5, .8, 1.2], say: v => `Nobody can touch you for ${v} seconds longer after you get up` },
  { v: [.07, .11, .16], say: v => `Your power bar fills ${pc(v)} slower, so it is easier to stop` },
  { v: [.08, .13, .19], say: v => `The hole is ${pc(v)} wider for your ball` },
  { v: [.30, .50, .80], say: v => `Windmills and twisters leave you alone, and boost strips last ${pc(v)} longer` },
  { v: [1, 1.4, 1.8], say: v => `Slow balls curl towards the hole from ${Math.round(v * 3.281)} feet away` },
  { v: [.25, .40, .60], say: v => `Rough takes ${pc(v)} less off your shot` },
  { v: [.30, .45, .65], say: v => `Swings past 100 are ${pc(v)} less wild` },
  { v: [.30, .45, .65], say: v => `Sand takes ${pc(v)} less off your shot, and slows you less` },
  { v: [.15, .25, .35], say: v => `Your bump reaches ${pc(v)} further and rivals stay down longer` },
  // legendary: hard to earn, and worth it
  { v: [1, 2, 3], say: v => `The first ${v === 1 ? 'knockdown' : v + ' knockdowns'} on every hole bounce${v === 1 ? 's' : ''} back. You stay up and they go down` },
  { v: [1, 2, 3], say: v => `Land a full shot on the green and lightning flattens the ${v === 1 ? 'rival' : v + ' rivals'} nearest the hole` },
  { v: [2, 3.5, 5.5], say: v => `Full shots turn towards the flag in the air, ${v} degrees every second` },
  { v: [.08, .14, .22], say: v => `Every full shot flies ${pc(v)} further` },
  { v: [.5, .8, 1.2], say: v => `The hole is ${pc(v)} wider for your ball, and takes it faster` },
  { v: [1, 2, 3], say: v => v === 1 ? 'Start every hole holding an item' : v === 2 ? 'Start every hole holding two items' : 'Start every hole holding two of the strongest items' },
  { v: [.8, 1.3, 2], say: v => `Every rival is frozen for the first ${se(v)} of the hole` },
  // mythic: only found in boxes. Another copy makes it stronger
  { v: [2, 3.5, 5], say: v => `Knock someone down and you catch fire for ${v} seconds: faster, unstoppable, and flattening whoever you touch` },
  { v: [2.2, 3.2, 4.5], say: v => `Every full shot explodes where it lands and floors rivals within ${Math.round(v * 3.281)} feet` },
  { v: [.25, .40, .60], say: v => `${pc(v)} of the time an item is still there after you use it` },
  { v: [24, 16, 10], say: v => `Every ${v} seconds lightning strikes the rival nearest the hole` },
  { v: [28, 18, 10], say: v => `You start every hole inside a shell, and it grows back ${v} seconds after it breaks` },
  { v: [2, 3, 5], say: v => `Birdie or better earns ${v} extra points` }];
/** charms from here on are legendary */
export const LEGEND = 24;
/** and from here on mythic: the rarest thing in the game, found only in gear boxes */
export const MYTHIC = 31;
/** the bag page lists them by what they are for */
export const GROUPS: [string, number[]][] = [['Mythic', [31, 32, 33, 34, 35, 36]], ['Legendary', [24, 25, 26, 27, 28, 29, 30]], ['Shots', [1, 2, 16, 20, 21, 22]], ['Putting', [17, 19]], ['Running', [6, 7, 11, 4, 18]], ['Knockdowns', [23, 3, 5, 10, 15]], ['Items and luck', [9, 12, 13, 8, 14]]];
/** just the number, for the three level badges */
export const short = (i: number, q: number) => { const v = POWERS[i].v[q - 1]; return i === 14 ? `${v} ball${v > 1 ? 's' : ''}` : i === 19 ? `${Math.round(v * 3.281)} ft` : i === 26 ? `${v}°` : i === 29 ? ['1 item', '2 items', '2 best'][q - 1] : i === 32 ? `${Math.round(v * 3.281)} ft` : i === 36 ? `+${v}` : [31, 34, 35].includes(i) ? `${v} s` : i === 24 || i === 25 ? `×${v}` : [5, 7, 15, 30].includes(i) ? `${v} s` : i === 11 ? pc(v * 2) : pc(v); };
export const NONE = Object.fromEntries(PK.map(k => [k, 0])) as Perks;
const memo = new Map<number, Perks>();
/** the powers inside a packed bag: the last six bits are three levels, the eighteen before them three charms. The same charm twice counts once */
export function perks(bg: number): Perks { let o = memo.get(bg); if (o) return o; if (memo.size > 64) memo.clear(); o = { ...NONE }; let c = Math.floor(bg / 64) % 262144, l = bg % 64; for (let i = 0; i < 3; i++) { const n = c % 64, q = l % 4; c = Math.floor(c / 64); l = Math.floor(l / 4); if (n > 0 && n < POWERS.length && q > 0) o[PK[n]] = Math.max(o[PK[n]], POWERS[n].v[q - 1]); } memo.set(bg, o); return o; }
