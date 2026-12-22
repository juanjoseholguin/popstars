// The hero: strawberry cream over jam. The name is written with a finger; visitors can draw in it or smooth it with the spatula.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { createStage, calm } from './stage.js';

// Single-stroke letters, x-height = 1
const C = 0.552;
const ring = (x, r = 0.5) => (p) => { p.moveTo(x + 2 * r, r * 1.3); p.bezierCurveTo(x + 2 * r, r + r * C, x + r + r * C, 2 * r, x + r, 2 * r); p.bezierCurveTo(x + r - r * C, 2 * r, x, r + r * C, x, r); p.bezierCurveTo(x, r - r * C, x + r - r * C, 0, x + r, 0); p.bezierCurveTo(x + r + r * C, 0, x + 2 * r, r - r * C, x + 2 * r, r * 1.35); };
const line = (x, a, y, b) => (p) => { p.moveTo(x, a); p.quadraticCurveTo((x + y) / 2 + 0.03, (a + b) / 2, y, b); };
const arch = (x, s = 0.12) => (p) => { p.moveTo(x, s); p.bezierCurveTo(x + 0.02, 0.8, x + 0.2, 1.02, x + 0.45, 1); p.bezierCurveTo(x + 0.76, 0.98, x + 0.86, 0.78, x + 0.86, 0.5); p.lineTo(x + 0.9, 0); };
const ess = (x) => (p) => { p.moveTo(x + 0.62, 0.8); p.bezierCurveTo(x + 0.5, 1.06, x + 0.05, 1.06, x + 0.05, 0.76); p.bezierCurveTo(x + 0.05, 0.46, x + 0.67, 0.56, x + 0.67, 0.25); p.bezierCurveTo(x + 0.66, -0.07, x + 0.12, -0.06, x, 0.2); };
const pee = (x) => [line(x, 1.02, x + 0.02, -0.74), ring(x)];
const NAME = [...pee(0), ring(1.36), ...pee(2.8), ess(4.14), (p) => { p.moveTo(5.42, 1.58); p.lineTo(5.42, 0.4); p.bezierCurveTo(5.42, 0.08, 5.56, -0.02, 5.82, 0.04); }, line(5.1, 1.02, 5.86, 1.06), ring(6.12), (p) => { p.moveTo(7.12, 1); p.lineTo(7.16, 0); }, (p) => { p.moveTo(7.54, 1); p.lineTo(7.56, 0); }, (p) => { p.moveTo(7.55, 0.5); p.bezierCurveTo(7.62, 0.86, 7.8, 1.04, 8.08, 0.96); }, ess(8.3)];
const NW = 8.98, CY = 0.42;

const hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const noise = (x, y) => { const i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, u = a * a * (3 - 2 * a), v = b * b * (3 - 2 * b); return (hash(i, j) * (1 - u) + hash(i + 1, j) * u) * (1 - v) + (hash(i, j + 1) * (1 - u) + hash(i + 1, j + 1) * u) * v; };

