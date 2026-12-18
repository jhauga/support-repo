import * as THREE from "three";
import { STLLoader } from "three/addons/STLLoader.js";
import { OrbitControls } from "three/addons/OrbitControls.js";

// G-code and the STL files use Z up, so the camera up vector is Z.
function makeViewer(container, target, distance) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xffffff);
  const camera = new THREE.PerspectiveCamera(40, 1, 1, 2000);
  camera.up.set(0, 0, 1);
  camera.position.set(target.x + distance, target.y - distance, target.z + distance * 0.8);
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  container.appendChild(renderer.domElement);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.copy(target);
  controls.update();

  scene.add(new THREE.AmbientLight(0xffffff, 0.8));
  const sun = new THREE.DirectionalLight(0xffffff, 2);
  sun.position.set(100, -150, 200);
  scene.add(sun);

  function resize() {
    const w = container.clientWidth, h = container.clientHeight;
    renderer.setSize(w, h);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }
  window.addEventListener("resize", resize);
  resize();
  renderer.setAnimationLoop(() => renderer.render(scene, camera));
  return scene;
}

function addBed(scene, cx, cy) {
  const grid = new THREE.GridHelper(220, 22, 0x889, 0xccd);
  grid.rotation.x = Math.PI / 2;
  grid.position.set(cx, cy, 0);
  scene.add(grid);
}

// Models: the STL files are already placed on the plate, around the origin.
const modelScene = makeViewer(document.getElementById("models"), new THREE.Vector3(-10, 0, 10), 90);
const grid = new THREE.GridHelper(120, 12, 0x889, 0xccd);
grid.rotation.x = Math.PI / 2;
grid.position.set(-10, 0, 0);
modelScene.add(grid);
const loader = new STLLoader();
for (const [file, color] of [["models/base.stl", 0x3a7bd5], ["models/bolt.stl", 0xe08a2e]]) {
  loader.load(file, (geometry) => {
    geometry.computeVertexNormals();
    modelScene.add(new THREE.Mesh(geometry, new THREE.MeshStandardMaterial({ color, roughness: 0.6 })));
  });
}

// Toolpath: extruding G0/G1 moves, absolute XYZ and E (M82) as written by the slicer.
const pathScene = makeViewer(document.getElementById("toolpath"), new THREE.Vector3(110, 110, 10), 150);
addBed(pathScene, 110, 110);
const status = document.getElementById("gcodeStatus");
const slider = document.getElementById("layers");
const out = document.getElementById("layerOut");

fetch("gcode/fastener-test.gcode")
  .then((r) => {
    if (!r.ok) throw new Error("HTTP " + r.status);
    return r.text();
  })
  .then((text) => {
    const layers = [];
    let cur = null;
    let x = 0, y = 0, z = 0, e = 0;
    for (const raw of text.split("\n")) {
      if (raw.startsWith(";LAYER_CHANGE")) {
        cur = [];
        layers.push(cur);
        continue;
      }
      const line = raw.split(";")[0].trim();
      if (!line) continue;
      if (line.startsWith("G92")) {
        const m = /E(-?[\d.]+)/.exec(line);
        if (m) e = parseFloat(m[1]);
        continue;
      }
      if (!/^G[01]\s/.test(line)) continue;
      const nx = /X(-?[\d.]+)/.exec(line), ny = /Y(-?[\d.]+)/.exec(line);
      const nz = /Z(-?[\d.]+)/.exec(line), ne = /E(-?[\d.]+)/.exec(line);
      const px = x, py = y;
      if (nx) x = parseFloat(nx[1]);
      if (ny) y = parseFloat(ny[1]);
      if (nz) z = parseFloat(nz[1]);
      let extruding = false;
      if (ne) {
        const v = parseFloat(ne[1]);
        extruding = v > e && (nx || ny);
        e = v;
      }
      if (extruding && cur) cur.push(px, py, z, x, y, z);
    }

    const group = new THREE.Group();
    const low = new THREE.Color(0x1b2a6b), high = new THREE.Color(0xf2c14e);
    layers.forEach((pts, i) => {
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
      const c = low.clone().lerp(high, i / Math.max(1, layers.length - 1));
      group.add(new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: c })));
    });
    pathScene.add(group);

    slider.max = layers.length;
    slider.value = layers.length;
    const update = () => {
      const n = Number(slider.value);
      group.children.forEach((child, i) => (child.visible = i < n));
      out.textContent = n + " / " + layers.length;
    };
    slider.addEventListener("input", update);
    update();
    status.textContent = layers.length + " layers loaded.";
  })
  .catch((err) => {
    status.textContent = "Could not load G-code: " + err.message;
  });
