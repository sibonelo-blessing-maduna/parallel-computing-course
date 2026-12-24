// The home page scene: the 3D models from the videos, in one continuous space.
// Geometry and materials follow the video scenes: chip L1 Ch1, compute node L1 Ch4, torus L2 Ch7, hypercube L2 Ch8.
// Fork-join (L4 Ch2) was flat in the video; here the teams of 3, 4 and 2 threads wind around the master thread.
import * as THREE from './vendor/three.module.min.js';

const root = document.querySelector('.scene'), canvas = root.querySelector('canvas');
const labels = Object.fromEntries([...root.querySelectorAll('a')].map(a => [a.dataset.model, a]));
const still = matchMedia('(prefers-reduced-motion: reduce)');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));

const scene = new THREE.Scene(), VIEW = 10, EL = 0.5, DIST = VIEW / 2 / Math.tan(Math.PI * 13 / 180);
const camera = new THREE.PerspectiveCamera(26, 1, 1, 200);
camera.position.set(0, Math.sin(EL) * DIST, Math.cos(EL) * DIST);
camera.lookAt(0, 0, 0);
const up = new THREE.Vector3(0, Math.cos(EL), -Math.sin(EL));
scene.add(new THREE.HemisphereLight(0xdfe6ef, 0x0c0d0f, 1.3));
const key = new THREE.DirectionalLight(0xffffff, 1.9); key.position.set(6, 12, 8); scene.add(key);
const rim = new THREE.DirectionalLight(0xe0a774, 0.8); rim.position.set(-8, 4, -6); scene.add(rim);
const floor = new THREE.GridHelper(120, 80, 0x1b1e22, 0x1b1e22); floor.position.y = -5; scene.add(floor);

const TEAL = new THREE.Color(0x5fc2a6), CALM = new THREE.Color(0x2f6f62), COPPER = 0xe0a774;
const solid = (color, glow = 0) => new THREE.MeshStandardMaterial({ color, roughness: 0.5, metalness: 0.12, emissive: color, emissiveIntensity: glow });
const line = (opacity) => new THREE.LineBasicMaterial({ color: 0xc9cbcf, transparent: true, opacity });
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const box = (w, h, d, mat, x, y, z, edge = 0.4) => {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y, z);
  if (edge) m.add(new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry), line(edge)));
  return m;
};
// Many copies of one shape in a single draw call.
function copies(geo, mat, spots, offset = V(0, 0, 0)) {
  const mesh = new THREE.InstancedMesh(geo, mat, spots.length), m = new THREE.Matrix4();
  spots.forEach((p, i) => mesh.setMatrixAt(i, m.makeTranslation(p.x + offset.x, p.y + offset.y, p.z + offset.z)));
  return mesh;
}
function links(pairs, r, mat) {
  const mesh = new THREE.InstancedMesh(new THREE.CylinderGeometry(r, r, 1, 10), mat, pairs.length), o = new THREE.Object3D(), y = V(0, 1, 0);
  pairs.forEach(([a, b], i) => {
    o.position.copy(a).add(b).multiplyScalar(0.5);
    o.quaternion.setFromUnitVectors(y, b.clone().sub(a).normalize());
    o.scale.set(1, a.distanceTo(b), 1); o.updateMatrix(); mesh.setMatrixAt(i, o.matrix);
  });
  return mesh;
}
const ball = (r) => new THREE.Mesh(new THREE.SphereGeometry(r, 20, 14), new THREE.MeshBasicMaterial({ color: 0xffd9b0 }));
const ease = (x) => x * x * (3 - 2 * x);
// Move a packet through a list of points, one hop at a time, resting briefly on each.
const hop = (packet, path, t) => {
  const s = t % (path.length - 1), i = Math.floor(s);
  packet.position.lerpVectors(path[i], path[i + 1], ease(Math.min(1, (s - i) / 0.75)));
};

