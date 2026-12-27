/** Living gold for the secret club: a slow sheen that travels along it, hard glints, and a soft halo that breathes. */
import * as THREE from 'three'; import { shared } from '../toon';
const fade = 'if(uFade>.01){ float dq=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))); if(dq<uFade) discard; }';
export function goldMaterial() {
  return new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { t: shared.time, uFade: { value: 0 } }, vertexShader: 'varying vec3 n,v,o; void main(){ o=position; n=normalize(normalMatrix*normal); vec4 m=modelViewMatrix*vec4(position,1.); v=normalize(-m.xyz); gl_Position=projectionMatrix*m; }',
    fragmentShader: `varying vec3 n,v,o; uniform float t,uFade; float h(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.x+p.y)*p.z); }
void main(){ ${fade} vec3 N=normalize(n); if(dot(N,v)<0.) N=-N; float f=dot(N,v); vec3 r=reflect(-v,N); float e=r.y*.5+.5+.18*sin(r.x*5.+t*1.3);
 vec3 c=mix(vec3(.78,.40,.05),vec3(1.,.70,.10),smoothstep(.20,.32,e)); c=mix(c,vec3(1.,.86,.30),smoothstep(.52,.60,e)); c=mix(c,vec3(1.,.97,.70),smoothstep(.78,.84,e));
 float s=fract((o.y*1.1+o.z*.6+o.x*.6)-t*.55); float b=smoothstep(.0,.05,s)*smoothstep(.20,.12,s); c=mix(c,vec3(1.,1.,.90),b*.85);
 vec3 q=floor(o*95.); float g=h(q+floor(t*5.)); c=mix(c,vec3(1.),step(.972,g)); c+=vec3(1.,.80,.30)*pow(1.-f,2.5)*.55; gl_FragColor=vec4(min(c,vec3(1.)),1.); }` });
}
/** drawn over the same shape, swollen a little */
export function haloMaterial(w = .020) {
  return new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: shared.time, w: { value: w }, uFade: { value: 0 } }, vertexShader: 'uniform float t,w; varying vec3 n,v; void main(){ float k=w*(1.+.35*sin(t*3.1)); n=normalize(normalMatrix*normal); vec4 m=modelViewMatrix*vec4(position+normal*k,1.); v=normalize(-m.xyz); gl_Position=projectionMatrix*m; }',
    fragmentShader: `varying vec3 n,v; uniform float t,uFade; void main(){ ${fade} float f=abs(dot(normalize(n),v)); float a=smoothstep(.0,.9,f); gl_FragColor=vec4(vec3(1.,.72,.18)*a*(.50+.14*sin(t*3.1)),1.); }` });
}
/** a glow that always faces the camera, for the head of the club and the ball */
export function flare(col = '#ffc93a') { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex(), color: col, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); m.renderOrder = 7; return m; }
let T: THREE.Texture | null = null; const tex = () => { if (T) return T; const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d')!, r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,255,255,.95)'); r.addColorStop(.22, 'rgba(255,240,190,.55)'); r.addColorStop(1, 'rgba(255,200,80,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); return T = new THREE.CanvasTexture(c); };
