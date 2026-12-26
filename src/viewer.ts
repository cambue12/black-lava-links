import * as THREE from 'three'; import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'; import { gunzipSync } from 'three/examples/jsm/libs/fflate.module.js'; import { flatColour, inkify, res } from './toon'; import { Strands } from './secondary';
/** A-pose from the bind matrices, bone relative to parent bone, so the packing scale baked into them cancels out */
function restPose(k: THREE.Skeleton) { const at = new Map(k.bones.map((b, i) => [b as THREE.Object3D, i])), B = k.boneInverses.map(m => m.clone().invert()), m = new THREE.Matrix4(); k.bones.forEach((b, i) => { const p = b.parent && at.get(b.parent); if (p === undefined || p === null) { b.quaternion.identity(); return; } m.copy(B[p]).invert().multiply(B[i]).decompose(b.position, b.quaternion, b.scale); }); }
declare global { interface Window { MODELS?: Record<string, string>; viewer: any } }
const $ = (i: string) => document.getElementById(i)!; const C = (h: string) => new THREE.Color(h);
const WHO = [{ id: 'kimo', name: 'Uncle Kimo', col: '#1f7fd6', face: 1.0 }, { id: 'nalu', name: 'Nalu', col: '#ff8fb8', face: 1.04 }, { id: 'theo', name: 'Theo', col: '#2a9d6a', face: 1.17 }, { id: 'mika', name: 'Mika', col: '#2b3f7d', face: 1.09 }];
const EX = ['auto', 'neutral', 'blink', 'smile', 'laugh', 'focus', 'wince', 'shock', 'smirk', 'sad', 'dizzy'];
const GAP = 1.4; const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const st = { who: 'all', move: 'signature', view: 'front', face: 'auto', lod: 0, mono: false, spin: false, play: !calm, speed: 1, t: 0 };
const canvas = $('stage') as HTMLCanvasElement; const r = new THREE.WebGLRenderer({ canvas, antialias: true, stencil: true, alpha: true }); flatColour(r); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.setClearColor(0, 0);
const scene = new THREE.Scene(); const cam = new THREE.PerspectiveCamera(24, 1, .2, 90);
const sun = new THREE.DirectionalLight(0xffffff, 1); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.normalBias = .02; sun.shadow.bias = -.0006; sun.shadow.radius = 1; scene.add(sun, sun.target);
// ground: mown grass running to the sea
const ground = new THREE.Mesh(new THREE.CircleGeometry(60, 64).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ lights: true, uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.lights, { m: { value: 0 } }]),
  vertexShader: `varying vec3 w; #include <common>
#include <shadowmap_pars_vertex>
void main(){ vec3 objectNormal=vec3(0.,1.,0.); vec3 transformedNormal=normalMatrix*objectNormal; vec3 transformed=position; vec4 worldPosition=modelMatrix*vec4(position,1.); w=worldPosition.xyz; 
#include <shadowmap_vertex>
gl_Position=projectionMatrix*viewMatrix*worldPosition; }`.replace('varying vec3 w; ', 'varying vec3 w;\n'),
  fragmentShader: `varying vec3 w; uniform float m;
#include <common>
#include <packing>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
float h(vec2 p){ return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5); }
float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y); }
void main(){ float d=length(w.xz); float e=9.+1.2*n(w.xz*.35);
  float s=step(.5,fract(w.x*.36+w.z*.12)); vec3 c=mix(vec3(.576,.839,.29),vec3(.651,.89,.353),s);
  float b=n(w.xz*vec2(5.,16.)); c=mix(c,c*vec3(.86,.93,.80),step(.66,b)*step(d,8.)); c=mix(c,vec3(.373,.686,.247),step(e-1.1,d));
  c=mix(c,vec3(1.,.937,.769),step(e,d)); c=mix(c,vec3(.97,1.,1.),step(e+.9+.15*n(w.xz*2.),d)); c=mix(c,vec3(.216,.824,.812),step(e+1.15,d)); c=mix(c,vec3(.118,.561,.863),step(e+4.+n(w.xz*.6),d)); c=mix(c,vec3(.122,.388,.769),step(e+11.+2.*n(w.xz*.3),d));
  float k=smoothstep(.45,.55,getShadowMask()); if(d<e+.9) c=mix(c*vec3(.45,.60,.52),c,k); gl_FragColor=vec4(mix(c,vec3(.96,.95,.92),m),1.); }`.replace('varying vec3 w; uniform', 'varying vec3 w;\nuniform') })); ground.receiveShadow = true; scene.add(ground);
