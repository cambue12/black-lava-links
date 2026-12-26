// test harness: renders a GLB from fixed views; driven by tools/shot.mjs
import * as THREE from 'three'; import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'; import { flatColour, inkify, res } from './toon';
const r = new THREE.WebGLRenderer({ antialias: true, stencil: true, preserveDrawingBuffer: true }); flatColour(r); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; document.body.style.margin = '0'; document.body.append(r.domElement);
const cache: Record<string, any> = {};
(window as any).shot = async (o: any) => {
  const { w, h, bg = '#cfe8f7', items } = o; r.setSize(w, h); res.set(w, h); r.setClearColor(bg); r.autoClear = false; r.setScissorTest(false); r.clear();
  for (const it of items) {
    const c = cache[it.url] ??= await (async () => { const g = await new GLTFLoader().loadAsync(it.url); inkify(g.scene); const clubs: any = {}; for (const k of ['driver', 'iron']) { const cg = await new GLTFLoader().loadAsync(`/public/models/club_${k}.glb`); inkify(cg.scene, { outer: .009 }); g.scene.getObjectByName('club')!.add(cg.scene); clubs[k] = cg.scene; } const ball = new THREE.Mesh(new THREE.SphereGeometry(.024, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffffff })); g.scene.add(ball); (g as any).clubs = clubs; (g as any).ball = ball; const s = new THREE.Scene(); s.add(g.scene); const l = new THREE.DirectionalLight(0xffffff, 1); l.castShadow = true; l.shadow.mapSize.set(2048, 2048); const q = l.shadow.camera; q.left = q.bottom = -1.3; q.right = q.top = 1.3; q.near = .5; q.far = 8; l.shadow.normalBias = .02; l.shadow.bias = -.0006; l.shadow.radius = 1; s.add(l, l.target);
      const gr = new THREE.Mesh(new THREE.PlaneGeometry(6, 6).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ color: 0x1b3a22, opacity: .35 })); gr.receiveShadow = true; s.add(gr); return { g, s, l, gr, mix: new THREE.AnimationMixer(g.scene) }; })();
    const [x, y, vw, vh] = it.vp; const cam = new THREE.PerspectiveCamera(it.fov ?? 14, vw / vh, .1, 60); const az = (it.az ?? 0) * Math.PI / 180, el = (it.el ?? 4) * Math.PI / 180, d = it.d ?? 7, t = new THREE.Vector3(...(it.at ?? [0, .72, 0]));
    cam.position.set(t.x + d * Math.sin(az) * Math.cos(el), t.y + d * Math.sin(el), t.z + d * Math.cos(az) * Math.cos(el)); cam.lookAt(t);
    const la = az + (it.lightRel ?? -40) * Math.PI / 180; if (it.fixedLight) c.l.position.set(...(it.fixedLight as [number, number, number])); else c.l.position.set(Math.sin(la) * 3, 3.2, Math.cos(la) * 3);
    c.gr.visible = it.ground !== false;
    c.mix.stopAllAction(); if (it.anim) { const a = c.mix.clipAction(THREE.AnimationClip.findByName(c.g.animations, it.anim)); a.play(); c.mix.setTime(it.t ?? 0); }
    for (const k in c.g.clubs) c.g.clubs[k].visible = !!it.anim && k === (it.club ?? 'driver'); c.g.ball.visible = !!it.ball; if (it.ball) c.g.ball.position.set(it.ball[0], it.ball[2], -it.ball[1]);
    if (!it.anim) c.s.traverse((m: any) => { if (m.morphTargetDictionary && m.morphTargetInfluences) { m.morphTargetInfluences.fill(0); for (const k in it.face ?? {}) if (k in m.morphTargetDictionary) m.morphTargetInfluences[m.morphTargetDictionary[k]] = it.face[k]; } }); c.s.traverse((m: any) => { if (m.material?.uniforms?.uMono) m.material.uniforms.uMono.value = it.mono ? 1 : 0; });
    r.setViewport(x, h - y - vh, vw, vh); r.setScissor(x, h - y - vh, vw, vh); r.setScissorTest(true); res.set(vw, vh); r.render(c.s, cam);
  }
  return Object.values(cache).map((c: any) => r.info.render.triangles);
};
(window as any).ready = true;
