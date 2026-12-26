/** Finds a way to play with friends from wherever the page is running. */
import { Link, Room, Server, Who } from './link';
declare global { interface Window { claude?: any; PAGE_URL?: string; } }
let kind: 'room' | 'server' | '' | null = null, room: any = null, asked: Promise<any> | null = null; export let why = '';
/** the page can take most of a minute to grant its rooms, so ask once at load and let a player wait for the answer */
export async function ways(wait = 5000): Promise<'room' | 'server' | ''> {
  if (kind) return kind; if (window.claude?.use) { asked ??= Promise.resolve(window.claude.use('room')).catch((e: any) => { why = String(e?.code ?? e?.message ?? e); return null; }); const r = await Promise.race([asked, new Promise(q => setTimeout(() => q('slow'), wait))]); if (r === 'slow') { why = 'slow'; return ''; } room = r; if (room) return kind = 'room'; why ||= 'refused'; return ''; }
  try { const r = await fetch('/health', { cache: 'no-store' }); if (r.ok && 'rooms' in await r.json()) return kind = 'server'; } catch { /* no server here */ } return '';
}
export const newCode = () => { const A = 'ABCDEFGHJKLMNPRSTUVWXYZ', r = crypto.getRandomValues(new Uint8Array(4)); return [...r].map(v => A[v % A.length]).join(''); };
export async function connect(code: string, me: string, w: Who, creator: boolean): Promise<Link> { const k = await ways(60000); if (k === 'server') return new Server(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/ws`, code, me, w); if (k === 'room') { const ch = await room.join('g-' + code.toLowerCase()); return new Room(ch, code, me, w, creator); } throw new Error('offline'); }
export const link = (code: string) => { const u = window.PAGE_URL ?? location.href.split('#')[0]; return u + '#room-' + code; };