type Guy = { id: string; root: THREE.Group; lods: THREE.Group[]; mix: THREE.AnimationMixer; clips: THREE.AnimationClip[]; clubs: Record<string, THREE.Object3D>; strands: Strands[]; info: any; col: string; ball: THREE.Mesh; trail: THREE.Mesh; arc: THREE.Mesh; path: Record<string, { t: number; a: THREE.Vector3; b: THREE.Vector3 }[]>; tris: number[] };
const guys: Guy[] = []; // Hosted pages block WebAssembly and fetch() of blobs, so the one-file viewer uses plain gzip and ordinary <img> textures.
const loader = new GLTFLoader().register((p: any) => { p.textureLoader = new THREE.TextureLoader(p.options.manager); return { name: 'IMG_TEXTURES' } as any; });
const bytes = async (n: string) => { const s = window.MODELS?.[n]; if (s) { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return gunzipSync(a).buffer as ArrayBuffer; } return (await fetch('/viewer/' + n)).arrayBuffer(); };
const load = async (n: string) => loader.parseAsync(await bytes(n), '');
const ribbon = (n: number, col: string) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 6), 3)); const ix: number[] = []; for (let i = 0; i < n - 1; i++) ix.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); g.setIndex(ix); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: C(col), side: THREE.DoubleSide, transparent: true, opacity: .92, depthWrite: false })); m.frustumCulled = false; m.visible = false; m.renderOrder = 8; return m; };
async function boot() {
  let done = 0; const total = WHO.length * 3 + 2; const tick = () => { done++; $('load').textContent = `Loading golfers, ${Math.round(done / total * 100)}%`; };
  const clubs: Record<string, THREE.Object3D> = {}; for (const k of ['driver', 'iron']) { clubs[k] = (await load(`club_${k}.glb`)).scene; tick(); }
  for (const w of WHO) {
    const root = new THREE.Group(), lods: THREE.Group[] = [], strands: Strands[] = [], tris: number[] = []; let clips: THREE.AnimationClip[] = [];
    for (let i = 0; i < 3; i++) { const g = await load(`${w.id}_lod${i}.glb`); if (!i) clips = g.animations; let n = 0; g.scene.traverse((o: any) => { if (o.isMesh) n += o.geometry.index.count / 3; }); tris.push(n); inkify(g.scene); lods.push(g.scene); strands.push(new Strands(g.scene)); g.scene.visible = !i; root.add(g.scene); tick(); }
    const mine: Record<string, THREE.Object3D> = {}; for (const k in clubs) { const c = clubs[k].clone(true); c.traverse((o: any) => { if (o.isMesh) o.geometry = o.geometry; }); inkify(c, { outer: .009 }); mine[k] = c; }
    const info = JSON.parse(new TextDecoder().decode(await bytes(`${w.id}.json`)));
    const ball = new THREE.Mesh(new THREE.SphereGeometry(.026, 20, 14), new THREE.MeshBasicMaterial({ color: 0xffffff })); ball.castShadow = true; const rim = new THREE.Mesh(new THREE.SphereGeometry(.032, 20, 14), new THREE.MeshBasicMaterial({ color: 0x1a141c, side: THREE.BackSide })); ball.add(rim);
    const trail = ribbon(28, w.col), arc = ribbon(30, '#ffffff'); root.add(ball, trail, arc); scene.add(root);
    // one mixer drives all three detail levels
    const holder = new THREE.AnimationObjectGroup(); lods.forEach(l => holder.add(l)); const mix = new THREE.AnimationMixer(holder as any);
    const g: Guy = { id: w.id, root, lods, mix, clips, clubs: mine, strands, info, col: w.col, ball, trail, arc, path: {}, tris }; guys.push(g);
    for (const [clip, key, imp, club, len] of [['swing', 'driver', info.impact, 'driver', .74], ['swing_iron', 'iron', info.ironImpact, 'iron', .665]] as const) { // sample the club head once so the crescent is exact at any frame rate
      const a = mix.clipAction(THREE.AnimationClip.findByName(clips, clip)!); a.play(); const p: any[] = []; const b = lods[0].getObjectByName('club')!; for (let t = imp - .20; t <= imp + .26; t += .008) { mix.setTime(t); lods[0].updateMatrixWorld(true); p.push({ t, a: new THREE.Vector3(0, -(len + .02), 0).applyMatrix4(b.matrixWorld), b: new THREE.Vector3(0, -(len * .70), 0).applyMatrix4(b.matrixWorld) }); } g.path[clip] = p; a.stop(); }
  }
  $('load').remove(); apply(true); buildUI(); last = performance.now(); requestAnimationFrame(frame);
}
const clipOf = () => st.move === 'pose' ? null : st.move; const isSwing = () => st.move.startsWith('swing');
const dur = () => Math.max(...guys.filter(on).map(g => { const c = clipOf() && THREE.AnimationClip.findByName(g.clips, clipOf()!); return c ? c.duration + (isSwing() ? .9 : 0) : 1; }));
const on = (g: Guy) => st.who === 'all' || st.who === g.id;
function apply(snap = false) {
  const vis = guys.filter(on); guys.forEach(g => { g.root.visible = on(g); g.mix.stopAllAction(); const c = clipOf() && THREE.AnimationClip.findByName(g.clips, clipOf()!); if (c) { const a = g.mix.clipAction(c); if (isSwing()) { a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; } else a.setLoop(THREE.LoopRepeat, Infinity); a.reset().play(); } else g.lods.forEach(l => l.traverse((o: any) => { if (o.isSkinnedMesh) restPose(o.skeleton); if (o.morphTargetInfluences) o.morphTargetInfluences.fill(0); }));
    const k = st.move === 'swing' ? 'driver' : st.move === 'swing_iron' || st.move === 'signature' ? 'iron' : ''; g.lods.forEach((l, i) => l.visible = i === st.lod); const b = g.lods[st.lod].getObjectByName('club')!; for (const q in g.clubs) { b.add(g.clubs[q]); g.clubs[q].visible = q === k; }
    g.root.traverse((o: any) => { if (o.material?.uniforms?.uMono) o.material.uniforms.uMono.value = st.mono ? 1 : 0; }); });
  (ground.material as any).uniforms.m.value = st.mono ? 1 : 0; document.body.classList.toggle('mono', st.mono);
  const gap = isSwing() ? 1.75 : GAP; vis.forEach((g, i) => g.root.position.set((i - (vis.length - 1) / 2) * gap, 0, 0)); st.t = 0; want(); if (snap) Object.assign(now, goal, { p: goal.p.clone() });
  const n = vis.reduce((a, g) => a + g.tris[st.lod], 0); $('tris').textContent = `${Math.round(n / vis.length / 100) / 10}k triangles each`; document.querySelectorAll<HTMLElement>('[data-k]').forEach(b => b.setAttribute('aria-pressed', String((st as any)[b.dataset.k!] == b.dataset.v)));
}
const goal = { az: 0, el: .1, d: 8, p: new THREE.Vector3(0, .8, 0) }, now = { az: 0, el: .1, d: 8, p: new THREE.Vector3(0, .8, 0) };
const V3 = new THREE.Vector3(), V4 = new THREE.Vector3();
function want() {
  const n = guys.filter(on).length, asp = canvas.clientWidth / Math.max(1, canvas.clientHeight); const v = st.view; const t = Math.tan(cam.fov * Math.PI / 360);
  const w = v === 'face' ? .78 * n + (n - 1) * .5 : v === 'grip' ? .52 : n > 1 ? n * (isSwing() ? 1.75 : GAP) + .3 : isSwing() ? 2.3 : 1.7, hgt = v === 'face' ? .78 : v === 'grip' ? .46 : isSwing() ? 2.15 : 1.85;
  goal.d = Math.max(hgt / 2 / t, w / 2 / t / asp) + .3; if (!drag) { goal.az = { front: 0, side: -Math.PI / 2, back: Math.PI, face: .28, grip: .5, }[v] ?? goal.az; goal.el = v === 'grip' ? .30 : v === 'face' ? .03 : .10; }
  const g = guys.filter(on); goal.p.set(0, v === 'face' ? g.reduce((a, q) => a + WHO.find(x => x.id === q.id)!.face, 0) / g.length : v === 'grip' ? .5 : isSwing() ? .86 : .77, isSwing() ? .25 : 0);
}
let drag = false, last = 0; const wind = new THREE.Vector3();
function frame(ms: number) {
  requestAnimationFrame(frame); const dt = Math.min(.05, (ms - last) / 1000); last = ms; const w = canvas.clientWidth, h = canvas.clientHeight, pr = Math.min(devicePixelRatio, 2); if (canvas.width !== Math.round(w * pr) || canvas.height !== Math.round(h * pr)) { r.setPixelRatio(pr); r.setSize(w, h, false); res.set(w * pr, h * pr); cam.aspect = w / h; cam.updateProjectionMatrix(); want(); }
  const D = dur(), step = st.play ? dt * st.speed : 0; st.t += step; if (st.t > D) st.t = isSwing() ? 0 : st.t % D; draw(step, dt);
  const s = $('scrub') as HTMLInputElement; if (document.activeElement !== s || st.play) s.value = String(st.t / D); $('play').textContent = st.play ? 'Pause' : 'Play';
}
function draw(step: number, dt: number) {
  wind.set(calm ? 0 : -14, 1, -5);
  for (const g of guys) if (on(g)) {
    if (clipOf()) g.mix.setTime(st.t);
    if (st.face !== 'auto' || st.move === 'pose') g.lods[st.lod].traverse((m: any) => { if (m.morphTargetInfluences && m.morphTargetDictionary) { m.morphTargetInfluences.fill(0); const i = m.morphTargetDictionary[st.face]; if (i !== undefined) m.morphTargetInfluences[i] = 1; } });
    g.root.updateMatrixWorld(true); g.strands[st.lod].update(calm ? 0 : dt * (st.play ? st.speed : 1), wind); fx(g);
  }
  if (st.spin) goal.az += dt * .7; if (st.view === 'face' && st.who !== 'all') { guys.find(on)!.lods[st.lod].getObjectByName('head')!.localToWorld(goal.p.set(0, .22, .02)); } if (st.view === 'grip') { const g = guys.find(on)!; g.lods[st.lod].getObjectByName('hand_L')!.getWorldPosition(V3); g.lods[st.lod].getObjectByName('hand_R')!.getWorldPosition(V4); goal.p.copy(V3).add(V4).multiplyScalar(.5).add(V3.set(0, -.05, .04)); }
  const k = 1 - Math.exp(-dt * 9); let da = goal.az - now.az; now.az += da * k; now.el += (goal.el - now.el) * k; now.d += (goal.d - now.d) * k; now.p.lerp(goal.p, k);
  cam.position.set(now.p.x + now.d * Math.sin(now.az) * Math.cos(now.el), Math.max(.06, now.p.y + now.d * Math.sin(now.el)), now.p.z + now.d * Math.cos(now.az) * Math.cos(now.el)); cam.lookAt(now.p);
  const ls = now.az - .62; const n = guys.filter(on).length, ext = n > 1 ? 3.9 : 1.9; sun.position.set(Math.sin(ls) * 4, 5, Math.cos(ls) * 4); const q = sun.shadow.camera; if (q.right !== ext) { q.left = q.bottom = -ext; q.right = q.top = ext; q.near = .5; q.far = 14; q.updateProjectionMatrix(); } r.render(scene, cam);
}
function fx(g: Guy) {
  const sw = isSwing(), iron = st.move === 'swing_iron', imp = iron ? g.info.ironImpact : g.info.impact, b0 = iron ? g.info.ironBall : g.info.ball; g.ball.visible = sw && !st.mono; g.trail.visible = g.arc.visible = false; if (!sw || st.mono) return;
  const at = (s: number, o: THREE.Vector3) => { const v = iron ? [11, 8.2] : [15, 6.6]; return o.set(b0[0] + v[0] * s, b0[2] + v[1] * s - 4.9 * s * s, -b0[1] - .5 * s); }; const s = st.t - imp; at(Math.max(0, s), g.ball.position); if (g.ball.position.y < .026) g.ball.visible = false;
  if (s > .01 && g.ball.visible) { const p = g.trail.geometry.attributes.position as THREE.BufferAttribute, n = p.count / 2; for (let i = 0; i < n; i++) { const u = i / (n - 1), q = at(Math.max(0, s - .42 * (1 - u)), V3), w = .034 * u ** .7; p.setXYZ(i * 2, q.x, q.y - w, q.z); p.setXYZ(i * 2 + 1, q.x, q.y + w, q.z); } p.needsUpdate = true; g.trail.visible = true; }
  const P = g.path[st.move], a = st.t - .13, e = Math.min(st.t, P[P.length - 1].t); if (e > P[0].t + .02 && st.t < P[P.length - 1].t + .11) { const p = g.arc.geometry.attributes.position as THREE.BufferAttribute, n = p.count / 2; const S = (t: number, k: 'a' | 'b', o: THREE.Vector3) => { const x = THREE.MathUtils.clamp((t - P[0].t) / .008, 0, P.length - 1.001), i = Math.floor(x); return o.copy(P[i][k]).lerp(P[i + 1][k], x - i); }; const from = Math.max(a, P[0].t); if (from < e) { for (let i = 0; i < n; i++) { const u = i / (n - 1), t = from + (e - from) * u; S(t, 'a', V3); S(t, 'b', V4); V4.lerp(V3, 1 - .85 * Math.sin(Math.PI * Math.min(1, u * .62 + .02))); p.setXYZ(i * 2, V3.x, V3.y, V3.z); p.setXYZ(i * 2 + 1, V4.x, V4.y, V4.z); } p.needsUpdate = true; g.arc.visible = true; } }
}
function buildUI() {
  document.addEventListener('click', e => { const b = (e.target as HTMLElement).closest<HTMLElement>('[data-k]'); if (!b) return; const k = b.dataset.k!, v = b.dataset.v!; (st as any)[k] = k === 'lod' || k === 'speed' ? +v : v; if (k === 'view') { st.spin = false; $('spin').setAttribute('aria-pressed', 'false'); if (v === 'grip') { if (st.who === 'all') st.who = 'nalu'; if (!isSwing()) st.move = 'swing'; st.play = false; } } else if (k === 'move' && st.view === 'grip' && !v.startsWith('swing')) st.view = 'front'; if (k === 'who' && v === 'all' && st.view === 'grip') st.view = 'front'; if (k === 'move' && !calm) st.play = true; const t = st.t; now.az = Math.atan2(Math.sin(now.az), Math.cos(now.az)); apply(); if (k === 'face' || k === 'lod' || k === 'speed' || (k === 'view' && v !== 'grip')) st.t = t; });
  $('spin').onclick = () => { st.spin = !st.spin; $('spin').setAttribute('aria-pressed', String(st.spin)); }; $('mono').onclick = () => { st.mono = !st.mono; $('mono').setAttribute('aria-pressed', String(st.mono)); const t = st.t; apply(); st.t = t; };
  $('play').onclick = () => { st.play = !st.play; }; $('scrub').addEventListener('input', e => { st.play = false; st.t = +(e.target as HTMLInputElement).value * dur(); }); $('impact').onclick = () => { if (!isSwing()) { st.move = 'swing'; apply(); } st.play = false; st.t = st.move === 'swing_iron' ? guys.find(on)!.info.ironImpact : guys.find(on)!.info.impact; };
  let px = 0, py = 0; canvas.addEventListener('pointerdown', e => { drag = true; st.spin = false; $('spin').setAttribute('aria-pressed', 'false'); px = e.clientX; py = e.clientY; canvas.setPointerCapture(e.pointerId); }); canvas.addEventListener('pointermove', e => { if (!drag) return; goal.az -= (e.clientX - px) * .008; goal.el = THREE.MathUtils.clamp(goal.el + (e.clientY - py) * .005, -.02, 1.2); px = e.clientX; py = e.clientY; }); const up = () => { drag = false; }; canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up); canvas.addEventListener('wheel', e => { e.preventDefault(); goal.d = THREE.MathUtils.clamp(goal.d * Math.exp(e.deltaY * .001), 1.6, 26); }, { passive: false });
  addEventListener('keydown', e => { if (e.code === 'Space' && !(e.target as HTMLElement).closest('button,input')) { e.preventDefault(); st.play = !st.play; } });
}
window.viewer = { st, apply, draw, goal, now, guys, want }; boot().catch(e => { $('load').textContent = 'The golfers could not load: ' + e.message; console.error(e); });
