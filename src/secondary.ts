import * as THREE from 'three';
/** Springy hair and ponytail chains that lag behind the head and lean with the wind. Runs on fixed steps so it never depends on frame rate. */
export class Strands {
  chains: { bone: THREE.Bone; rest: THREE.Vector3; tip: THREE.Vector3; vel: THREE.Vector3; len: number; depth: number }[] = []; acc = 0; time = 0;
  constructor(public root: THREE.Object3D, own?: (readonly [string, number])[]) {
    for (const [p, n] of own ?? ([['hairL', 3], ['hairR', 3], ['hairB', 3], ['tail', 4]] as const)) for (let i = 1; i <= n; i++) {
      const b = root.getObjectByName(p + i) as THREE.Bone; if (!b) continue; const next = root.getObjectByName(p + (i + 1));
      const rest = next ? next.position.clone() : b.position.clone().normalize().multiplyScalar(.09); this.chains.push({ bone: b, rest, tip: new THREE.Vector3(NaN), vel: new THREE.Vector3(), len: rest.length(), depth: i }); }
  }
  update(dt: number, wind: THREE.Vector3) {
    this.acc = Math.min(this.acc + dt, .1); const h = 1 / 120; const o = new THREE.Vector3(), q = new THREE.Quaternion(), t = new THREE.Vector3(), d = new THREE.Vector3(), r = new THREE.Quaternion();
    let steps = Math.floor(this.acc / h); this.acc -= steps * h;
    for (const c of this.chains) {
      c.bone.quaternion.identity(); c.bone.updateWorldMatrix(true, false); c.bone.getWorldPosition(o); c.bone.parent!.getWorldQuaternion(q); t.copy(c.rest).applyQuaternion(q).add(o);
      if (!(c.tip.x === c.tip.x) || c.tip.distanceTo(t) > .6) { c.tip.copy(t); c.vel.set(0, 0, 0); }
      const k = 260 / c.depth, damp = 13;
      for (let s = 0; s < steps; s++) { this.time += h / this.chains.length; const g = 1 + .45 * Math.sin(this.time * 5.1 + c.depth * .9 + c.rest.x * 9) + .25 * Math.sin(this.time * 11.7 + c.depth); d.copy(t).sub(c.tip).multiplyScalar(k).addScaledVector(c.vel, -damp).addScaledVector(wind, g * c.depth * .9); c.vel.addScaledVector(d, h); c.tip.addScaledVector(c.vel, h); }
      d.copy(c.tip).sub(o); const lim = d.length() || 1; d.multiplyScalar(c.len / lim); c.tip.copy(o).add(d); d.normalize().applyQuaternion(q.invert()); t.copy(c.rest).normalize(); r.setFromUnitVectors(t, d); c.bone.quaternion.copy(r);
    }
  }
}
