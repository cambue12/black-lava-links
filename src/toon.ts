import * as THREE from 'three';
/** Flat palette workflow: colours are authored in sRGB and written to the screen untouched. */
export function flatColour(r: THREE.WebGLRenderer) { THREE.ColorManagement.enabled = false; r.outputColorSpace = THREE.LinearSRGBColorSpace; r.toneMapping = THREE.NoToneMapping; }
export const INK = new THREE.Color(0x1a141c);
const VERT = /* glsl */`
attribute vec4 _tint; varying vec4 vTint; varying vec3 vN; varying vec3 vView;
#include <common>
#include <color_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#ifdef USE_TEX
varying vec2 vUvT;
#endif
uniform float uTime; uniform vec2 uWind; uniform vec4 uBlast;
void main(){
  #include <color_vertex>
  #include <beginnormal_vertex>
  #include <morphinstance_vertex>
  #include <morphnormal_vertex>
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <defaultnormal_vertex>
  #include <begin_vertex>
  #include <morphtarget_vertex>
  #include <skinning_vertex>
  #ifdef SWAY
  { float ph=instanceMatrix[3].x*.7+instanceMatrix[3].z*.5; float k=max(0.,transformed.y); transformed.xz+=(uWind*.35+vec2(sin(uTime*1.3+ph),cos(uTime*1.1+ph))*(.25+length(uWind)*.35))*k*k*float(SWAY); if(uBlast.w>.01){ vec2 bd=instanceMatrix[3].xz-uBlast.xy; float bl=length(bd); float bw=exp(-pow((bl-uBlast.z)/1.1,2.))*uBlast.w; vec3 ld=transpose(mat3(instanceMatrix))*vec3(bd.x,0.,bd.y)/max(bl,.2); transformed.xz+=normalize(ld.xz+1e-4)*bw*min(k*k*float(SWAY),.05); } }
  #endif
  #include <project_vertex>
  #include <worldpos_vertex>
  #include <shadowmap_vertex>
  vTint=_tint; vN=normalize(transformedNormal); vView=-mvPosition.xyz;
  #ifdef USE_TEX
  vUvT=uv;
  #endif
}`;
const FRAG = /* glsl */`
#include <common>
#include <packing>
#include <color_pars_fragment>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
varying vec4 vTint; varying vec3 vN; varying vec3 vView;
uniform float uFade; uniform float uFlat; uniform float uMono; uniform vec4 uFlash; uniform vec3 uSun;
#ifdef USE_TEX
uniform sampler2D map; varying vec2 vUvT;
#endif
void main(){
  if(uFade>.01) { float dq=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))); if(dq<uFade) discard; }
  vec3 base=vColor.rgb;
  #ifdef USE_TEX
  base*=texture2D(map,vUvT).rgb;
  #endif
  vec3 N=normalize(vN); vec3 L=directionalLights[0].direction;
  #ifdef DOUBLE_SIDED
  if(!gl_FrontFacing) N=-N;
  #endif
  float nl=dot(N,L); float w=fwidth(nl)*.8+.004;
  float lit=smoothstep(.04-w,.04+w,nl);
  bool face=vTint.a>.008&&vTint.a<.03; if(!face) lit*=smoothstep(.45,.55,getShadowMask()); // faces stay clear of hair shadows
  vec3 V=normalize(vView); vec3 H=normalize(L+V);
  float s=dot(N,H); float sw=fwidth(s)+.0015;
  float hi=vTint.a>.04?smoothstep(-sw,sw,s-(1.-.09*vTint.a))*lit:0.;
  vec3 c=mix(base*vTint.rgb,base,max(lit,uFlat));
  c=mix(c,c+(vec3(1.)-c)*.42,hi);
  #ifdef RICH
  { bool skin=vTint.r-vTint.g>.15; float hw=face?.13:.17; float half_=lit*(1.-smoothstep(hw-w,hw+w,nl)); c=mix(c,skin?base*vec3(.955,.835,.79):mix(base*vTint.rgb,base,.58),half_*(1.-uFlat));
    float f=1.-dot(N,V), rw=fwidth(f)+.004; float rim=smoothstep(.70-rw,.70+rw,f)*smoothstep(.0,.35,nl)*step(vTint.r,.995); c=mix(c,c+(vec3(1.)-c)*.34,rim*(face?.0:1.)); }
  #endif
  c*=uSun; c=mix(c,uFlash.rgb,uFlash.a);
  gl_FragColor=vec4(mix(c,vec3(.1,.08,.11),uMono),1.);
}`;
const INKV = /* glsl */`
#undef FLIP_SIDED
attribute float _ink; uniform float uWidth; uniform float uMin; uniform vec2 uRes; varying float vk; uniform float uTime; uniform vec2 uWind; uniform vec4 uBlast;
#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
void main(){
  #include <beginnormal_vertex>
  #include <morphinstance_vertex>
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <defaultnormal_vertex>
  #include <begin_vertex>
  #include <morphtarget_vertex>
  #include <skinning_vertex>
  #ifdef SWAY
  { float ph=instanceMatrix[3].x*.7+instanceMatrix[3].z*.5; float k=max(0.,transformed.y); transformed.xz+=(uWind*.35+vec2(sin(uTime*1.3+ph),cos(uTime*1.1+ph))*(.25+length(uWind)*.35))*k*k*float(SWAY); if(uBlast.w>.01){ vec2 bd=instanceMatrix[3].xz-uBlast.xy; float bl=length(bd); float bw=exp(-pow((bl-uBlast.z)/1.1,2.))*uBlast.w; vec3 ld=transpose(mat3(instanceMatrix))*vec3(bd.x,0.,bd.y)/max(bl,.2); transformed.xz+=normalize(ld.xz+1e-4)*bw*min(k*k*float(SWAY),.05); } }
  #endif
  #include <project_vertex>
  vec2 n=normalize((projectionMatrix*vec4(normalize(transformedNormal),0.)).xy+1e-6);
  float d=-mvPosition.z; float k=uZ>.02?step(.01,_ink):_ink*step(.05,_ink); float px=uWidth*k*projectionMatrix[1][1]/d*uRes.y*.5; // world width -> pixels
  px=clamp(px,uMin*step(.01,k),uRes.y*.012);
  float nz=length((normalMatrix*objectNormal).xy);
  gl_Position.xy+=n*px*2./uRes*gl_Position.w*smoothstep(0.,.25,nz);
  vec4 back=projectionMatrix*vec4(mvPosition.xyz*(1.+uZ/d),1.); gl_Position.z=back.z/back.w*gl_Position.w; // sit slightly behind the surface
}`.replace('uniform float uWidth;', 'uniform float uWidth; uniform float uZ;');
const INKF = `uniform vec3 uInk; uniform float uFade; void main(){ if(uFade>.01) { float dq=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))); if(dq<uFade) discard; } gl_FragColor=vec4(uInk,1.); }`;
export const res = new THREE.Vector2(1, 1);
export const shared = { time: { value: 0 }, wind: { value: new THREE.Vector2() }, sun: { value: new THREE.Color(1, 1, 1) }, blast: { value: new THREE.Vector4(0, 0, 0, 0) } };
const mk = (o: THREE.ShaderMaterialParameters) => new THREE.ShaderMaterial(o);
export function toonMaterial(map?: THREE.Texture | null, double = false, layer = 0, defs: Record<string, any> = {}) {
  const m = mk({ vertexShader: VERT, fragmentShader: FRAG, lights: true, vertexColors: true, side: double ? THREE.DoubleSide : THREE.FrontSide, defines: { ...(map ? { USE_TEX: '' } : {}), ...defs },
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.lights, { uFade: { value: 0 }, uFlat: { value: 0 }, uMono: { value: 0 }, map: { value: null }, uFlash: { value: new THREE.Vector4(1, 1, 1, 0) } }]) }); m.uniforms.uTime = shared.time; m.uniforms.uWind = shared.wind; m.uniforms.uBlast = shared.blast; m.uniforms.uSun = shared.sun;
  if (map) { map.colorSpace = THREE.NoColorSpace; map.anisotropy = 8; m.uniforms.map.value = map; }
  if (layer) { m.polygonOffset = true; m.polygonOffsetFactor = -layer; m.polygonOffsetUnits = -layer; }
  return m;
}
/** outer=true draws only outside the character's own stencil, so the silhouette is thick while inner lines stay fine. */
export function inkMaterial(width: number, outer: boolean, id: number, defs: Record<string, any> = {}) {
  const m = mk({ vertexShader: INKV, fragmentShader: INKF, side: THREE.BackSide, defines: defs, uniforms: { uTime: shared.time, uWind: shared.wind, uWidth: { value: width }, uFade: { value: 0 }, uMin: { value: outer ? 1.2 : .5 }, uRes: { value: res }, uInk: { value: INK }, uZ: { value: outer ? .03 : .010 } } });
  if (outer) { m.stencilWrite = true; m.stencilRef = id; m.stencilFunc = THREE.NotEqualStencilFunc; m.stencilZPass = m.stencilFail = m.stencilZFail = THREE.KeepStencilOp; }
  return m;
}
export function stencil(m: THREE.Material, id: number) { m.stencilWrite = true; m.stencilRef = id; m.stencilFunc = THREE.AlwaysStencilFunc; m.stencilZPass = THREE.ReplaceStencilOp; }
let nextId = 1;
/** glTF stores linear colour; go back to authored sRGB bytes once per geometry. */
export function srgbColours(g: THREE.BufferGeometry) { const c = g.getAttribute('color'); if (!c || g.userData.srgb) return; const a = new Uint8Array(c.count * 3); for (let i = 0; i < c.count; i++) for (let k = 0; k < 3; k++) { const x = c.getComponent(i, k); a[i * 3 + k] = Math.round(255 * (x <= .0031308 ? x * 12.92 : 1.055 * Math.pow(x, 1 / 2.4) - .055)); } g.setAttribute('color', new THREE.BufferAttribute(a, 3, true)); g.userData.srgb = true; }
/** Convert a loaded GLB into the inked look. */
export function inkify(root: THREE.Object3D, { inner = .0042, outer = .0122 } = {}) {
  const id = nextId++ % 255 || 1; const meshes: THREE.Mesh[] = []; root.traverse(o => { if ((o as THREE.Mesh).isMesh) meshes.push(o as THREE.Mesh); });
  for (const m of meshes) {
    const g = m.geometry; const src = m.material as THREE.MeshStandardMaterial;
    const c = g.getAttribute('color'); if (c && !g.userData.srgb) { // glTF stores linear; go back to authored sRGB
      const a = new Uint8Array(c.count * 3); for (let i = 0; i < c.count; i++) for (let k = 0; k < 3; k++) { const x = c.getComponent(i, k); a[i * 3 + k] = Math.round(255 * (x <= .0031308 ? x * 12.92 : 1.055 * Math.pow(x, 1 / 2.4) - .055)); }
      g.setAttribute('color', new THREE.BufferAttribute(a, 3, true)); g.userData.srgb = true; }
    const face = m.name.startsWith('Face');
    const mat = toonMaterial(src.map, src.side === THREE.DoubleSide, face ? 1 : 0); stencil(mat, id); m.material = mat; m.castShadow = !face; m.receiveShadow = true; m.frustumCulled = false;
    if (face) { m.renderOrder = 1; continue; }
    for (const out of [false, true]) {
      const im = inkMaterial(out ? outer : inner, out, id); let k: THREE.Mesh;
      if ((m as THREE.SkinnedMesh).isSkinnedMesh) { const s = new THREE.SkinnedMesh(g, im); s.bind((m as THREE.SkinnedMesh).skeleton, (m as THREE.SkinnedMesh).bindMatrix); k = s; } else k = new THREE.Mesh(g, im);
      k.name = m.name + (out ? '_outer' : '_inner'); k.morphTargetInfluences = m.morphTargetInfluences; k.morphTargetDictionary = m.morphTargetDictionary; k.frustumCulled = false; k.renderOrder = out ? 5 : 2; m.parent!.add(k); k.position.copy(m.position); k.quaternion.copy(m.quaternion); k.scale.copy(m.scale);
    }
  }
  return meshes;
}
