/** The items that live on the course for a while: puddles of poi, a swarm of bees, a rolling stone. And the fuss around a golfer or a ball that is under the spell of one. */
import * as THREE from 'three'; import { inkMaterial, toonMaterial } from '../toon'; import { props } from './assets'; import { Fx } from './fx'; import { Ent, Player, POI_R } from '../sim/game';
const V = THREE.Vector3, UP = new V(0, 1, 0);
export function pair(g: THREE.BufferGeometry, ink: number, shadow = true) { const G = new THREE.Group(), m = new THREE.Mesh(g, toonMaterial()), k = new THREE.Mesh(g, inkMaterial(ink, false, 0)); m.castShadow = shadow; k.renderOrder = 2; G.add(m, k); return G; }
const SWARM = 9;
interface Show { g: THREE.Group; k: number; age: number; seen: boolean; roll: number; bees: THREE.Group[]; }
export class Ents {
  list = new Map<string, Show>(); time = 0;
  constructor(public scene: THREE.Object3D) { }
  private make(e: Ent): Show { const g = new THREE.Group(), bees: THREE.Group[] = []; if (e.k === 0) { const m = pair(props.poipud, .02, false); props.poipud.computeBoundingBox(); m.scale.setScalar(POI_R / props.poipud.boundingBox!.max.x); g.add(m); } else if (e.k === 1) for (let i = 0; i < SWARM; i++) { const b = pair(props.bee, .008); b.scale.setScalar(i ? .95 : 1.5); bees.push(b); g.add(b); } else { const m = pair(props.roller, .02); m.scale.setScalar(2.1); g.add(m); } this.scene.add(g); return { g, k: e.k, age: 0, seen: true, roll: 0, bees }; }
  update(L: Ent[], dt: number, fx: Fx, lean: (x: number, z: number) => THREE.Vector3) {
    this.time += dt; const T = this.time; for (const s of this.list.values()) s.seen = false;
    for (const e of L) { const id = e.k + e.o + (e.k ? '' : `${Math.round(e.x * 4)}.${Math.round(e.z * 4)}`); let s = this.list.get(id); if (!s) this.list.set(id, s = this.make(e)); s.seen = true; const near = s.age && s.g.position.distanceToSquared(new V(e.x, e.y, e.z)) < 16; s.age += dt; const y = e.k ? e.y : fx.y(e.x, e.z); if (near && e.k) s.g.position.lerp(new V(e.x, y, e.z), 1 - Math.exp(-dt * 22)); else s.g.position.set(e.x, y, e.z);
      if (e.k === 0) { const u = Math.min(1, e.t * 4), k = (u < 1 ? u * (1.5 - .5 * u) : 1 + .03 * Math.sin(T * 2.2)) * Math.min(1, (26 - e.t) / .8); s.g.scale.set(k, Math.max(.05, k * .8), k); s.g.position.y = y + .012; s.g.quaternion.setFromUnitVectors(UP, lean(e.x, e.z)); }
      if (e.k === 1) { const h = Math.atan2(e.vx, e.vz); s.bees.forEach((b, i) => { const a = T * (3.4 + i * .5) + i * 2.4, r = i ? .30 + .30 * ((i * 7) % 5) / 5 : .08; b.position.set(Math.cos(a) * r, Math.sin(a * 1.7 + i) * .28, Math.sin(a) * r); b.rotation.set(0, h + Math.sin(a * 2) * .5, Math.sin(T * 31 + i) * .16); }); if (dt > 0 && Math.random() < dt * 9) fx.one(fx.puff, e.x, e.y, e.z, .3, .2, .3, .05, 0, '#ffe37a', { grow: .6 }); }
      if (e.k === 2) { const v = Math.hypot(e.vx, e.vz); s.roll += v * dt / .55; const m = s.g.children[0]; s.g.position.y = y + .52; s.g.rotation.set(0, Math.atan2(e.vx, e.vz), Math.sin(T * 7) * .05); m.rotation.x = s.roll; if (dt > 0 && Math.random() < dt * 26) fx.one(fx.puff, e.x - e.vx * .05, y + .1, e.z - e.vz * .05, .7, .8, .5, .14, 0, Math.random() < .3 ? '#ffb27a' : '#e9e4ee', { grow: .9 }); } }
    for (const [id, s] of this.list) if (!s.seen) { s.g.removeFromParent(); this.list.delete(id); }
  }
  /** flames off somebody on a rampage, sparkle from whoever just shrank */
  golfer(q: Player, at: THREE.Vector3, k: number, dt: number, fx: Fx, shown: boolean) { if (!shown || dt <= 0) return; if (q.fury > 0 && Math.random() < dt * 62) { const a = Math.random() * 6.28, r = .34 * k; fx.one(fx.puff, at.x + Math.cos(a) * r, at.y + Math.random() * 1.2 * k, at.z + Math.sin(a) * r, .3, 2.2, .42, .15 * k, -1, ['#ffd21f', '#ff8a2a', '#ff4a2a'][(Math.random() * 3) | 0], { grow: -.6 }); } if (q.tiny > 0 && Math.random() < dt * 10) fx.one(fx.stars, at.x, at.y + .5, at.z, .7, .8, .5, .06, 0, Math.random() < .5 ? '#ff6ab0' : '#7fe8ff'); if (q.ink > 0 && Math.random() < dt * 9) fx.one(fx.drop, at.x, at.y + 1.2 * k, at.z, .5, .3, .6, .06, 5, '#5a34c0'); }
  /** a fuse on a ball that is going to blow up, gold dust round one that cannot miss */
  ball(q: Player, at: THREE.Vector3, dt: number, fx: Fx) { if (dt <= 0) return; if ((q.bmb || (q.ball.bm && q.ball.st === 1)) && Math.random() < dt * 40) { fx.one(fx.stars, at.x, at.y + .12, at.z, .7, 1.2, .35, .055, 3, Math.random() < .5 ? '#ffd21f' : '#ff7a2f'); if (Math.random() < .4) fx.one(fx.puff, at.x, at.y + .12, at.z, .2, .8, .6, .06, -.4, '#6a6478', { grow: .8 }); } if (q.tee && Math.random() < dt * 16) fx.one(fx.stars, at.x, at.y + .05, at.z, .45, .7, .6, .05, .4, '#ffe88a'); }
  clear() { for (const s of this.list.values()) s.g.removeFromParent(); this.list.clear(); }
}
