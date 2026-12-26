// Lower-detail versions and compression. Simplification only drops vertices, so weights, uv seams and face shapes survive intact.
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { simplifyPrimitive, weld, prune, dedup, meshopt, resample, quantize } from '@gltf-transform/functions'; import { MeshoptSimplifier, MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer'; import fs from 'fs';
await MeshoptSimplifier.ready; await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const tris = d => d.getRoot().listMeshes().flatMap(m => m.listPrimitives()).reduce((a, p) => a + p.getIndices().getCount() / 3, 0);
const stats = {}; fs.mkdirSync('public/game', { recursive: true }); fs.mkdirSync('public/viewer', { recursive: true });
for (const n of ['nalu', 'kimo', 'theo', 'mika']) { stats[n] = [];
  for (const [i, ratio, error] of [[0, 1, 0], [1, .42, .006], [2, .16, .03]]) {
    const d = await io.read(`public/models/${n}.glb`); if (i) for (const a of d.getRoot().listAnimations()) a.dispose(); else await d.transform(resample());
    await d.transform(weld()); const all = tris(d), face = d.getRoot().listMeshes().find(m => m.getName() === 'Face').listPrimitives()[0].getIndices().getCount() / 3; const want = i ? all * ratio : Math.min(all, 19900), k = (want - (i < 2 ? face : 0)) / (all - face); // the face keeps every vertex: shapes that are folded flat at rest must survive
    for (const m of d.getRoot().listMeshes()) if (m.getName() !== 'Face' && k < 1) for (const p of m.listPrimitives()) simplifyPrimitive(p, { simplifier: MeshoptSimplifier, ratio: k, error: i ? error : .002 });
    await d.transform(dedup(), prune({ keepAttributes: true, keepLeaves: true }), quantize({ quantizePosition: 14, quantizeNormal: 10 })); fs.writeFileSync(`public/viewer/${n}_lod${i}.glb`, await io.writeBinary(d)); // no decoder needed
    await d.transform(meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 14, quantizeNormal: 10 })); const b = await io.writeBinary(d); fs.writeFileSync(`public/game/${n}_lod${i}.glb`, b); stats[n].push({ tris: tris(d), kb: Math.round(b.length / 1024) }); } }
for (const k of ['driver', 'iron', 'wedge', 'putter']) { const d = await io.read(`public/models/club_${k}.glb`); await d.transform(prune({ keepAttributes: true, keepLeaves: true }), quantize()); fs.writeFileSync(`public/viewer/club_${k}.glb`, await io.writeBinary(d)); await d.transform(meshopt({ encoder: MeshoptEncoder, level: 'high' })); fs.writeFileSync(`public/game/club_${k}.glb`, await io.writeBinary(d)); }
for (const n of ['nalu', 'kimo', 'theo', 'mika']) for (const o of ['game', 'viewer']) fs.copyFileSync(`public/models/${n}.json`, `public/${o}/${n}.json`);
fs.writeFileSync('public/game/stats.json', JSON.stringify(stats)); console.log(JSON.stringify(stats)); 
