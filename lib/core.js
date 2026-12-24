// core.js: NS oyun motoru (çizim, ışık efektleri, parçacık, ses, kontrol)
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const damp = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt));
export const smooth = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export const rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
export const pick = a => a[Math.floor(Math.random() * a.length)];
export const angDiff = (a, b) => { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return d; };
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const $ = s => document.querySelector(s);
// Android uygulamasında (NSKabuk) kayıt telefona da yazılır, tarayıcı deposu silinse bile durur
const KB = window.NSKabuk;
export const store = {
  get(k, d) { try { const v = KB?.oku(k) ?? localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { const s = JSON.stringify(v); try { KB?.yaz(k, s); } catch { /* telefon yazamadı */ } try { localStorage.setItem(k, s); } catch { /* kayıt kapalı */ } },
  del(k) { try { KB?.sil(k); } catch { /* yok */ } try { localStorage.removeItem(k); } catch { /* kapalı */ } }
};
// tekrarlanabilir rastgele sayı
export const seeded = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

/* ---------- Bütün malzemelerin paylaştığı değerler ---------- */
export const G = {
  uTime: { value: 0 },
  uSunDir: { value: new THREE.Vector3(0, 1, 0) },
  uFogSun: { value: new THREE.Color(1, 0.8, 0.5) },
  uIslak: { value: 0 }, uYag: { value: 0 }, uRz: { value: .5 }, // yer ıslaklığı, yağmur, rüzgâr
  uFogP: { value: new THREE.Vector4(0, 0.02, 0.01, 1) } // taban yüksekliği, seyrelme, yoğunluk, üst sınır
};
const C = THREE.ShaderChunk;
C.fog_pars_vertex = `#ifdef USE_FOG
varying vec3 vFogDir;
#endif`;
C.fog_vertex = `#ifdef USE_FOG
vFogDir = (vec4(mvPosition.xyz, 0.) * viewMatrix).xyz;
#endif`;
C.fog_pars_fragment = `#ifdef USE_FOG
uniform vec3 fogColor; uniform float uIslak; varying vec3 vFogDir; uniform vec3 uFogSun; uniform vec4 uFogP; uniform vec3 uSunDir;
#ifdef FOG_EXP2
uniform float fogDensity;
#else
uniform float fogNear; uniform float fogFar;
#endif
vec3 nsFog(vec3 c){
  float d = length(vFogDir); vec3 rd = vFogDir / max(d, 1e-4);
  float k = uFogP.y * rd.y; float h = exp(-max(cameraPosition.y - uFogP.x, -40.) * uFogP.y);
  float opt = uFogP.z * h * (abs(k) > 1e-5 ? (1. - exp(-k * d)) / k : d);
  float f = min(1. - exp(-max(opt, 0.)), uFogP.w);
  float s = pow(max(dot(rd, uSunDir), 0.), 6.);
  return mix(c, mix(fogColor, uFogSun, s), f);
}
#endif`;
C.fog_fragment = `#ifdef USE_FOG
gl_FragColor.rgb = nsFog(gl_FragColor.rgb);
#endif`;
// yağmurda ıslanan her şey: koyulaşır ve parlar
C.metalnessmap_fragment += `\n#ifdef USE_FOG\nif(uIslak > .001){ float si = uIslak * (1. - metalnessFactor); diffuseColor.rgb *= 1. - .34 * si; roughnessFactor = mix(roughnessFactor, roughnessFactor * .42 + .06, uIslak * .85); }\n#endif`;
THREE.Material.prototype.onBeforeCompile = function (s) { Object.assign(s.uniforms, G); };
// malzemeye ek gölgelendirici kodu takar
export function patch(mat, key, uniforms, fn) {
  mat.onBeforeCompile = s => { Object.assign(s.uniforms, G, uniforms); fn(s); };
  mat.customProgramCacheKey = () => key;
  return mat;
}

/* ---------- Döşenebilir gürültü dokusu: r yumuşak bulut, g hücre, b ince, a beyaz ---------- */
export function noiseTexture(n = 256, seed = 7) {
  const r = seeded(seed), out = new Uint8Array(n * n * 4);
  const grid = (c) => { const g = new Float32Array(c * c); for (let i = 0; i < g.length; i++) g[i] = r(); return g; };
  const val = (g, c, x, y) => {
    const xi = Math.floor(x), yi = Math.floor(y); let fx = x - xi, fy = y - yi; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
    const a = g[(yi % c) * c + xi % c], b = g[(yi % c) * c + (xi + 1) % c], d = g[((yi + 1) % c) * c + xi % c], e = g[((yi + 1) % c) * c + (xi + 1) % c];
    return lerp(lerp(a, b, fx), lerp(d, e, fx), fy);
  };
  const oct = [4, 8, 16, 32, 64].map(c => [c, grid(c)]), fine = [32, 64, 128].map(c => [c, grid(c)]);
  const cells = 12, pts = Array.from({ length: cells * cells }, () => [r(), r()]);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const u = x / n, v = y / n, i = (y * n + x) * 4; let a = 0, w = .5, s = 0;
    for (const [c, g] of oct) { a += val(g, c, u * c, v * c) * w; s += w; w *= .55; }
    let f = 0, fw = .5, fs = 0; for (const [c, g] of fine) { f += val(g, c, u * c, v * c) * fw; fs += fw; fw *= .6; }
    const cx = Math.floor(u * cells), cy = Math.floor(v * cells); let m = 9;
    for (let j = -1; j < 2; j++) for (let k = -1; k < 2; k++) { const p = pts[((cy + j + cells) % cells) * cells + (cx + k + cells) % cells]; const dx = cx + k + p[0] - u * cells, dy = cy + j + p[1] - v * cells; m = Math.min(m, dx * dx + dy * dy); }
    out[i] = clamp((a / s - .5) * 1.7 + .5) * 255; out[i + 1] = clamp(Math.sqrt(m)) * 255; out[i + 2] = clamp((f / fs - .5) * 1.6 + .5) * 255; out[i + 3] = r() * 255;
  }
  const t = new THREE.DataTexture(out, n, n, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true;
  return t;
}

/* ---------- Dosya yükleme ---------- */
const b64 = s => { const a = atob(s), b = new Uint8Array(a.length); for (let i = 0; i < a.length; i++) b[i] = a.charCodeAt(i); return b; };
export const ac = async s => new Uint8Array(await new Response(new Blob([b64(s)]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
async function glbAc(d) { // kayıpsız küçültülmüş model: fark + bayt düzlemi + deflate
  if (d.b) return b64(d.b).buffer; const z = await ac(d.z), j = z.subarray(0, d.J), jp = (j.length + 3) & ~3, bn = (d.n + 3) & ~3, O = new Uint8Array(28 + jp + bn), D = new DataView(O.buffer); D.setUint32(0, 0x46546C67, true); D.setUint32(4, 2, true); D.setUint32(8, O.length, true); D.setUint32(12, jp, true); D.setUint32(16, 0x4E4F534A, true); O.fill(32, 20, 20 + jp); O.set(j, 20); D.setUint32(20 + jp, bn, true); D.setUint32(24 + jp, 0x004E4942, true);
  const base = 28 + jp, m = d.m; let p = d.J; for (let i = 0; i < m.length; i += 5) { const o = base + m[i], st = m[i + 1], c = m[i + 2], k = m[i + 3], s = m[i + 4], kc = k * c; for (let q = 0; q < k; q++) { let v = 0, a = p + q * c, w = o + q * s; for (let e = 0; e < c; e++, a++, w += st) { let x = z[a]; if (s > 1) { x |= z[a + kc] << 8; if (s > 2) x |= z[a + kc * 2] << 16 | z[a + kc * 3] << 24; } v = (v + ((x >>> 1) ^ -(x & 1))) | 0; O[w] = v; if (s > 1) { O[w + 1] = v >> 8; if (s > 2) { O[w + 2] = v >> 16; O[w + 3] = v >> 24; } } } } p += kc * s; } return O.buffer;
}
export class Assets {
  constructor() { this.t = {}; this.g = {}; this.b = {}; this.j = {}; }
  // list: [ad, yol, bayt]
  async load(list, onp) {
    const total = list.reduce((s, a) => s + (a[2] || 5e4), 0), got = {}; const up = () => onp(clamp(Object.values(got).reduce((a, b) => a + b, 0) / total));
    const one = async ([k, u, size = 5e4]) => {
      const ext = u.split('.').pop();
      if (/jpg|png|webp/.test(ext)) {
        const tx = await new THREE.TextureLoader().loadAsync(u); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.anisotropy = 4; tx.flipY = false; tx.needsUpdate = true; this.t[k] = tx;
      } else {
        const r = await fetch(u); if (!r.ok) throw new Error(u + ' ' + r.status);
        const rd = r.body.getReader(), parts = []; let n = 0;
        for (; ;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; got[k] = Math.min(n, size); up(); }
        const buf = await new Blob(parts).arrayBuffer();
        if (u.endsWith('.glb.json')) this.g[k] = await new GLTFLoader().parseAsync(await glbAc(JSON.parse(new TextDecoder().decode(buf))), ''); else if (ext === 'json') this.j[k] = JSON.parse(new TextDecoder().decode(buf)); else this.b[k] = buf;
      }
      got[k] = size; up();
    };
    const q = list.slice(), work = async () => { while (q.length) await one(q.shift()); };
    await Promise.all([work(), work(), work(), work(), work()]);
  }
}

/* ---------- Çizim hattı: HDR sahne, parlama, ışık huzmesi, renk ---------- */
const FS_V = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }`;
const quad = new THREE.Mesh(new THREE.BufferGeometry(), null);
quad.geometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
quad.geometry.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 0, 2, 0, 0, 2]), 2));
quad.frustumCulled = false;
const quadScene = new THREE.Scene(); quadScene.add(quad); quadScene.matrixWorldAutoUpdate = false; const quadCam = new THREE.Camera();
const fsMat = (frag, uniforms, extra = {}) => new THREE.ShaderMaterial({ vertexShader: FS_V, fragmentShader: frag, uniforms, depthTest: false, depthWrite: false, toneMapped: false, ...extra });

export class Post {
  constructor(renderer, o = {}) {
    this.r = renderer; this.o = o; this.mips = o.mips || 6; this.scale = 1; this.rays = o.rays ?? 0;
    const u = n => ({ value: n });
    this.down = fsMat(`varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float thr; uniform float first;
      vec3 s(vec2 o){ vec3 c = texture2D(t, vUv + o * px).rgb; if(first > .5){ c = min(c, vec3(60.)); float l = max(c.r, max(c.g, c.b)); c *= max(l - thr, 0.) / max(l, 1e-4); c /= 1. + l * .12; } return c; }
      void main(){ vec3 c = s(vec2(0.)) * .125 + (s(vec2(-1.,-1.)) + s(vec2(1.,-1.)) + s(vec2(-1.,1.)) + s(vec2(1.,1.))) * .125
        + (s(vec2(-2.,0.)) + s(vec2(2.,0.)) + s(vec2(0.,-2.)) + s(vec2(0.,2.))) * .0625 + (s(vec2(-2.,-2.)) + s(vec2(2.,-2.)) + s(vec2(-2.,2.)) + s(vec2(2.,2.))) * .03125; gl_FragColor = vec4(c, 1.); }`,
      { t: u(null), px: u(new THREE.Vector2()), thr: u(o.threshold ?? 1), first: u(0) });
    this.up = fsMat(`varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float k;
      void main(){ vec3 c = texture2D(t, vUv).rgb * 4.; c += (texture2D(t, vUv + vec2(px.x,0.)).rgb + texture2D(t, vUv - vec2(px.x,0.)).rgb + texture2D(t, vUv + vec2(0.,px.y)).rgb + texture2D(t, vUv - vec2(0.,px.y)).rgb) * 2.;
        c += texture2D(t, vUv + px).rgb + texture2D(t, vUv - px).rgb + texture2D(t, vUv + vec2(px.x,-px.y)).rgb + texture2D(t, vUv + vec2(-px.x,px.y)).rgb; gl_FragColor = vec4(c / 16. * k, 1.); }`,
      { t: u(null), px: u(new THREE.Vector2()), k: u(1) }, { blending: THREE.AdditiveBlending, transparent: true });
    this.ray = fsMat(`varying vec2 vUv; uniform sampler2D t; uniform vec2 sun; uniform float len, decay;
      void main(){ vec2 d = (sun - vUv) * len / 10.; vec3 c = vec3(0.); float w = 1., s = 0.; vec2 p = vUv; for(int i = 0; i < 10; i++){ c += texture2D(t, p).rgb * w; s += w; w *= decay; p += d; } gl_FragColor = vec4(c / s, 1.); }`,
      { t: u(null), sun: u(new THREE.Vector2(.5, .5)), len: u(.5), decay: u(.92) });
    this.u = {
      t: u(null), b: u(null), ry: u(null), bloom: u(o.bloom ?? .6), exposure: u(o.exposure ?? 1), rayK: u(0), rayCol: u(new THREE.Color(1, .85, .6)),
      lift: u(new THREE.Vector3(0, 0, 0)), gamma: u(new THREE.Vector3(1, 1, 1)), gain: u(new THREE.Vector3(1, 1, 1)), sat: u(1.05), con: u(1.04), vig: u(.35), grain: u(.035), ca: u(0), time: u(0),
      kes: u(new THREE.Vector4(0, 0, 0, 0)), tint: u(new THREE.Vector4(0, 0, 0, 0)), edge: u(new THREE.Vector4(0, 0, 0, 0)), asp: u(1), dark: u(0), hot: u(new THREE.Vector4(.5, .5, 0, 0)), blur: u(0),
      shock: u([new THREE.Vector4(), new THREE.Vector4(), new THREE.Vector4()]), toneMappingExposure: u(1)
    };
    this.comp = fsMat(`varying vec2 vUv; uniform sampler2D t, b, ry; uniform float bloom, exposure, rayK, sat, con, vig, grain, ca, time, asp, dark, blur; uniform vec3 rayCol, lift, gamma, gain; uniform vec4 tint, edge, hot, kes; uniform vec4 shock[3];
      // düşük çözünürlüğü keskin büyüt (Catmull-Rom, taşma kırpılır)
      vec3 al(vec2 uv){ if(kes.z < .5) return texture2D(t, uv).rgb; vec2 q = uv * kes.xy, p = floor(q - .5) + .5, f = q - p, px = 1. / kes.xy; vec2 w0 = f * (-.5 + f * (1. - .5 * f)), w1 = 1. + f * f * (-2.5 + 1.5 * f), w2 = f * (.5 + f * (2. - 1.5 * f)), w3 = f * f * (-.5 + .5 * f), w = w1 + w2, a = (p - 1.) * px, b2 = (p + w2 / w) * px, d = (p + 2.) * px;
        vec3 o = texture2D(t, b2).rgb, k0 = texture2D(t, vec2(b2.x, a.y)).rgb, k1 = texture2D(t, vec2(a.x, b2.y)).rgb, k2 = texture2D(t, vec2(d.x, b2.y)).rgb, k3 = texture2D(t, vec2(b2.x, d.y)).rgb; float wo = w.x * w.y, a0 = w.x * w0.y, a1 = w0.x * w.y, a2 = w3.x * w.y, a3 = w.x * w3.y; vec3 r = (o * wo + k0 * a0 + k1 * a1 + k2 * a2 + k3 * a3) / (wo + a0 + a1 + a2 + a3); return clamp(r, min(o, min(min(k0, k1), min(k2, k3))), max(o, max(max(k0, k1), max(k2, k3)))); }
      vec3 aces(vec3 x){ const mat3 a = mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777), b2 = mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);
        x = a * x; x = (x * (x + .0245786) - .000090537) / (x * (.983729 * x + .4329510) + .238081); return clamp(b2 * x, 0., 1.); }
      ${THREE.ShaderChunk.tonemapping_pars_fragment}
      float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233)) + time * 7.13) * 43758.5453); }
      void main(){ vec2 uv = vUv, c0 = uv - .5;
        for(int i = 0; i < 3; i++){ vec4 s = shock[i]; if(s.w > .0001){ vec2 d = (uv - s.xy) * vec2(asp, 1.); float l = length(d); float w = smoothstep(.065, 0., abs(l - s.z)) * smoothstep(.04, .20, l); uv -= d / max(l, .001) * w * s.w / vec2(asp, 1.); } }
        vec3 c; float k = ca * dot(c0, c0);
        if(k > .00002){ c = vec3(texture2D(t, uv + c0 * k).r, texture2D(t, uv).g, texture2D(t, uv - c0 * k).b); } else c = al(uv);
        if(blur > .001){ vec3 a = c; for(int i = 1; i < 6; i++) a += texture2D(t, uv - c0 * blur * float(i) / 5.).rgb; c = mix(c, a / 6., smoothstep(.02, .22, dot(c0, c0))); }
        if(dark > .001){ vec2 hd = (uv - hot.xy) * vec2(asp, 1.); float g = exp(-dot(hd, hd) * hot.z); c *= mix(1., mix(.012, .5, g), dark) * mix(vec3(1.), vec3(.62, 1., .5), dark * .75); }
        c += texture2D(b, uv).rgb * bloom * mix(1., .5, dark); c += texture2D(ry, uv).rgb * rayCol * rayK;
        c *= exposure; float v = 1. - vig * smoothstep(.12, .75, dot(c0 * vec2(1.05, 1.), c0) * 1.9); c *= v;
        c = AgXToneMapping(c * 1.12); c = pow(max(c * gain + lift * (1. - c), 0.), 1. / gamma);
        c = mix(c, edge.rgb, edge.a * smoothstep(.1, .5, dot(c0, c0) * 1.6)); c = mix(c, tint.rgb, tint.a);
        c = pow(max(c, 0.), vec3(1. / 2.2)); { float l = dot(c, vec3(.2126, .7152, .0722)); c = max(mix(vec3(l), c, sat * 1.20), 0.); c = pow(c, vec3(1.28 * con)); c = c * (1.06 - .06 * c); }
        c += (h(vUv * 917.) - .5) * grain; gl_FragColor = vec4(c, 1.); }`, this.u);
    this.shocks = []; this.sun = null; this.sunVis = 1;
  }
  setSize(w, h) {
    const W = Math.max(64, Math.round(w * this.scale)), H = Math.max(64, Math.round(h * this.scale)); const sm = this.o.samples ?? 4; if (this.W === W && this.H === H && this.sm === sm) return; this.W = W; this.H = H; this.sm = sm;
    this.dispose(); const T = THREE.HalfFloatType, base = { type: T, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
    this.main = new THREE.WebGLRenderTarget(W, H, { ...base, samples: this.o.samples ?? 4 }); this.m = [];
    let mw = W, mh = H; for (let i = 0; i < this.mips; i++) { mw = Math.max(2, mw >> 1); mh = Math.max(2, mh >> 1); this.m.push(new THREE.WebGLRenderTarget(mw, mh, { ...base, depthBuffer: false })); if (mw < 8 || mh < 8) break; }
    if (this.rays) this.rt = [0, 1].map(() => new THREE.WebGLRenderTarget(Math.max(2, W >> 2), Math.max(2, H >> 2), { ...base, depthBuffer: false }));
    this.u.asp.value = W / H;
  }
  dispose() { this.main?.dispose(); this.m?.forEach(a => a.dispose()); this.rt?.forEach(a => a.dispose()); }
  pass(mat, target) { quad.material = mat; this.r.setRenderTarget(target); this.r.render(quadScene, quadCam); }
  shock(world, cam, power = .06, speed = .9) { const p = world.clone().project(cam); if (p.z < 1) this.shocks.push({ x: p.x * .5 + .5, y: p.y * .5 + .5, r: .07, k: power, v: speed }); if (this.shocks.length > 3) this.shocks.shift(); }
  // passes: [[sahne, kamera, derinliğiTemizle], ...]
  render(passes, dt) {
    const r = this.r; r.autoClear = false; r.setRenderTarget(this.main); r.clear();
    passes.forEach(([s, c, clr]) => { if (clr) r.clearDepth(); r.render(s, c); });
    const m = this.m; let src = this.main;
    for (let i = 0; i < m.length; i++) { this.down.uniforms.t.value = src.texture; this.down.uniforms.px.value.set(1 / src.width, 1 / src.height); this.down.uniforms.first.value = i ? 0 : 1; this.pass(this.down, m[i]); src = m[i]; }
    if (this.rays && this.sun && this.sunVis > .01) {
      const p = this.sun, q = this.ray.uniforms; q.sun.value.set(p.x, p.y); q.t.value = m[0].texture; q.len.value = .85; this.pass(this.ray, this.rt[0]); q.t.value = this.rt[0].texture; q.len.value = .12; q.decay.value = .98; this.pass(this.ray, this.rt[1]); q.decay.value = .92;
      this.u.ry.value = this.rt[1].texture; this.u.rayK.value = this.rays * this.sunVis;
    } else { this.u.rayK.value = 0; this.u.ry.value = m[m.length - 1].texture; }
    for (let i = m.length - 1; i > 0; i--) { this.up.uniforms.t.value = m[i].texture; this.up.uniforms.px.value.set(1 / m[i].width, 1 / m[i].height); this.up.uniforms.k.value = i === m.length - 1 ? .9 : .85; this.pass(this.up, m[i - 1]); }
    this.shocks.forEach(s => { s.r += s.v * dt; s.k *= Math.exp(-3.2 * dt); }); this.shocks = this.shocks.filter(s => s.k > .001);
    for (let i = 0; i < 3; i++) { const s = this.shocks[i]; if (s) this.u.shock.value[i].set(s.x, s.y, s.r, s.k); else this.u.shock.value[i].set(0, 0, 0, 0); }
    this.u.t.value = this.main.texture; this.u.b.value = m[0].texture; { const c = r.domElement; this.u.kes.value.set(this.main.width, this.main.height, c.width > this.main.width * 1.04 ? 1 : 0, 0); } this.u.time.value = (this.u.time.value + dt) % 10; this.pass(this.comp, null);
  }
}

/* ---------- Parçacıklar: tek çizimde kıvılcım, duman, parıltı ---------- */
export class Particles {
  constructor(max, noise) {
    this.max = max; this.i = 0; const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    this.a = {}; for (const [n, s] of [['iP', 4], ['iV', 4], ['iA', 4], ['iB', 4], ['iC', 4], ['iD', 4]]) { const b = new THREE.InstancedBufferAttribute(new Float32Array(max * s), s); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, b); this.a[n] = b; }
    for (let i = 0; i < max; i++) this.a.iA.array.set([-99, .001, 0, 0], i * 4); g.instanceCount = max; // boş parçacık ölü sayılır (ömür > 0 olmalı, yoksa dev bir kare gibi çizilir)
    const m = new THREE.ShaderMaterial({
      uniforms: { uTime: G.uTime, uN: { value: noise }, uLit: { value: new THREE.Color(1, 1, 1) } }, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, toneMapped: false,
      vertexShader: `attribute vec4 iP, iV, iA, iB, iC, iD; uniform float uTime; varying vec2 vU; varying vec4 vC; varying float vT, vK, vR, vO;
        void main(){ float t = uTime - iA.x, k = t / iA.y; if(t < 0. || k > 1. || iA.y <= 0.){ gl_Position = vec4(2., 2., 2., 1.); return; }
          float e = iB.x > .001 ? (1. - exp(-iB.x * t)) / iB.x : t; vec3 p = iP.xyz + iV.xyz * e; p.y -= .5 * iB.y * t * t; vec3 v = iV.xyz * exp(-iB.x * t); v.y -= iB.y * t; if(iV.w > -900. && p.y < iV.w){ p.y = iV.w + abs(p.y - iV.w) * .25; v.y = 0.; }
          float s = mix(iA.z, iA.w, 1. - (1. - k) * (1. - k)); vec4 mv = viewMatrix * vec4(p, 1.); vU = position.xy; vT = iP.w; vK = k; vR = iB.w;
          if(iB.z > 0.){ vec3 d3 = (viewMatrix * vec4(v, 0.)).xyz; float l = length(d3.xy); vec2 d = l > 1e-4 ? d3.xy / l : vec2(1., 0.); mv.xy += d * position.x * (s + l * iB.z) + vec2(-d.y, d.x) * position.y * s; }
          else { float a = iB.w + k * iB.z * -6.283; float c = cos(a), n = sin(a); mv.xy += mat2(c, n, -n, c) * position.xy * s; }
          vC = mix(iC, iD, k); vO = iD.a; vC.a = iC.a * (vT > 1.5 && vT < 2.5 ? smoothstep(0., .12, k) * (1. - k) : (1. - k * k)); gl_Position = projectionMatrix * mv; }`,
      fragmentShader: `uniform sampler2D uN; uniform vec3 uLit; varying vec2 vU; varying vec4 vC; varying float vT, vK, vR, vO;
        void main(){ float r = length(vU), a = 0.; vec3 c = vC.rgb;
          if(vT < .5){ a = pow(max(1. - r, 0.), 2.2); }
          else if(vT < 1.5){ float y = max(1. - abs(vU.y), 0.), x = max(1. - abs(vU.x), 0.); a = y * y * smoothstep(0., .6, x); c += c * pow(y, 8.) * 1.5; }
          else if(vT < 2.5){ vec2 q = vU * .22 + vec2(vR * 3.7, vR * 9.1); float n = texture2D(uN, q + vK * .06).r * .65 + texture2D(uN, q * 2.3 - vK * .1).r * .35; a = smoothstep(1., .15, r + (n - .5) * 1.1) * smoothstep(.2, .75, n + .28 - vK * .25); c *= uLit * (.72 + .5 * (vU.y * .3 + n)); }
          else if(vT < 3.5){ a = smoothstep(.16, 0., abs(r - .82)); }
          else if(vT < 4.5){ a = step(abs(vU.x) + abs(vU.y) * .8, .8); }
          else { vec2 q = vU * .26 + vec2(vR * 3.7, vR * 9.1 - vK * .22); float n = texture2D(uN, q).r * .6 + texture2D(uN, q * 2.7 - vK * .15).r * .4; a = smoothstep(1., .12, r + (n - .5) * 1.5) * smoothstep(.22, .74, n + .36 - vK * .34); c *= .30 + 1.7 * n * n + .7 * (1. - r) * (1. - vK); }
          a *= vC.a; if(a < .003) discard; gl_FragColor = vec4(c * a, a * vO); }`
    });
    this.mesh = new THREE.Mesh(g, m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 10;
  }
  // type 0 parıltı, 1 kıvılcım, 2 duman, 3 halka, 4 parça, 5 alev ; op 0 ışık gibi eklenir, 1 örter
  emit(p, v, { type = 0, life = 1, s0 = .1, s1 = 0, drag = 0, grav = 0, stretch = 0, c0 = [1, 1, 1], c1 = null, a = 1, op = 0, delay = 0, floor = -1e3, rot } = {}) {
    const i = this.i, j = i * 4, A = this.a; this.i = (i + 1) % this.max; c1 = c1 || c0;
    A.iP.array.set([p.x, p.y, p.z, type], j); A.iV.array.set([v.x, v.y, v.z, floor], j); A.iA.array.set([G.uTime.value + delay, life, s0, s1], j); A.iB.array.set([drag, grav, stretch, rot ?? Math.random() * 6.28], j); A.iC.array.set([c0[0], c0[1], c0[2], a], j); A.iD.array.set([c1[0], c1[1], c1[2], op], j);
    this.lo = Math.min(this.lo ?? i, i); this.hi = Math.max(this.hi ?? i, i);
  }
  burst(n, p, sp, o, dir, spread = 1) { const v = V(); for (let i = 0; i < n; i++) { v.set(rnd(-1, 1), rnd(-1, 1), rnd(-1, 1)).normalize().multiplyScalar(spread); if (dir) v.add(dir); v.multiplyScalar(sp * rnd(.35, 1)); this.emit(p, v, { ...o, life: o.life * rnd(.6, 1.2), s0: o.s0 * rnd(.7, 1.3) }); } }
  flush() { if (this.lo === undefined) return; for (const k in this.a) { const b = this.a[k]; b.clearUpdateRanges(); b.addUpdateRange(this.lo * 4, (this.hi - this.lo + 1) * 4); b.needsUpdate = true; } this.lo = this.hi = undefined; }
}

/* ---------- Ses ---------- */
export class Sound {
  constructor() { this.b = {}; this.vol = store.get('ns-ses', { m: .7, s: 1 }); this.loops = {}; }
  async unlock(bufs) {
    if (this.c) { this.c.resume?.(); return; }
    try {
      this.c = new (window.AudioContext || window.webkitAudioContext)(); this.c.resume?.(); const c = this.c; this.out = c.createDynamicsCompressor(); this.out.threshold.value = -14; this.out.ratio.value = 5; this.out.connect(c.destination);
      this.lp = c.createBiquadFilter(); this.lp.type = 'lowpass'; this.lp.frequency.value = 20000; this.lp.connect(this.out);
      this.sfx = c.createGain(); this.sfx.gain.value = this.vol.s; this.sfx.connect(this.lp); this.mus = c.createGain(); this.mus.gain.value = this.vol.m; this.mus.connect(this.lp);
      await Promise.all(Object.entries(bufs).map(async ([k, v]) => { try { this.b[k] = await c.decodeAudioData(v.slice(0)); } catch { /* bu ses açılamadı */ } }));
      Object.entries(this.want || {}).forEach(([k, o]) => this.music(k, o));
    } catch { this.c = null; }
  }
  setVol(k, v) { this.vol[k] = v; store.set('ns-ses', this.vol); if (this.c) (k === 'm' ? this.mus : this.sfx).gain.value = v; }
  // paket: tek kayıtta çok ses. Başındaki işaret sesi çözücünün kaymasını gösterir
  paket(b, J, on = '', kz = {}) { const d = b.getChannelData(0), r = b.sampleRate; let i = 0; while (i < r * .1 && Math.abs(d[i]) < .15) i++; const k0 = i < r * .1 ? i / r - .030 : 0; for (const k in J) { const L = J[k].map(([a, s]) => { const i = Math.max(0, Math.round((a + k0) * r)), n = Math.min(d.length - i, Math.round(s * r)), q = this.c.createBuffer(1, n, r); q.copyToChannel(d.subarray(i, i + n), 0); return q; }); L.kz = kz[k] || 1; this.b[on + k] = L; } }
  play(n, { vol = 1, rate = 1, pan = 0, jitter = .06, delay = 0, lp = 0, yan = 1 } = {}) {
    let b = this.b[n]; const c = this.c; if (!b || !c) return; if (Array.isArray(b)) { vol *= b.kz; let i = Math.random() * b.length | 0; if (i === b.son && b.length > 1) i = (i + 1) % b.length; b.son = i; b = b[i]; } const s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.playbackRate.value = rate * (1 + rnd(-jitter, jitter)); g.gain.value = vol; s.connect(g); let o = g;
    if (lp && lp < 16000) { const f = c.createBiquadFilter(); f.type = 'lowpass'; f.Q.value = .2; f.frequency.value = lp; o.connect(f); o = f; } if (pan && c.createStereoPanner) { const p = c.createStereoPanner(); p.pan.value = clamp(pan, -1, 1); o.connect(p); o = p; } o.connect(this.sfx); if (yan && this.yk) o.connect(this.yk.in); s.start(c.currentTime + delay); return { s, g };
  }
  // dünyadaki bir noktadan çal: uzaklaştıkça hem kısılır hem boğuklaşır
  at(n, pos, cam, o = {}) { const d = pos.distanceTo(cam.position), ref = o.ref || 12; const v = (o.vol ?? 1) * ref / (ref + d); if (v < .012) return; const l = pos.clone().applyMatrix4(cam.matrixWorldInverse); return this.play(n, { ...o, vol: v, pan: clamp(l.x / (d + 1) * .75, -1, 1), lp: 18000 / (1 + d * d * .0022 + (l.z > 0 ? .5 : 0)) }); }
  // dönen ortam sesi: gerekince açılır, uzun süre susunca bellekten çıkar
  loop(n, vol = 0, rate = 1) {
    const c = this.c; if (!c) return; let l = this.loops[n]; if (!l) { if (vol < .008) return; const b = this.b[n]; if (!b) { const h = this.ham?.[n]; if (h && !h.ac) { h.ac = 1; c.decodeAudioData(h.b.slice(0)).then(b => { this.b[n] = b; h.ac = 0; }).catch(() => {}); } return; } const s = c.createBufferSource(), g = c.createGain(), p = this.dg?.[n]; s.buffer = b; s.loop = true; if (p && b.duration > p + .1) { s.loopStart = .12; s.loopEnd = .12 + p; } g.gain.value = 0; s.connect(g); g.connect(this.sfx); s.start(0, p ? rnd(.12, p) : 0); l = this.loops[n] = { s, g, son: c.currentTime }; }
    const t = c.currentTime; if (vol >= .008) l.son = t; else if (t - l.son > 25) { l.s.stop(); l.g.disconnect(); delete this.loops[n]; if (this.ham?.[n]) delete this.b[n]; return; } l.g.gain.setTargetAtTime(vol, t, .25); l.s.playbackRate.setTargetAtTime(rate, t, .1);
  }
  // kapalı mekân yankısı: sn uzunluk, k pay, bg boğukluk
  yanki(sn, k = .3, bg = 3000) { const c = this.c; if (!c) return; const ad = sn + '|' + k; if (this.yk?.ad === ad) return; if (this.yk) { const e = this.yk; e.out.gain.setTargetAtTime(0, c.currentTime, .3); setTimeout(() => { e.in.disconnect(); e.out.disconnect(); }, 2500); this.yk = null; } if (!sn) return; const r = c.sampleRate, n = Math.round(sn * r), b = c.createBuffer(2, n, r); for (let h = 0; h < 2; h++) { const d = b.getChannelData(h); let y = 0; for (let i = 0; i < n; i++) { const t = i / r, a = Math.exp(-6.2 * t / sn) * Math.min(1, t / .012), g = Math.exp(-2 * Math.PI * bg * Math.exp(-2.2 * t / sn) / r); y = y * g + (Math.random() * 2 - 1) * (1 - g); d[i] = y * a * 3; } for (const [t, a] of [[.019, .5], [.031, .42], [.047, .33], [.068, .26]]) d[Math.round((t + h * .004) * r)] += a; } const cv = c.createConvolver(); cv.buffer = b; const i = c.createGain(), o = c.createGain(); i.connect(cv); cv.connect(o); o.gain.value = k; o.connect(this.lp); this.yk = { in: i, out: o, ad }; }
  music(n, { vol = 1, fade = 1.5 } = {}) {
    if (!this.c || !this.b[n]) { this.want = { [n]: { vol, fade } }; return; } if (this.cur?.n === n) { this.cur.g.gain.setTargetAtTime(vol, this.c.currentTime, fade / 3); return; }
    const c = this.c, s = c.createBufferSource(), g = c.createGain(); s.buffer = this.b[n]; s.loop = true; g.gain.value = 0; g.gain.setTargetAtTime(vol, c.currentTime, fade / 3); s.connect(g); g.connect(this.mus); s.start();
    if (this.cur) { const o = this.cur; o.g.gain.setTargetAtTime(0, c.currentTime, fade / 3); o.s.stop(c.currentTime + fade * 2); } this.cur = { n, s, g };
  }
  muffle(f) { if (this.c) this.lp.frequency.setTargetAtTime(f, this.c.currentTime, .05); }
  pause(p) { if (this.c) p ? this.c.suspend() : this.c.resume(); }
}

/* ---------- Kontrol: klavye, fare, dokunmatik, oyun kolu ---------- */
export class Input {
  // map: { eylem: ['KeyW','M0','T:atk','G0'] }, buttons: [{id,label,x,y,s}]
  constructor(el, { map, buttons = [], stick = true, lock = true, lookSpeed = 1 }) {
    this.el = el; this.map = map; this.d = {}; this.h = {}; this.u = {}; this.look = { x: 0, y: 0 }; this.stick = { x: 0, y: 0 }; this.wheel = 0; this.on = false; this.klasik = 0; this.bas = 0; this.sur = 0; this.tik = null; this.lockWanted = lock; this.speed = lookSpeed; this.sens = store.get('ns-hassas', 1);
    this.touch = matchMedia('(pointer:coarse)').matches; document.body.classList.toggle('touch', this.touch);
    // klasik fare: imleç serbest, sol tık oyuna iletilir, sağ ya da orta tuş basılıyken kamera döner
    const kl = e => { this.mx = e.clientX; this.my = e.clientY; if (!e.buttons) this.tuv = 0; const b = this.tuv && this.on ? e.buttons : 0; this.sur = b & 6 ? 1 : 0; if (b & 1 && !this.bas) this.tik = { x: e.clientX, y: e.clientY }; this.bas = b & 1 ? 1 : 0; };
    const set = t => { if (t !== this.touch) { this.touch = t; document.body.classList.toggle('touch', t); this.onmode?.(t); } };
    addEventListener('keydown', e => { if (e.code === 'Tab' || (this.on && /Space|Arrow|^F[1-4]$/.test(e.code))) e.preventDefault(); if (e.repeat) return; set(false); this.dn(e.code); });
    addEventListener('keyup', e => this.up(e.code)); addEventListener('blur', () => { this.d = {}; this.bas = this.sur = this.tuv = 0; });
    addEventListener('contextmenu', e => { if (!/^(INPUT|TEXTAREA)$/.test(e.target.tagName)) e.preventDefault(); });
    el.addEventListener('wheel', e => { this.wheel += Math.sign(e.deltaY); e.preventDefault(); }, { passive: false });
    this.pt = {}; document.addEventListener('pointerlockchange', () => { if (document.pointerLockElement === el) this.locked = 1; else if (this.locked) { this.locked = 0; if (this.on && !this.touch) this.onunlock?.(); } });
    el.addEventListener('pointerdown', e => {
      if (e.pointerType === 'mouse') { set(false); if (this.klasik) { this.tuv = 1; try { el.setPointerCapture?.(e.pointerId); } catch { /* yakalanmadı */ } kl(e); if (this.on && document.activeElement?.blur) document.activeElement.blur(); return; } if (this.on) this.lock(); this.dn('M' + e.button); this.mx = e.clientX; this.my = e.clientY; return; }
      set(true); if (!this.on) return; el.setPointerCapture?.(e.pointerId); const sb = this.sabit, left = stick && !this.noStick && (sb ? Math.hypot(e.clientX - sb.x, e.clientY - sb.y) < sb.r * 1.6 : this.solak ? e.clientX > innerWidth * .58 : e.clientX < innerWidth * .42) && !Object.values(this.pt).some(p => p.s);
      this.pt[e.pointerId] = { s: left, x: e.clientX, y: e.clientY, x0: left && sb ? sb.x : e.clientX, y0: left && sb ? sb.y : e.clientY, t0: e.timeStamp, R: left && sb ? sb.r * .92 : 52 }; if (left && this.sk && !sb) { this.sk.style.cssText = `display:block;left:${e.clientX}px;top:${e.clientY}px`; this.kn.style.transform = ''; } if (!left) this.dn('TL');
    });
    addEventListener('pointermove', e => {
      if (e.pointerType === 'mouse') { if (this.klasik) { kl(e); if (!this.sur) return; } if (this.on) { this.look.x += clamp(e.movementX, -90, 90) * this.sens * .0022; this.look.y += clamp(e.movementY, -90, 90) * this.sens * .0022; } this.mx = e.clientX; this.my = e.clientY; return; }
      const p = this.pt[e.pointerId]; if (!p) return; if (p.s) { let x = e.clientX - p.x0, y = e.clientY - p.y0; const l = Math.hypot(x, y), R = p.R; if (l > R) { x *= R / l; y *= R / l; } this.stick.x = x / R; this.stick.y = y / R; if (this.kn) this.kn.style.transform = `translate(${x / R * 52}px,${y / R * 52}px)`; } else { this.look.x += (e.clientX - p.x) * this.sens * .0062; this.look.y += (e.clientY - p.y) * this.sens * .0062; } p.x = e.clientX; p.y = e.clientY; this.tx = e.clientX; this.ty = e.clientY;
    });
    const end = e => { if (e.pointerType === 'mouse') { if (this.klasik) kl(e); this.up('M' + e.button); return; } const p = this.pt[e.pointerId]; if (!p) return; if (p.s) { this.stick.x = this.stick.y = 0; if (this.sk) { this.kn.style.transform = ''; if (!this.sabit) this.sk.style.display = 'none'; } } else this.up('TL'); if (e.timeStamp - p.t0 < 260 && Math.hypot(e.clientX - p.x0, e.clientY - p.y0) < 11) this.tik = { x: e.clientX, y: e.clientY }; delete this.pt[e.pointerId]; };
    addEventListener('pointerup', end); addEventListener('pointercancel', end);
    const pad = document.createElement('div'); pad.id = 'pad'; pad.innerHTML = '<div id="stk"><i></i></div>' + buttons.map(b => `<button id="b-${b.id}" class="tb" style="right:${b.x}px;bottom:${b.y}px;width:${b.s}px;height:${b.s}px;font-size:${Math.max(11, b.s * (b.fs || .2))}px"><span>${b.label}</span></button>`).join('');
    document.body.append(pad); this.pad = pad; this.sk = pad.querySelector('#stk'); this.kn = this.sk.firstChild;
    buttons.forEach(b => { const q = pad.querySelector('#b-' + b.id); q.addEventListener('pointerdown', e => { e.preventDefault(); e.stopPropagation(); set(true); q.setPointerCapture?.(e.pointerId); q.classList.add('on'); this.dn('T:' + b.id); this.bt = this.bt || {}; this.bt[e.pointerId] = [e.clientX, e.clientY]; });
      q.addEventListener('pointermove', e => { const l = this.bt?.[e.pointerId]; if (l && b.look) { this.look.x += (e.clientX - l[0]) * this.sens * .0062; this.look.y += (e.clientY - l[1]) * this.sens * .0062; l[0] = e.clientX; l[1] = e.clientY; } });
      const f = e => { q.classList.remove('on'); this.up('T:' + b.id); if (this.bt) delete this.bt[e.pointerId]; }; q.addEventListener('pointerup', f); q.addEventListener('pointercancel', f); });
  }
  lock() { if (this.touch || this.klasik || !this.lockWanted || document.pointerLockElement === this.el) return; try { this.el.requestPointerLock()?.catch?.(() => {}); } catch { /* kilit yok, imleçle bakılır */ } }
  dn(c) { if (!this.d[c]) this.h[c] = 1; this.d[c] = 1; } up(c) { if (this.d[c]) this.u[c] = 1; this.d[c] = 0; }
  any(o, a) { return this.map[a]?.some(c => o[c]); } down(a) { return !!this.any(this.d, a); } hit(a) { return !!this.any(this.h, a); } rel(a) { return !!this.any(this.u, a); }
  move() { let x = (this.down('right') ? 1 : 0) - (this.down('left') ? 1 : 0) + this.stick.x + (this.gx || 0), y = (this.down('back') ? 1 : 0) - (this.down('fwd') ? 1 : 0) + this.stick.y + (this.gy || 0); const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } return { x, y, l: Math.min(l, 1) }; }
  poll(dt) { const g = navigator.getGamepads?.()?.[0]; if (!g) return; const z = v => Math.abs(v) < .16 ? 0 : v; this.gx = z(g.axes[0]); this.gy = z(g.axes[1]); this.look.x += z(g.axes[2] || 0) * dt * 2.8; this.look.y += z(g.axes[3] || 0) * dt * 2; g.buttons.forEach((b, i) => { const c = 'G' + i; if (b.pressed && !this.d[c]) this.dn(c); if (!b.pressed && this.d[c]) this.up(c); }); }
  end() { this.h = {}; this.u = {}; this.tik = null; this.look.x = this.look.y = 0; this.wheel = 0; }
  enable(v) { this.on = v; document.body.classList.toggle('oyunda', v); if (!v) this.locked = 0; this.pad.style.display = v ? '' : 'none'; if (!v && document.pointerLockElement) document.exitPointerLock(); if (!v) { this.bas = this.sur = 0; this.tik = null; this.stick.x = this.stick.y = 0; this.pt = {}; this.d = {}; } }
  buzz(ms) { try { if (this.touch) navigator.vibrate?.(ms); } catch { /* titreşim yok */ } }
}

/* ---------- Oyun döngüsü ve kalite ayarı ---------- */
// ekran kartının adından kabaca güç: 0 zayıf, 1 orta, 2 güçlü
export function gpuGuc(r, mob) {
  if (window.__TEST) return mob ? 1 : 2; let ad = ''; try { const g = r.getContext(), e = g.getExtension('WEBGL_debug_renderer_info'); ad = String(g.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : g.RENDERER) || ''); } catch { /* ad gizli */ }
  gpuGuc.ad = ad; if (/swiftshader|llvmpipe|basic render|software|mali-[4t]|adreno[^0-9]*[345]\d\d|powervr/i.test(ad)) return 0;
  if (/rtx|gtx|radeon (rx|pro)|quadro|arc|apple m\d/i.test(ad)) return 2; if (/intel|uhd|hd graphics|iris|geforce mx|vega|radeon|mali|adreno|apple|xclipse/i.test(ad)) return 1; return mob ? 1 : 2;
}
export class Engine {
  constructor(o) {
    const cv = $('#c'); this.cv = cv; this.o = o; let r;
    try { r = new THREE.WebGLRenderer({ canvas: cv, antialias: false, alpha: false, stencil: false, powerPreference: 'high-performance' }); } catch (e) { $('#yukle').innerHTML = '<p>Bu tarayıcı 3D açamadı. Chrome ile dener misin?</p>'; throw e; }
    this.r = r; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.info.autoReset = false; r.setPixelRatio(1); r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.NoToneMapping;
    this.mobile = matchMedia('(pointer:coarse)').matches; this.q = store.get('ns-kalite', 'oto'); this.time = 0; this.slow = 1; this.stop = 0; this.shake = 0; this.paused = false;
    this.post = new Post(r, { samples: this.mobile ? 2 : 4, ...o.post }); this.guc = G.guc = gpuGuc(r, this.mobile); this.auto = (this.mobile ? [.5, .62, .7] : [.55, .72, .9])[this.guc]; this.fps = 60; this.acc = []; this.sure = 0; this.sinir = store.get('ns-hiz', this.mobile ? 60 : 0); this.resize(); addEventListener('resize', () => this.resize());
    document.addEventListener('visibilitychange', () => { this.last = 0; o.hidden?.(document.hidden); });
  }
  get k() { const d = Math.min(devicePixelRatio || 1, 2), css = innerWidth * innerHeight; const f = { dusuk: .5, orta: .75, yuksek: 1, ultra: 1.35 }[this.q] ?? this.auto; return Math.min(d, f * Math.max(1, Math.min(d, Math.sqrt((this.mobile ? 1.5e6 : 2.1e6) / css)))); }
  resize() { const w = innerWidth, h = innerHeight; this.w = w; this.h = h; const k = this.k, d = Math.min(devicePixelRatio || 1, 2), q = Math.max(k, Math.min(d, this.mobile ? 1.4 : 1)); this.r.setSize(Math.round(w * q), Math.round(h * q), false); this.post.scale = 1; this.post.setSize(Math.round(w * k), Math.round(h * k)); this.o.resize?.(w, h); }
  setQ(q) { this.q = q; store.set('ns-kalite', q); this.o.kalite?.(q); this.resize(); }
  // kare sınırı: 30, 60 ya da 0 (ekran ne verirse)
  setHiz(n) { this.sinir = n; this.cap = 0; store.set('ns-hiz', n); try { KB?.hz(n); } catch { /* uygulama değil */ } }
  // her ~1 saniyede bir ölç: yavaşsa önce çözünürlük, sonra kademe iner; uzun süre rahatsa bir kez kademe çıkar
  adapt(dt) {
    if (this.q !== 'oto' || document.hidden) return; this.acc.push(dt); this.sure += dt; if (this.acc.length < 50 && !(this.sure > 1.1 && this.acc.length > 7)) return;
    const a = this.acc.sort((x, y) => x - y)[this.acc.length >> 1]; this.acc = []; this.sure = 0; const f = (this.sinir && this.sinir < 57 ? 60 / this.sinir : 1) / a, old = this.auto; this.fps = 1 / a; if (this.bekle > 0) { this.bekle--; return; }
    if (f < 40) { this.auto = Math.max(.42, this.auto * (f < 18 ? .7 : f < 26 ? .78 : .88)); this.cap = old; } else if (f > 57 && this.auto < 1.05 && !(this.cap && this.auto * 1.08 >= this.cap)) this.auto *= 1.08;
    this.yv = f < 34 && (this.auto < .6 || f < 20) ? (this.yv || 0) + 1 : 0; if (this.yv > (f < 22 ? 0 : 1)) { this.yv = 0; this.dustu = 1; this.cap = 0; this.bekle = 1; this.o.tier?.(-1); }
    this.iv = f > 57 && this.auto >= .84 ? (this.iv || 0) + 1 : 0; if (this.iv > 12 && !this.dustu) { this.iv = 0; this.bekle = 1; this.o.tier?.(1); }
    if (old !== this.auto) this.resize();
  }
  start(tick) {
    this.tick = tick; const loop = t => { requestAnimationFrame(loop); if (!this.last) { this.last = this.sira = t; return; } if (this.sinir) { const a = 1000 / this.sinir, b = t - this.sira - a; if (b < -2) return; this.sira = b < 4 ? t : Math.max(this.sira + a, t - a); } const raw = Math.min((t - this.last) / 1000, .1); this.last = t; this.frame(raw); this.adapt(raw); };
    if (window.__TEST) window.__E = this; else requestAnimationFrame(loop);
  }
  frame(raw, draw = true) { const real = Math.min(raw, .05); let dt = this.paused ? 0 : real * this.slow; if (this.stop > 0) { this.stop -= real; dt *= .04; } this.time += dt; G.uTime.value = this.time; this.shake = Math.max(0, this.shake - this.shake * 5 * real - .01 * real); this.r.info.reset(); this.tick(dt, real, draw); }
  hitStop(s) { this.stop = Math.max(this.stop, s); }
}
// yalnız testte kullanılır: ekrana basılan kareyi verir
export const fmt = n => Math.round(n).toLocaleString('tr-TR');

/* ---------- Blender'dan gelen köşe rengini kullanan malzeme: r gölge, g kenar aşınması, b parça tonu ---------- */
export function aoMat(p, { wear = 0, wearCol = 0x8a8d92, tone = .08, scale = 1, aoK = .4, floor = 0, noise = null, key = '', frag = '', head = '', uniforms = {}, vert = '', vhead = '', bump = 0, mr = '' } = {}) {
  const m = p.isMaterial ? p : new THREE.MeshStandardMaterial(p); m.vertexColors = true;
  return patch(m, `ao${wear > 0}${!!noise}${bump > 0}${key}`, { uBmp: { value: bump }, uWear: { value: new THREE.Vector4(wear, tone, scale, aoK) }, uWearC: { value: new THREE.Color(wearCol) }, uFlo: { value: floor }, uNz: { value: noise }, ...uniforms }, s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vNsP; varying vec3 vNsN;\n${vhead}`).replace('#include <begin_vertex>', `#include <begin_vertex>\nvNsP = position; vNsN = normal;\n${vert}`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vNsP; varying vec3 vNsN; uniform vec4 uWear; uniform vec3 uWearC; uniform float uFlo; uniform sampler2D uNz;\n${head}\nfloat nsAO, nsWear, nsH; uniform float uBmp;`)
      .replace('#include <color_fragment>', `nsAO = mix(uFlo, 1., vColor.r); nsWear = 0.; nsH = 0.; diffuseColor.rgb *= 1. + (vColor.b - .5) * 2. * uWear.y;
        ${wear > 0 && noise ? `{ vec3 q = vNsP * uWear.z; vec3 an = abs(vNsN); float n = an.x > an.y && an.x > an.z ? texture2D(uNz, q.yz).b : an.y > an.z ? texture2D(uNz, q.xz).b : texture2D(uNz, q.xy).b;
          nsWear = clamp(smoothstep(.30, .52, vColor.g * .75 + (n - .5) * .75) * uWear.x, 0., 1.); float dirt = smoothstep(.75, .2, nsAO + (n - .5) * .5) * .55; diffuseColor.rgb = mix(diffuseColor.rgb, uWearC, nsWear); diffuseColor.rgb *= 1. - dirt; }` : ''}
        ${frag}`)
      .replace('#include <normal_fragment_maps>', bump ? `#include <normal_fragment_maps>\n{ vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition), r1 = cross(sy, normal), r2 = cross(normal, sx); float dt = dot(sx, r1); vec2 dh = vec2(dFdx(nsH), dFdy(nsH)) * uBmp; normal = normalize(abs(dt) * normal - sign(dt) * (dh.x * r1 + dh.y * r2)); }` : '#include <normal_fragment_maps>')
      .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>\n${mr} metalnessFactor = mix(metalnessFactor, 1., nsWear * .9); roughnessFactor = mix(roughnessFactor, .38, nsWear);`)
      .replace('#include <aomap_fragment>', `#include <aomap_fragment>\nreflectedLight.indirectDiffuse *= nsAO; reflectedLight.indirectSpecular *= nsAO * nsAO; reflectedLight.directDiffuse *= mix(1., nsAO, uWear.w); reflectedLight.directSpecular *= mix(1., nsAO, uWear.w);`);
  });
}

/* ---------- Senaryo: oyun zamanıyla bekleme ---------- */
export class Script {
  constructor() { this.w = []; this.t = 0; this.id = 0; }
  reset() { this.w = []; this.id++; }
  wait(s) { const e = this.t + s; return this.when(() => this.t >= e); }
  when(c) { return new Promise(r => this.w.push([c, r])); }
  tick(dt) { this.t += dt; if (!this.w.length) return; const k = this.w; this.w = []; for (const x of k) { if (x[0]()) x[1](); else this.w.push(x); } }
}