function chip() {
  const g = new THREE.Group(), pins = [];
  g.add(box(11, 0.5, 11, solid(0x1c1f23), 0, -0.25, 0, 0.5));
  for (let i = 0; i < 18; i++) for (const s of [-1, 1]) pins.push([V(-5.1 + i * 0.6, -0.4, s * 5.45), V(-5.1 + i * 0.6, -0.4, s * 5.95)], [V(s * 5.45, -0.4, -5.1 + i * 0.6), V(s * 5.95, -0.4, -5.1 + i * 0.6)]);
  g.add(links(pins, 0.1, new THREE.MeshStandardMaterial({ color: 0x8e9196, metalness: 0.6, roughness: 0.35 })));
  const cores = [0, 1, 2, 3].map(i => { const m = box(3.9, 0.5, 3.9, solid(0x5fc2a6, 0.2), (i % 2 - 0.5) * 4.5, 0.25, (Math.floor(i / 2) - 0.5) * 4.5, 0.6); g.add(m); return m; });
  return { g, size: 8.3, tilt: 0.12, tick: t => cores.forEach((m, i) => { const k = 0.5 + 0.5 * Math.sin(t * 0.8 - i * 0.9); m.material.color.lerpColors(CALM, TEAL, k); m.material.emissive.copy(m.material.color); m.position.y = 0.25 + 0.35 * k; }) };
}
function torus() {
  const g = new THREE.Group(), R = 3.4, r = 1.5, at = (a, b) => V((R + r * Math.cos(b)) * Math.cos(a), r * Math.sin(b), (R + r * Math.cos(b)) * Math.sin(a));
  const n = 8, m = 4, spot = (i, j) => at(i / n * 2 * Math.PI, j / m * 2 * Math.PI + Math.PI / 4), spots = [], pairs = [];
  for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { spots.push(spot(i, j)); pairs.push([spot(i, j), spot(i + 1, j)], [spot(i, j), spot(i, j + 1)]); }
  const skin = new THREE.TorusGeometry(R, r, 20, 72); skin.rotateX(Math.PI / 2);
  g.add(new THREE.Mesh(skin, new THREE.MeshStandardMaterial({ color: 0x35557f, roughness: 0.35, transparent: true, opacity: 0.2, depthWrite: false })));
  g.add(new THREE.LineSegments(new THREE.WireframeGeometry(skin), new THREE.LineBasicMaterial({ color: 0x6fa2e8, transparent: true, opacity: 0.1 })));
  g.add(links(pairs, 0.06, solid(0x7b8189, 0.1)), copies(new THREE.BoxGeometry(0.62, 0.3, 0.62), solid(0x4b5057), spots));
  g.add(copies(new THREE.BoxGeometry(0.38, 0.3, 0.38), solid(0x5fc2a6, 0.35), spots, V(0, 0.3, 0)), copies(new THREE.BoxGeometry(0.26, 0.14, 0.26), solid(0x6fa2e8, 0.4), spots, V(0, 0.52, 0)));
  const packet = ball(0.24), path = [];
  for (let i = 0; i <= n; i++) path.push(spot(i, 0));       // once around the long way, back to the start
  for (let j = 1; j <= m; j++) path.push(spot(0, j));       // then once around the short way
  g.add(packet);
  return { g, size: 5.1, tilt: 0.3, tick: t => hop(packet, path, t * 0.6) };
}
function hypercube() {
  const g = new THREE.Group(), D = [V(2.4, 0, 0), V(0, 2.4, 0), V(0, 0, -2.4), V(4.3, 0.7, 0.5)], mid = D.reduce((a, d) => a.addScaledVector(d, 0.5), V(0, 0, 0));
  const spots = [...Array(16)].map((_, i) => D.reduce((p, d, k) => (i >> k & 1 ? p.add(d) : p), V(0, 0, 0)).sub(mid)), inner = [], outer = [];
  for (let i = 0; i < 16; i++) for (let k = 0; k < 4; k++) if (!(i >> k & 1)) (k === 3 ? outer : inner).push([spots[i], spots[i | 1 << k]]);
  g.add(links(inner, 0.055, solid(0x858b94, 0.12)), links(outer, 0.045, solid(0xb79bde, 0.3)));
  g.add(copies(new THREE.SphereGeometry(0.3, 28, 18), solid(0x5fc2a6, 0.25), spots));
  const packet = ball(0.4); g.add(packet);
  const path = [0, 1, 3, 7, 15, 14, 12, 8, 0].map(i => spots[i]);   // 0000 to 1111 in four hops, and back
  return { g, size: 4.15, tilt: 0.1, tick: t => hop(packet, path, t * 0.5) };
}
function node() {
  const g = new THREE.Group(), lamps = [];
  g.add(box(10, 0.3, 7.4, solid(0x2b2521), 0, -0.15, 0, 0.45));
  for (const x of [-2.5, 2.1]) {
    const cpu = box(1.9, 0.4, 1.9, solid(0x5fc2a6, 0.3), x, 0.2, 0.2, 0.6); g.add(cpu); lamps.push(cpu);
    for (const z of [-2.5, -1.9, 2.3, 2.9]) g.add(box(3.4, 0.9, 0.2, solid(0x6fa2e8, 0.2), x, 0.45, z, 0.3));
  }
  g.add(box(0.9, 0.5, 3.2, solid(0xb79bde, 0.25), 4.35, 0.25, 0.2, 0.4));
  return { g, size: 6.9, tilt: 0.12, tick: t => lamps.forEach((m, i) => { m.material.emissiveIntensity = 0.3 + 0.3 * Math.sin(t * 0.9 + i * Math.PI); }) };
}

