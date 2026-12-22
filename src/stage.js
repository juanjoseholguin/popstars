// Studio light, a loop that only runs in view, resolution that adapts to the machine
import * as THREE from 'three';

export const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

// Integrated graphics: fewer pixels, 30 fps
export const lite = (() => { try { const g = document.createElement('canvas').getContext('webgl', { powerPreference: 'high-performance' }), x = g.getExtension('WEBGL_debug_renderer_info'), n = x ? g.getParameter(x.UNMASKED_RENDERER_WEBGL) : ''; g.getExtension('WEBGL_lose_context')?.loseContext(); return /Intel|UHD|Iris|SwiftShader|Basic Render|Radeon(\(TM\))?( Vega \d+)? Graphics/i.test(n) && !/\bArc\b/.test(n); } catch { return false; } })();
export const fitRatio = (w, h, max, budget = lite ? 0.75e6 : 2.6e6) => Math.min(devicePixelRatio, max, Math.sqrt(budget / Math.max(1, w * h)));

export function studioEnv(renderer, strips) {
  const s = new THREE.Scene();
  s.add(new THREE.Mesh(new THREE.SphereGeometry(50), new THREE.MeshBasicMaterial({ color: '#0b0a14', side: THREE.BackSide })));
  for (const [c, x, y, z, w, h, k] of strips) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide }));
    m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m);
  }
  const p = new THREE.PMREMGenerator(renderer), t = p.fromScene(s, 0.02).texture; p.dispose(); return t;
}

export function createStage(canvas, { fov = 28, dpr = 1.5, strips, shadows = true, exposure = 1 }) {
  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'high-performance' }); renderer.debug.checkShaderErrors = import.meta.env.DEV;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = exposure;
  renderer.shadowMap.enabled = shadows; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false; renderer.shadowMap.needsUpdate = true;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(fov, 1, 0.1, 100);
  scene.environment = studioEnv(renderer, strips);
  let cut = 1, on = false, ready = false, last = 0, raf = 0, slow = 0, warm = 0;
  const st = { renderer, scene, camera, onResize: null, frame: null, w: 1, h: 1 };
  function size() {
    st.w = canvas.clientWidth || 1; st.h = canvas.clientHeight || 1;
    renderer.setPixelRatio(fitRatio(st.w, st.h, dpr) * cut); renderer.setSize(st.w, st.h, false);
    camera.aspect = st.w / st.h; st.onResize?.(st.w, st.h); camera.updateProjectionMatrix();
    if (ready && !on) renderer.render(scene, camera);
  }
  function tick(now) {
    if (!on) return;
    const gap = now - raf; raf = now;
    if (gap < 400 && warm++ > 12) { slow += ((gap > 30 ? 1 : 0) - slow) * 0.1; if (slow > 0.6 && cut > 0.6 && document.hasFocus()) { cut *= 0.8; slow = 0; warm = 0; size(); } }
    const ms = now - last;
    if (!lite || ms > 28) { last = now; st.frame?.(Math.min(ms / 1000, 0.05), now / 1000); renderer.render(scene, camera); }
    if (calm) { on = false; return; }
    requestAnimationFrame(tick);
  }
  st.start = async () => {
    size(); new ResizeObserver(size).observe(canvas);
    try { await renderer.compileAsync(scene, camera); } catch {}
    ready = true;
    new IntersectionObserver(([e]) => { const was = on; on = e.isIntersecting; if (on && !was) { last = raf = performance.now(); warm = 0; requestAnimationFrame(tick); } }, { rootMargin: '0px' }).observe(canvas);
  };
  st.redraw = () => { if (ready && !on) { st.frame?.(0, 0); renderer.render(scene, camera); } };
  return st;
}

export const canvasTex = (w, h, draw, srgb = true) => {
  const c = Object.assign(document.createElement('canvas'), { width: w, height: h }); draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};