export async function createCream(canvas, button) {
  const small = innerWidth < 860, FOV = 20, CAM = 1 / Math.tan((FOV / 2) * Math.PI / 180);
  const st = createStage(canvas, { fov: FOV, dpr: 1.5, shadows: false, exposure: 1, strips: [['#ffffff', -7, 7, 8, 9, 4, 6], ['#ffe2ea', 9, 3, 6, 4, 10, 2.4], ['#ffffff', 0, -9, 7, 12, 2, 1.6]] });
  const { scene, camera } = st, asp = (canvas.clientWidth || 2.6) / (canvas.clientHeight || 1), GH = 256, GW = Math.round(GH * asp), N = GW * GH;
  const h = new Float32Array(N), pig = new Float32Array(N), half = new Uint16Array(N * 2), toH = THREE.DataUtils.toHalfFloat; let dirty = [0, GH], seed = 3;

  // Freshly spread surface: long spatula passes and strawberry streaks
  const fresh = (i, j) => {
    const x = i / GH, y = j / GH, w = noise(x * 2.1 + seed, y * 2.1) - 0.5, s = y + w * 0.42 + Math.sin(x * 1.7 + seed) * 0.12;
    const k = j * GW + i, band = s * 5.2, f = band - Math.floor(band), id = Math.floor(band);
    h[k] = 0.6 + 0.13 * Math.pow(f, 2.2) * (f > 0.93 ? (1 - f) / 0.07 : 1) + (noise(x * 2.6, s * 70 + id * 9) - 0.5) * 0.045 + w * 0.16;
    const q = noise(x * 1.6 + seed * 2, s * 11), z = noise(x * 5, s * 26 + seed); pig[k] = Math.min(1, Math.max(0, (q - 0.52) * 2.7) * (0.55 + z * 0.8));
  };
  for (let j = 0; j < GH; j++) for (let i = 0; i < GW; i++) fresh(i, j);
  const map = new THREE.DataTexture(half, GW, GH, THREE.RGFormat, THREE.HalfFloatType); map.minFilter = map.magFilter = THREE.LinearFilter;
  const upload = () => { if (dirty[1] <= dirty[0]) return; for (let k = dirty[0] * GW, e = dirty[1] * GW; k < e; k++) { half[k * 2] = toH(h[k]); half[k * 2 + 1] = toH(pig[k]); } map.needsUpdate = true; dirty = [GH, 0]; };
  const touch = (a, b) => { dirty[0] = Math.min(dirty[0], a); dirty[1] = Math.max(dirty[1], b); };

  // The finger opens a groove down to the jam and pushes cream aside
  function finger(ax, ay, bx, by, R) {
    const M = R * 1.75, x0 = Math.max(0, Math.floor((Math.min(ax, bx) - M) * GH)), x1 = Math.min(GW - 1, Math.ceil((Math.max(ax, bx) + M) * GH)), y0 = Math.max(0, Math.floor((Math.min(ay, by) - M) * GH)), y1 = Math.min(GH - 1, Math.ceil((Math.max(ay, by) + M) * GH)), dx = bx - ax, dy = by - ay, L = dx * dx + dy * dy || 1e-9, len = Math.sqrt(L), ext = (0.34 * R) / len;
    for (let j = y0; j <= y1; j++) for (let i = x0; i <= x1; i++) {
      const px = i / GH - ax, py = j / GH - ay, u = (px * dx + py * dy) / L, c = Math.min(1, Math.max(0, u)), d = Math.hypot(px - dx * c, py - dy * c) / R, k = j * GW + i;
      const e = d + (noise(i * 0.09, j * 0.09) - 0.5) * 0.2;
      if (e < 1) { const g = 0.05 + 0.05 * noise(i * 0.05, j * 0.3) + 0.55 * Math.pow(e, 5); if (g < h[k]) h[k] = g; }
      else if (d < 1.75 && u >= -ext && u <= 1 + ext) { const s = Math.abs(px * dy - py * dx) / len / R; if (s > 1) { const q = noise(i * 0.045 + 9, j * 0.045), b = Math.sin(Math.min(1, (s - 0.93) / (0.45 + q * 0.35)) * Math.PI), t = 0.6 + b * (0.1 + 0.36 * q); if (h[k] > 0.35 && t > h[k]) h[k] += (t - h[k]) * 0.5; } }
    }
    touch(y0, y1 + 1);
  }

  const mat = new THREE.ShaderMaterial({
    uniforms: { uMap: { value: map }, uPx: { value: new THREE.Vector2(1 / GW, 1 / GH) }, uAsp: { value: asp }, uFruit: { value: [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()] }, uKnife: { value: new THREE.Vector2(-9, 0) }, uTilt: { value: new THREE.Vector2() } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `varying vec2 vUv; uniform sampler2D uMap; uniform vec2 uPx, uKnife, uTilt; uniform float uAsp; uniform vec3 uFruit[3];
      float H(vec2 p){ return texture2D(uMap, p).r; }
      float hs(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float ns(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3. - 2.*f); return mix(mix(hs(i), hs(i + vec2(1,0)), f.x), mix(hs(i + vec2(0,1)), hs(i + vec2(1,1)), f.x), f.y); }
      float box(vec3 r, vec2 c, vec2 s, float b){ vec2 q = abs(r.xy / max(r.z, .05) - c) - s; return (1. - smoothstep(-b, b, max(q.x, q.y))) * step(.02, r.z); }
      void main(){
        vec2 p = vUv, w = vec2(p.x * uAsp, p.y); float gx = 0., gy = 0., avg = 0.;
        for (int a = -1; a <= 1; a++) { float k = a == 0 ? .5 : .25; vec2 oy = vec2(0., float(a) * 1.3) * uPx, ox = vec2(float(a) * 1.3, 0.) * uPx;
          gx += k * (H(p + oy + vec2(1.3, 0.) * uPx) - H(p + oy - vec2(1.3, 0.) * uPx)); gy += k * (H(p + ox + vec2(0., 1.3) * uPx) - H(p + ox - vec2(0., 1.3) * uPx)); }
        float h = H(p), jam = 1. - smoothstep(.12, .3, h), pg = texture2D(uMap, p).g;
        for (int a = 0; a < 8; a++) { float t = float(a) * .785; avg += H(p + vec2(cos(t), sin(t)) * 9. * uPx); } avg /= 8.;
        // seeds in the jam
        vec2 sc = w * 34., id = floor(sc); vec2 o = vec2(hs(id), hs(id + 7.)) * .5 + .25; vec2 sd = (fract(sc) - o) * mat2(.8, .6, -.6, .8); float seed = step(.62, hs(id + 3.)) * (1. - smoothstep(.1, .17, length(sd * vec2(1., 1.8))));
        vec2 jn = vec2(ns(w * 22. + 1.) - ns(w * 22.), ns(w * 22. + 5.) - ns(w * 22. + 9.)) * .5 * jam;
        vec3 n = normalize(vec3(-gx * 6.5 + jn.x, -gy * 6.5 + jn.y, 1.)), l = normalize(vec3(-.62 + uTilt.x * .3, .7 + uTilt.y * .3, .62)), v = vec3(0., 0., 1.), r = reflect(-v, n);
        float sh = 0.; for (int a = 1; a <= 6; a++) { float t = float(a) * 2.; sh = max(sh, (H(p + normalize(l.xy) * t * uPx) - h) * 1.7 - t * .035); } sh = clamp(sh * 2.4, 0., 1.);
        float ao = clamp(1. - (avg - h) * 1.25, .3, 1.12);
        for (int a = 0; a < 3; a++) { vec3 f = uFruit[a]; float d = length((w - f.xy - vec2(.2, -.24) * f.z) * vec2(1., 1.05)); sh = max(sh, (1. - smoothstep(f.z * .72, f.z * 1.35, d)) * .85); }
        sh = max(sh, uKnife.y * (1. - smoothstep(0., .13, abs(w.x - uKnife.x - .08))) * .7);
        float dif = clamp((dot(n, l) + .35) / 1.35, 0., 1.) * (1. - sh * .72);
        vec3 pink = mix(vec3(.98, .5, .56), vec3(1., .78, .78), ns(w * 3.) * .75), cream = mix(pink, vec3(.78, .1, .17), pg * .85);
        cream = mix(cream, vec3(.86, .16, .22), smoothstep(.42, .16, h) * .7);
        vec3 shade = mix(vec3(.86, .4, .44), vec3(1.), smoothstep(0., .75, dif)); vec3 col = cream * shade * (.46 + dif * .74) * mix(ao, 1., .35);
        vec3 red = mix(vec3(.33, .004, .02), vec3(.66, .02, .045), ns(w * 14.)); red = mix(red, vec3(.92, .6, .2), seed * .85); col = mix(col, red * (.35 + dif * .95) * clamp(ao, .55, 1.), jam);
        float key = box(r, vec2(-.95, 1.05) + uTilt * .25, vec2(.42, .3), .22), rim = box(r, vec2(1.3, .1) + uTilt * .25, vec2(.18, .8), .25), fr = .04 + .96 * pow(1. - max(n.z, 0.), 5.);
        vec3 hv = normalize(l + v); float sp = pow(max(dot(n, hv), 0.), mix(48., 170., jam));
        col += (key * mix(.17, .75, jam) + rim * mix(.05, .28, jam) + sp * mix(.2, .8, jam) + fr * .3) * (1. - sh * .85) * vec3(1., .96, .95);
        gl_FragColor = vec4(col, 1.);
        #include <colorspace_fragment>
      }`,
  });
  scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2 * asp, 2), mat)); camera.position.set(0, 0, CAM);

  // Strawberries
  const berry = () => {
    const g = new THREE.SphereGeometry(1, 110, 84), p = g.attributes.position, v = new THREE.Vector3(), seeds = [];
    const shape = (d) => { const y = d.y, r = (0.86 + 0.16 * y) * (1 - 0.1 * Math.pow(Math.max(y, 0), 4)); return new THREE.Vector3(d.x * r, y * 1.14 - 0.2 * Math.pow(Math.max(y, 0), 6), d.z * r); };
    for (let i = 0; i < 150; i++) { const y = 0.86 - (i / 149) * 1.8, a = i * 2.39996, r = Math.sqrt(Math.max(0, 1 - y * y)); if (y > -0.97) seeds.push(new THREE.Vector3(Math.cos(a) * r, y, Math.sin(a) * r)); }
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).normalize(); let m = 0; for (const s of seeds) { const q = v.dot(s); if (q > 0.985) m = Math.max(m, Math.exp(-(1 - q) / 0.0028)); } const s = shape(v).multiplyScalar(1 - m * 0.055); p.setXYZ(i, s.x, s.y, s.z); }
    g.computeVertexNormals(); const b = new THREE.Group(); b.add(new THREE.Mesh(g, new THREE.MeshPhysicalMaterial({ color: '#c60d17', roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.12, sheen: 0.4, sheenColor: new THREE.Color('#ff5a48') })));
    const sm = new THREE.InstancedMesh(new THREE.SphereGeometry(0.036, 10, 8), new THREE.MeshPhysicalMaterial({ color: '#e9b64a', roughness: 0.4, clearcoat: 0.6 }), seeds.length), o = new THREE.Object3D(); seeds.forEach((s, i) => { o.position.copy(shape(s)).multiplyScalar(0.972); o.lookAt(o.position.clone().add(s)); o.scale.set(0.72, 1.25, 0.6); o.updateMatrix(); sm.setMatrixAt(i, o.matrix); }); b.add(sm);
    const leaf = new THREE.PlaneGeometry(0.36, 0.86, 6, 14), q = leaf.attributes.position; for (let i = 0; i < q.count; i++) { const u = Math.min(1, Math.max(0, q.getY(i) / 0.86 + 0.5)), x = q.getX(i) * Math.max(0, Math.sin(Math.pow(u, 0.75) * Math.PI)) * 1.15; q.setXYZ(i, x, 0.06 + 0.2 * Math.sin(u * 2.7) - Math.abs(x) * 0.35, u * 0.86); } leaf.computeVertexNormals();
    const green = new THREE.MeshPhysicalMaterial({ color: '#3f8f2a', roughness: 0.5, side: THREE.DoubleSide, clearcoat: 0.3 }); for (let i = 0; i < 9; i++) { const f = new THREE.Mesh(leaf, green); f.position.y = 0.86; f.rotation.y = (i / 9) * Math.PI * 2 + (i % 2) * 0.2; f.scale.setScalar(0.85 + (i % 3) * 0.13); b.add(f); }
    const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.07, 0.4, 12), green); stem.position.y = 1.12; stem.rotation.z = 0.25; b.add(stem); return b;
  };
  const one = berry(), fruit = (small ? [[-asp + 0.3, -0.72, 0.24, 2.2, 0.5], [asp - 0.3, -0.74, 0.27, -2.3, 0.3], [asp - 0.62, -0.9, 0.17, 0.7, 0.5]] : [[-asp + 0.42, -0.72, 0.3, 2.2, 0.5], [asp - 0.42, -0.7, 0.34, -2.35, 0.3], [asp - 0.98, -0.84, 0.22, 0.8, 0.5]]).map(([x, y, s, a, tip], i) => { const b = i ? one.clone() : one; b.position.set(x, y, s * 0.45); b.scale.setScalar(s); b.rotation.set(tip, 0.4 * i, a, 'ZXY'); scene.add(b); mat.uniforms.uFruit.value[i].set((x + asp) / 2, (y + 1) / 2, s * 0.5); return b; });
  const sun = new THREE.DirectionalLight('#fff3ea', 2.4); sun.position.set(-3, 3.5, 4); scene.add(sun);

  // Spatula
  const knife = new THREE.Group(), steel = new THREE.MeshPhysicalMaterial({ color: '#eef0f4', metalness: 0.5, roughness: 0.28 }); knife.visible = false; scene.add(knife);
  const blade = new THREE.Mesh(new RoundedBoxGeometry(0.3, 2.3, 0.02, 4, 0.01), steel); blade.rotation.y = -0.5; knife.add(blade); const grip = new THREE.Mesh(new THREE.CapsuleGeometry(0.1, 0.8, 8, 20), new THREE.MeshPhysicalMaterial({ color: '#7a3d18', roughness: 0.35, clearcoat: 0.7 })); grip.position.set(0, -1.5, 0.12); knife.add(grip);

  const k = Math.min((2 * asp * (small ? 0.88 : 0.9)) / NW, (2 * 0.8) / 2.38) / 2, R = 0.128 * k * (small ? 1.05 : 1), hand = Math.max(R, small ? 0.045 : 0.036), cx = asp / 2 - (NW / 2) * k, cy = (small ? 0.74 : 0.64) - CY * k;
  const strokes = NAME.map((d) => { const p = new THREE.Path(); d(p); const n = Math.max(10, Math.ceil(p.getLength() * 16)); return p.getSpacedPoints(n).map((q) => [cx + (q.x + q.y * 0.05) * k, cy + q.y * k + Math.sin(q.x * 1.9) * 0.022 * k]); });
  const path = strokes.flatMap((s) => s.slice(1).map((q, i) => [...s[i], ...q])); let touched = false, pen = path.length, start = 0, wipe = -1, front = 0, written = false, mx = 0, my = 0;
  const label = () => { if (button) button.textContent = written ? 'Smooth the cream' : 'Write it again'; };
  const write = () => { written = true; label(); if (calm) { path.forEach((q) => finger(...q, R)); upload(); st.redraw(); } else { pen = 0; start = 0; } };
  const smooth = () => { touched = true; written = false; label(); pen = path.length; seed = Math.random() * 40; if (calm) { for (let j = 0; j < GH; j++) for (let i = 0; i < GW; i++) fresh(i, j); touch(0, GH); upload(); st.redraw(); } else { wipe = 0; front = 0; knife.visible = true; } };

  st.onResize = () => {};
  st.frame = (dt, t) => {
    if (pen < path.length && wipe < 0) { if (!start) start = t; const goal = Math.min(path.length, Math.floor((t - start) / 3.4 * path.length)); while (pen < goal) finger(...path[pen++], R); }
    if (wipe >= 0) {
      if (!wipe) wipe = t; const u = Math.min(1, (t - wipe) / 1.5), e = u * u * (3 - 2 * u), x = -0.25 + e * (asp + 0.5), to = Math.min(GW, Math.max(0, Math.floor(x * GH)));
      for (let j = 0; j < GH; j++) for (let i = front; i < to; i++) fresh(i, j); if (to > front) { front = to; touch(0, GH); }
      knife.position.set(x * 2 - asp, 0.05, 0.12); knife.rotation.z = Math.sin(u * 9) * 0.04; mat.uniforms.uKnife.value.set(x, 1); if (u >= 1) { wipe = -1; knife.visible = false; mat.uniforms.uKnife.value.set(-9, 0); }
    }
    upload(); const T = mat.uniforms.uTilt.value; T.x += (mx - T.x) * 0.06; T.y += (my - T.y) * 0.06;
  };
  let last = null; const at = (e) => { const b = canvas.getBoundingClientRect(); return [((e.clientX - b.left) / b.width) * asp, 1 - (e.clientY - b.top) / b.height]; };
  canvas.addEventListener('pointerdown', (e) => { if (wipe >= 0) return; touched = true; last = at(e); canvas.setPointerCapture(e.pointerId); finger(...last, last[0] + 0.001, last[1], hand); if (!written) { written = true; label(); } if (calm) { upload(); st.redraw(); } });
  canvas.addEventListener('pointermove', (e) => { if (!last || wipe >= 0) return; const q = at(e); if (Math.hypot(q[0] - last[0], q[1] - last[1]) < 0.006) return; finger(...last, ...q, hand); last = q; if (calm) { upload(); st.redraw(); } });
  const end = () => { last = null; }; canvas.addEventListener('pointerup', end); canvas.addEventListener('pointercancel', end);
  addEventListener('pointermove', (e) => { mx = (e.clientX / innerWidth) * 2 - 1; my = 1 - (e.clientY / innerHeight) * 2; }, { passive: true });
  button?.addEventListener('click', () => { if (wipe < 0) written ? smooth() : write(); });
  upload(); await st.start();
  // Written in view the first time; restored off screen if someone drew on it
  const restore = () => { wipe = -1; knife.visible = false; mat.uniforms.uKnife.value.set(-9, 0); last = null; for (let j = 0; j < GH; j++) for (let i = 0; i < GW; i++) fresh(i, j); path.forEach((q) => finger(...q, R)); pen = path.length; touch(0, GH); upload(); written = true; touched = false; label(); };
  let shown = false; new IntersectionObserver(([e]) => { if (!shown && e.intersectionRatio >= 0.45) { shown = true; write(); } else if (shown && !e.isIntersecting && touched) restore(); }, { threshold: [0, 0.45] }).observe(canvas);
}
