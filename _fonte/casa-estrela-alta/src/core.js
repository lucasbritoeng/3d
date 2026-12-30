import * as THREE from 'three';
import { gunzipSync } from 'fflate';
export const V = (x, y, z) => new THREE.Vector3(x, z, -y);        // modelo (x dir, y fundo, z cima) -> three
export const un = v => [v.x, -v.z, v.y];
export const S = { ready: false, parts: [], hidden: null, exposure: 1 };
let gl, scene, stTex, stArr; const mats = [], tris = [];
export const U = { uCut: { value: 0 }, uRef: { value: null }, uRefOn: { value: 0 }, uTime: { value: 0 }, uX: { value: 0 }, uSel: { value: new THREE.Color('#ffb84d') } };
export const clip = [new THREE.Plane(new THREE.Vector3(0, -1, 0), 1e3), new THREE.Plane(new THREE.Vector3(0, 0, 1), 1e3), new THREE.Plane(new THREE.Vector3(-1, 0, 0), 1e3)];
export function initGL(canvas) {
  gl = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  gl.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); gl.toneMapping = THREE.AgXToneMapping; gl.toneMappingExposure = 1.6; gl.localClippingEnabled = true;
  scene = new THREE.Scene(); return { gl, scene };
}
const TL = new THREE.TextureLoader();
export const tex = (u, srgb = true) => new Promise((ok, no) => TL.load(u, t => { t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; ok(t); }, undefined, no));
async function bin(u, prog) {
  const r = await fetch(u); if (!r.ok) throw new Error(u); const n = +r.headers.get('content-length') || 3.2e6, rd = r.body.getReader(), c = []; let k = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; c.push(value); k += value.length; prog(Math.min(k / n, 1)); }
  const a = new Uint8Array(k); let o = 0; for (const x of c) { a.set(x, o); o += x.length; } return a[0] === 31 && a[1] === 139 ? gunzipSync(a) : a;
}
let loading; export const loadModel = p => loading || (loading = _load(p));
async function _load(prog = () => {}) {
  const J = await (await fetch('m/casa.json')).json(); const B = await bin('m/casa.bin.gz', x => prog(x * .6));
  const names = [...new Set(Object.values(J.mats).map(m => m.t).filter(Boolean))], T = {}; let dn = 0; const tot = names.length + 5, tick = () => prog(.6 + .4 * ++dn / tot);
  await Promise.all(names.map(async n => { const t = await tex(`m/${n}.webp`); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; T[n] = t; tick(); }));
  const LM = await Promise.all([0, 1, 2, 3].map(async g => { const t = await tex(`m/lm${g}.webp`); t.flipY = true; t.channel = 1; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; tick(); return t; }));
  const env = await tex('m/env.webp'); env.mapping = THREE.EquirectangularReflectionMapping; tick(); S.env = env; U.uRef.value = env;
  S.parts = J.parts; S.J = J; const np = J.parts.length; stArr = new Uint8Array(np * 4); stTex = new THREE.DataTexture(stArr, np, 1); stTex.needsUpdate = true;
  const root = new THREE.Group(); root.rotation.x = -Math.PI / 2; scene.add(root); S.root = root;
  const order = d => { const y = J.mats[d.k].y; return y === 'glass' ? 1 : 0; };
  for (const d of J.g.sort((a, b) => order(a) - order(b))) {
    const g = new THREE.BufferGeometry(), at = (o, C, n, k) => new THREE.BufferAttribute(new C(B.buffer, B.byteOffset + o, n * k), k);
    const p4 = new Uint16Array(B.buffer, B.byteOffset + d.p, d.nv * 4), pos = new Float32Array(d.nv * 3), pid = new Float32Array(d.nv);
    for (let i = 0; i < d.nv; i++) { for (let k = 0; k < 3; k++) pos[i * 3 + k] = p4[i * 4 + k] * J.sc + J.o[k]; pid[i] = p4[i * 4 + 3]; }
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('pid', new THREE.BufferAttribute(pid, 1));
    const n4 = new THREE.BufferAttribute(new Int8Array(B.buffer, B.byteOffset + d.n, d.nv * 4), 4, true); g.setAttribute('nrm', n4);
    const uv = new Int16Array(B.buffer, B.byteOffset + d.u, d.nv * 2), fu = new Float32Array(d.nv * 2); for (let i = 0; i < fu.length; i++) fu[i] = uv[i] / 600; g.setAttribute('uv', new THREE.BufferAttribute(fu, 2));
    if (d.w !== undefined) { const w = new Uint16Array(B.buffer, B.byteOffset + d.w, d.nv * 2); g.setAttribute('uv1', new THREE.BufferAttribute(w, 2, true)); }
    if (d.c !== undefined) g.setAttribute('vcol', new THREE.BufferAttribute(new Uint8Array(B.buffer, B.byteOffset + d.c, d.nv * 4), 4, true));
    const idx = new (d.i32 ? Uint32Array : Uint16Array)(B.buffer, B.byteOffset + d.i, d.ni); g.setIndex(new THREE.BufferAttribute(idx, 1));
    const mesh = new THREE.Mesh(g, mk(d, J, T, LM)); mesh.frustumCulled = false; mesh.matrixAutoUpdate = true; if (J.mats[d.k].y === 'glass') mesh.renderOrder = 5; root.add(mesh);
    let s = 0, cur = pid[idx[0]]; const push = e => { tris.push({ pos, idx, s, e, part: cur, glass: J.mats[d.k].y === 'glass' }); }; // blocos por peça
    for (let i = 3; i <= d.ni; i += 3) { const q = i < d.ni ? pid[idx[i]] : -1; if (q !== cur) { push(i); s = i; cur = q; } }
  }
  plants(J, root); water(root); lamps(J, root); ground(env); S.ready = true; prog(1); return S;
}
function mk(d, J, T, LM) {
  const m = J.mats[d.k], c = new THREE.Color().setRGB(...m.c, THREE.SRGBColorSpace), glass = m.y === 'glass', emit = m.y === 'emit', metal = m.m > .9, shiny = glass || metal || m.r < .31;
  const M = new THREE.MeshBasicMaterial({ color: emit ? new THREE.Color(5, 4.1, 3) : glass ? c : c, map: m.t ? T[m.t] : null, side: THREE.DoubleSide, clippingPlanes: clip });
  if (glass) { M.transparent = true; M.opacity = d.k === 'frost' ? .5 : d.k === 'glassb' ? .42 : .13; M.depthWrite = false; }
  if (d.pg >= 0) { M.lightMap = LM[d.pg]; M.lightMapIntensity = J.R[d.pg] * Math.PI; }
  const vc = d.pg === -1;
  M.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, { st: { value: stTex }, uN: { value: J.parts.length }, uRV: { value: J.RV } });
    s.vertexShader = 'attribute float pid; attribute vec4 nrm; uniform sampler2D st; uniform float uN; varying vec4 vSt; varying vec3 vNm; varying vec3 vWp;\n' + (vc ? 'attribute vec4 vcol; varying vec3 vC;\n' : '') + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n vSt = texture2D(st, vec2((pid+.5)/uN, .5)); vNm = nrm.xyz; vWp = position;' + (vc ? 'vC = vcol.rgb;' : '') + ' if (vSt.r > .5) gl_Position = vec4(2.,2.,2.,1.);');
    s.fragmentShader = 'varying vec4 vSt; varying vec3 vNm; varying vec3 vWp; uniform sampler2D uRef; uniform float uCut, uRV, uX, uRefOn; uniform vec3 uSel;\n' + (vc ? 'varying vec3 vC;\n' : '') + `vec3 refl(vec3 d, float b){ vec2 uv = vec2(atan(d.x, d.y)*0.15915494+.5, asin(clamp(d.z,-1.,1.))*0.31830989+.5); return pow(texture2D(uRef, uv, b).rgb, vec3(1.25)); }\n` + s.fragmentShader
      .replace('#include <map_fragment>', '#include <map_fragment>\n' + (vc && !metal ? 'diffuseColor.rgb *= vC*vC*uRV;' : ''))
      .replace('#include <opaque_fragment>', (shiny ? `{ vec3 I = normalize(vWp - uCam); vec3 N = normalize(vNm); if (dot(N,I) > 0.) N = -N; float f = ${metal ? '1.' : `(${glass ? '.06' : '.04'} + .94*pow(1.-max(-dot(I,N),0.),5.)*${glass ? '1.' : (1 - m.r).toFixed(2)})`}; vec3 r = refl(reflect(I,N), ${(m.r * 8).toFixed(1)}); ${metal ? 'outgoingLight = r*diffuse*1.1;' : glass ? 'outgoingLight = mix(outgoingLight*.35, r, clamp(f*1.6,0.,1.)); diffuseColor.a = mix(diffuseColor.a, 1., clamp(f,0.,.9));' : 'outgoingLight = mix(outgoingLight, r, f*uRefOn);'} }\n` : '') +
        `outgoingLight = mix(outgoingLight, uSel, vSt.g*.55);\n if (uCut > .5 && !gl_FrontFacing) { outgoingLight = ${glass ? 'vec3(.5,.62,.66)' : 'vec3(.055,.06,.068)'}; }\n #include <opaque_fragment>`)
      .replace('void main() {', 'uniform vec3 uCam;\nvoid main() {');
    s.uniforms.uCam = S.uCam;
  };
  M.customProgramCacheKey = () => [d.k, d.pg].join(); mats.push(M); return M;
}
S.uCam = { value: new THREE.Vector3() };
// ---- estado das peças
export const setState = (fn) => { for (let i = 0; i < S.parts.length; i++) { const r = fn(i, S.parts[i]); if (r.h !== undefined) stArr[i * 4] = r.h ? 255 : 0; if (r.g !== undefined) stArr[i * 4 + 1] = r.g ? 255 : 0; } stTex.needsUpdate = true; S.dirty = true; };
export const isHidden = i => stArr[i * 4] > 0;
// ---- toque: raio contra triângulos (coordenadas do modelo)
export function pick(o, d, { glass = true, skip } = {}) {
  let best = null; const box = (a, b) => { let t0 = 0, t1 = 1e9; for (let k = 0; k < 3; k++) { const i = 1 / d[k]; let u = (a[k] - o[k]) * i, v = (b[k] - o[k]) * i; if (u > v) [u, v] = [v, u]; t0 = Math.max(t0, u - 1e-4); t1 = Math.min(t1, v + 1e-4); if (t0 > t1) return false; } return !best || t0 < best.t; };
  for (const q of tris) {
    if (stArr[q.part * 4] || (q.glass && !glass)) continue; const P = S.parts[q.part]; if (skip && skip(P)) continue; if (!box(P.a, P.b)) continue; const { pos, idx } = q;
    for (let i = q.s; i < q.e; i += 3) {
      const a = idx[i] * 3, b = idx[i + 1] * 3, c = idx[i + 2] * 3, ax = pos[a], ay = pos[a + 1], az = pos[a + 2], e1x = pos[b] - ax, e1y = pos[b + 1] - ay, e1z = pos[b + 2] - az, e2x = pos[c] - ax, e2y = pos[c + 1] - ay, e2z = pos[c + 2] - az;
      const px = d[1] * e2z - d[2] * e2y, py = d[2] * e2x - d[0] * e2z, pz = d[0] * e2y - d[1] * e2x, det = e1x * px + e1y * py + e1z * pz; if (Math.abs(det) < 1e-12) continue; const iv = 1 / det, tx = o[0] - ax, ty = o[1] - ay, tz = o[2] - az, u = (tx * px + ty * py + tz * pz) * iv; if (u < 0 || u > 1) continue;
      const qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x, v = (d[0] * qx + d[1] * qy + d[2] * qz) * iv; if (v < 0 || u + v > 1) continue; const t = (e2x * qx + e2y * qy + e2z * qz) * iv; if (t < 1e-3 || (best && t >= best.t)) continue;
      const p = [o[0] + d[0] * t, o[1] + d[1] * t, o[2] + d[2] * t], w = V(...p); if (U.uCut.value > .5 && clip.some(c => c.distanceToPoint(w) < 0)) continue;
      const nx = e1y * e2z - e1z * e2y, ny = e1z * e2x - e1x * e2z, nz = e1x * e2y - e1y * e2x, L = Math.hypot(nx, ny, nz) || 1; best = { t, p, part: q.part, n: [nx / L, ny / L, nz / L], tri: [[ax, ay, az], [ax + e1x, ay + e1y, az + e1z], [ax + e2x, ay + e2y, az + e2z]] };
    }
  }
  return best;
}
// ---- entorno, água, luz e plantas
function ground(env) {
  const R = 220, h = 4.78, g = new THREE.SphereGeometry(R, 96, 64), p = g.attributes.position; // esfera com base achatada (cenário projetado no chão)
  for (let i = 0; i < p.count; i++) { const y = p.getY(i); if (y < 0) { const x = p.getX(i), z = p.getZ(i), k = Math.min(1, h / -y); p.setXYZ(i, x * k, Math.max(y * k, -h), z * k); } }
  const pts = p, m = new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { t: { value: env } }, vertexShader: 'varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec3 d; uniform sampler2D t; void main(){ vec3 n = normalize(d); vec2 uv = vec2(atan(n.x,-n.z)*0.15915494+.5, asin(n.y)*0.31830989+.5); gl_FragColor = vec4(textureLod(t,uv,0.).rgb*1.55,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
  const s = new THREE.Mesh(g, m); s.position.copy(V(6, 12, 4.5)); s.renderOrder = -10; s.frustumCulled = false; scene.add(s); S.sky = s; void pts;
}
function water(root) {
  const sh = new THREE.Shape([[-.83, 20.05], [1.17, 20.05], [1.17, 21.25], [6.17, 21.25], [6.17, 24.25], [.57, 24.25], [.57, 23.05], [-.83, 23.05]].map(p => new THREE.Vector2(...p))), g = new THREE.ShapeGeometry(sh);
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, clipping: true, clippingPlanes: clip, uniforms: { uRef: U.uRef, uCam: S.uCam, uTime: U.uTime, sky: { value: S.env } }, vertexShader: 'varying vec3 w;\n#include <clipping_planes_pars_vertex>\nvoid main(){ w = position; vec4 mvPosition = modelViewMatrix*vec4(position,1.);\n#include <clipping_planes_vertex>\n gl_Position = projectionMatrix*mvPosition; }', fragmentShader: '#include <clipping_planes_pars_fragment>\nvarying vec3 w; uniform vec3 uCam; uniform float uTime; uniform sampler2D sky; void main(){\n#include <clipping_planes_fragment>\n vec2 p = w.xy; float t = uTime; vec3 n = normalize(vec3(.030*sin(p.x*7.+t*1.1+sin(p.y*5.))+.022*sin(p.y*13.-t*1.7+p.x*4.), .030*cos(p.y*6.5-t+sin(p.x*4.))+.02*sin(p.x*11.+t*1.4), 1.)); vec3 I = normalize(w-vec3(uCam.xy,uCam.z)); float f = .03+.97*pow(1.-max(-dot(I,n),0.),5.); vec3 r = reflect(I,n); r.z = abs(r.z); vec2 uv = vec2(atan(r.x,r.y)*0.15915494+.5, asin(r.z)*0.31830989+.5); vec3 c = texture2D(sky,uv).rgb*1.5; gl_FragColor = vec4(mix(vec3(.02,.17,.24),c,clamp(f*1.3,0.,1.)), mix(.30,.95,clamp(f*1.3,0.,1.)));\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
  const q = new THREE.Mesh(g, m); q.position.z = -.1; q.renderOrder = 4; root.add(q); S.water = q;
}
function lamps(J, root) { const g = new THREE.CircleGeometry(.05, 14); g.rotateX(Math.PI); const m = new THREE.MeshBasicMaterial({ color: new THREE.Color(6, 5, 3.8), clippingPlanes: clip }), I = new THREE.InstancedMesh(g, m, J.lamps.length), M = new THREE.Matrix4(); J.lamps.forEach((l, i) => I.setMatrixAt(i, M.makeTranslation(l[0], l[1], l[2] - .008))); I.frustumCulled = false; root.add(I); S.lampMesh = I; }
function quads(list) { const P = [], C = [], I = []; for (const [a, b, c, d, col] of list) { const k = P.length / 3; P.push(...a, ...b, ...c, ...d); for (let i = 0; i < 4; i++) C.push(...col); I.push(k, k + 1, k + 2, k, k + 2, k + 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); return g; }
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, gs = () => Math.sqrt(-2 * Math.log(rnd() + 1e-9)) * Math.cos(6.283 * rnd());
function ball(n, r, L, W, tint) { const o = []; for (let i = 0; i < n; i++) { let d = [gs(), gs(), gs()], l = Math.hypot(...d); d = d.map(x => x / l); const q = .72 + .3 * Math.sqrt(rnd()), p = d.map((x, k) => x * r[k] * q); let u = [gs(), gs(), gs()]; const dt = u[0] * d[0] + u[1] * d[1] + u[2] * d[2]; u = u.map((x, k) => x - d[k] * dt * .6); l = Math.hypot(...u); u = u.map(x => x / l); const w = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]], s = L * (.6 + .7 * rnd()), sh = (.45 + .55 * (d[2] * .5 + .5)) * (.5 + .7 * (q - .72) / .3) * (.8 + .4 * rnd()), at = (a, b) => p.map((x, k) => x + u[k] * a + w[k] * b); o.push([p, at(s * .5, W), at(s, 0), at(s * .5, -W), tint.map(c => c * sh)]); } return quads(o); }
function blades(n, h, sp, w, tint) { const o = []; for (let i = 0; i < n; i++) { const a = rnd() * 6.283, hh = h * (.6 + .5 * rnd()), s = sp * (.4 + .8 * rnd()), c = Math.cos(a), k = Math.sin(a), pt = (t, sd) => { const x = s * t ** 1.6, z = hh * (t * 1.25 - .45 * t ** 2.6), ww = w * Math.sin(Math.PI * Math.min(t * .9 + .08, 1)) * sd; return [x * c - ww * k, x * k + ww * c, z]; }; for (let q = 0; q < 5; q++) { const t = q / 5, u = (q + 1) / 5, b = (.45 + .6 * t) * (.8 + .4 * rnd()); o.push([pt(t, 1), pt(t, -1), pt(u, -1), pt(u, 1), tint.map(x => x * b)]); } } return quads(o); }
function plants(J, root) {
  const m = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide, clippingPlanes: clip }), g1 = [.055, .115, .02], g2 = [.075, .145, .032]; S.plantSets = [];
  const put = (g, L, f) => { if (!L.length) return; const I = new THREE.InstancedMesh(g, m, L.length), M = new THREE.Matrix4(), q = new THREE.Quaternion(), z = new THREE.Vector3(0, 0, 1); L.forEach((p, i) => { q.setFromAxisAngle(z, i * 2.4); I.setMatrixAt(i, M.compose(new THREE.Vector3(...p), q, new THREE.Vector3(1, 1, 1).multiplyScalar(p[3] || 1))); }); I.frustumCulled = false; root.add(I); S.plantSets.push({ m: I, f }); };
  const bush = J.plants.filter(p => p.k === 'bush'), inS = p => p.x > 1.4 && p.x < 4 && p.y > 4.3 && p.y < 8.3; put(ball(900, [.36, .36, .42], .10, .026, g2), bush.filter(p => !inS(p)).map(p => [p.x, p.y, p.z + .5]), 0);
  const L = []; for (let y = 6.5; y < 24.2; y += 1.05) if (y < 19 || y > 23.3) L.push([-1.615 * y / 25 + .52, y, .3]); for (let x = 4.4; x < 11.7; x += .62) L.push([x, 24.66, .28, .85]); put(ball(420, [.2, .2, .42], .09, .024, g1), L, 0);
  const tr = [[-9, -14], [2, -15], [14, -13.5], [-14, 6], [-12, 17], [-9, 29], [4, 33], [15, 31], [24, 21], [23, 8], [25, -13], [-20, -14], [-22, 25], [33, 30]].map((p, i) => [p[0], p[1], 2.3, .8 + (i * 7 % 5) * .12]); put(ball(1500, [2.1, 2.1, 2.5], .5, .15, [.05, .105, .02]), tr, 9); { const T = new THREE.CylinderGeometry(.12, .2, 2.6, 8).rotateX(Math.PI / 2), c = new Float32Array(T.attributes.position.count * 3); for (let i = 0; i < c.length; i += 3) c.set([.09, .065, .045], i); T.setAttribute('color', new THREE.BufferAttribute(c, 3)); put(T, tr.map(p => [p[0], p[1], .6]), 9); }
  const pot = new THREE.CylinderGeometry(.13, .10, .16, 14).rotateX(Math.PI / 2).translate(0, 0, .08), col = new Float32Array(pot.attributes.position.count * 3).fill(.55); pot.setAttribute('color', new THREE.BufferAttribute(col, 3)); pot.deleteAttribute('uv'); pot.deleteAttribute('normal');
  const vs = J.plants.filter(p => p.k === 'vase'), all = f => vs.filter(p => (p.z > 3 ? 1 : 0) === f), v = blades(46, .52, .3, .022, g2); for (const f of [0, 1]) { put(v, all(f).map(p => [p.x, p.y, p.z + .1, .8]), f); put(pot, all(f).map(p => [p.x, p.y, p.z, .8]), f); }
  put(v, bush.filter(inS).map(p => [p.x, p.y, p.z + .15, 1.35]), 0); put(pot, bush.filter(inS).map(p => [p.x, p.y, p.z, 1.2]), 0);
  const o = []; for (let i = 0; i < 15; i++) { const a = i * 2.399, up = .55 + .5 * rnd(); for (let q = 0; q < 24; q++) { const s = .12 + .88 * q / 23, cx = .95 * s, cz = .9 + up * s - .79 * s ** 2.2, w = .26 * Math.sin(Math.PI * Math.min(s * .85 + .12, 1)), r = (u, t, h) => [u * Math.cos(a) - t * Math.sin(a), u * Math.sin(a) + t * Math.cos(a), h]; for (const sg of [-1, 1]) o.push([r(cx, 0, cz), r(cx + .025, 0, cz), r(cx + .1, sg * w, cz - .1 * s - .03), r(cx + .09, sg * w, cz - .1 * s - .03), g2.map(c => c * (.6 + .6 * rnd()))]); } } o.push([[-.03, 0, 0], [.03, 0, 0], [.02, 0, .95], [-.02, 0, .95], [.10, .07, .04]], [[0, -.03, 0], [0, .03, 0], [0, .02, .95], [0, -.02, .95], [.10, .07, .04]]); put(quads(o), [[2.6, 3.75, .7]], 0);
}