const SPIN = 2 * Math.PI / 15;   // every model makes one full turn in 15 seconds
const TEAMS = [3, 4, 2], WAVES = 5;
let ribbon = null;
function forkJoin(width) {
  const g = new THREE.Group(), half = width / 2, step = width / TEAMS.length, serial = 0.16;
  // Distance from the master line: 0 while serial, 1 while the team is running.
  const spread = u => { const a = (u - serial) / 0.2, b = (1 - serial - u) / 0.2; return ease(Math.max(0, Math.min(1, a, b))); };
  const point = (r, k, u, R) => { const a = k / TEAMS[r] * 2 * Math.PI + 0.5, s = R * spread(u); return V(-half + (r + u) * step, Math.sin(a) * s, Math.cos(a) * s); };
  const R = Math.min(0.95, step * 0.2), groups = TEAMS.map((n, r) => {
    const team = new THREE.Group();
    for (let k = 0; k < n; k++) {
      const pts = [...Array(41)].map((_, i) => point(r, k, serial + i / 40 * (1 - 2 * serial), R));
      team.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 90, 0.05, 8), solid(k ? 0x5fc2a6 : COPPER, 0.3)));
    }
    g.add(team); return team;
  });
  const master = [];
  TEAMS.forEach((_, r) => master.push([point(r, 0, 0, R), point(r, 0, serial, R)], [point(r, 0, 1 - serial, R), point(r, 0, 1, R)]));
  g.add(links(master, 0.06, solid(COPPER, 0.35)));
  const work = new THREE.InstancedMesh(new THREE.SphereGeometry(0.12, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffd9b0 }), WAVES * 4), m = new THREE.Matrix4(), axis = V(1, 0, 0);
  work.frustumCulled = false; g.add(work);
  return { g, tick: t => {
    groups.forEach((x, r) => { x.rotation.x = t * SPIN + r; });
    for (let w = 0; w < WAVES; w++) {
      const at = ((t * 0.025 + w / WAVES) % 1) * TEAMS.length, r = Math.min(TEAMS.length - 1, Math.floor(at));
      for (let k = 0; k < 4; k++) { const p = point(r, k % TEAMS[r], at - r, R).applyAxisAngle(axis, groups[r].rotation.x); work.setMatrixAt(w * 4 + k, m.makeTranslation(p.x, p.y, p.z)); }
    }
    work.instanceMatrix.needsUpdate = true;
  } };
}

const models = { chip: chip(), torus: torus(), hypercube: hypercube(), node: node() };
Object.values(models).forEach((x, i) => {
  x.holder = new THREE.Group(); x.holder.rotation.x = x.tilt; x.holder.add(x.g); x.turn = 0.6 + i * 0.4; scene.add(x.holder);
});

let W = 0, H = 0;
const place = (y, x = 0) => up.clone().multiplyScalar(y).add(V(x, 0, 0));
function layout() {
  W = root.clientWidth; H = root.clientHeight;
  renderer.setSize(W, H, false); camera.aspect = W / H; camera.updateProjectionMatrix();
  const wide = VIEW * W / H, tall = W / H < 1.25;
  const spots = tall ? [[-0.25, 3], [0.25, 3], [-0.25, -0.5], [0.25, -0.5]] : [[-0.365, 1.3], [-0.122, 1.5], [0.128, 1.5], [0.365, 1.3]];
  const r = tall ? Math.min(wide * 0.235, 1.7) : Math.min(wide * 0.122, 3.15), line = tall ? -3.7 : -3.55;
  const label = (a, x, y) => { a.style.left = (x / wide + 0.5) * 100 + '%'; a.style.top = (0.5 - y / VIEW) * 100 + '%'; };
  Object.entries(models).forEach(([name, m], i) => {
    const x = spots[i][0] * wide, y = spots[i][1];
    m.holder.position.copy(place(y, x)); m.holder.scale.setScalar(r / m.size);
    label(labels[name], x, y); labels[name].style.setProperty('--r', r / VIEW * H + 'px');
  });
  if (ribbon) { scene.remove(ribbon.g); ribbon.g.traverse(o => { o.geometry?.dispose(); o.material?.dispose(); }); }
  ribbon = forkJoin(wide * 1.12); ribbon.g.position.copy(place(line)); scene.add(ribbon.g);
  label(labels.fork, 0, line); labels.fork.style.setProperty('--r', 0.9 / VIEW * H + 'px');
}

let clock = 4, before = 0, visible = true, frame = 0;
function draw(now) {
  const dt = Math.min(0.25, (now - before) / 1000); before = now;
  if (!still.matches) {
    clock += dt;
    for (const m of Object.values(models)) m.turn += dt * SPIN;
  }
  for (const m of Object.values(models)) { m.g.rotation.y = m.turn; m.tick(clock); }
  ribbon.tick(clock);
  renderer.render(scene, camera);
  frame = visible && !still.matches ? requestAnimationFrame(draw) : 0;
}
const wake = () => { if (!frame) { before = performance.now(); frame = requestAnimationFrame(draw); } };
new ResizeObserver(() => { if (root.clientWidth !== W || root.clientHeight !== H) { layout(); wake(); } }).observe(root);
new IntersectionObserver(([e]) => { visible = e.isIntersecting; if (visible) wake(); }).observe(root);
still.addEventListener('change', wake);
layout();
root.classList.add('live');
wake();
