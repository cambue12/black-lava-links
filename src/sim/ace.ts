/** The secret club. Its number in the list of club styles travels in the same packed number as everyone's outfit, so the referee, every guest and every screen agree on who is holding it. */
export const ACE = 20; export const hasAce = (skin: number) => Math.floor(skin / 9) % 32 === ACE;
/** how long after the strike it reaches a head this many metres away */
export const bonkIn = (d: number) => .16 + Math.min(.5, d / 90);
/** Codes are kept only as a fingerprint, so reading the source does not give one away */
export const print = (code: string) => { const s = code.toUpperCase().replace(/[^A-Z0-9]/g, ''); let a = 0xdeadbeef ^ s.length, b = 0x41c6ce57 ^ s.length; for (let r = 0; r < 4000; r++) for (let i = 0; i < s.length; i++) { const c = s.charCodeAt(i) + r; a = Math.imul(a ^ c, 2654435761); b = Math.imul(b ^ c, 1597334677); a ^= b >>> 15; b ^= a >>> 13; } return (a >>> 0).toString(36) + (b >>> 0).toString(36); };
