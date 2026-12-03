import { createHash } from 'node:crypto';
import { readFile, writeFile } from 'node:fs/promises';
import { extname } from 'node:path';
import { Box3, Group, LoadingManager, Vector3 } from 'three';
import { USDLoader } from 'three/addons/loaders/USDLoader.js';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, flatten, join, meshopt, prune, simplify, weld } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';

const [input, output, heightText, report] = process.argv.slice(2);
const height = Number(heightText);
if (!input || extname(input) !== '.usda' || !output || extname(output) !== '.glb' || !(height > 0) || !report) {
  throw new Error('Usage: node scripts/assets/convert-sand3d.mjs <source.usda> <output.glb> <height-m> <report.json>');
}

const bytes = await readFile(input);
const source = bytes.toString('utf8');
if (!source.startsWith('#usda ') || /@[^@]+@/.test(source)) {
  throw new Error('The converter accepts standalone USDA geometry with embedded material definitions.');
}
const manager = new LoadingManager().setURLModifier((url) => {
  throw new Error(`External resource blocked during conversion: ${url}`);
});
const asset = new USDLoader(manager).parse(source);
asset.updateMatrixWorld(true);
const bounds = new Box3().setFromObject(asset);
const size = bounds.getSize(new Vector3());
if (bounds.isEmpty() || !size.toArray().every(Number.isFinite) || size.y <= 0) throw new Error('Invalid asset bounds.');
const center = bounds.getCenter(new Vector3());
const model = new Group();
const normalized = new Group();
asset.position.sub(new Vector3(center.x, bounds.min.y, center.z));
normalized.add(asset);
normalized.scale.setScalar(height / size.y);
model.add(normalized);

let meshes = 0;
const materials = new Set();
model.traverse((node) => {
  if (!node.isMesh) return;
  const position = node.geometry.getAttribute('position');
  if (position.count < 3 || !position.array.every(Number.isFinite)) throw new Error('Invalid mesh geometry.');
  meshes++;
  for (const material of [node.material].flat()) {
    if (Object.values(material).some((value) => value?.isTexture)) throw new Error('Unexpected texture dependency.');
    materials.add(material.name || material.type);
  }
});
if (!meshes) throw new Error('No compatible USD meshes found.');

// For binary exports, Three.js reads its generated Blob through FileReader.
globalThis.FileReader = class {
  async readAsArrayBuffer(blob) {
    this.result = await blob.arrayBuffer();
    this.onloadend?.();
  }
};

const binary = await new GLTFExporter().parseAsync(model, { binary: true });
await Promise.all([MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const doc = await io.readBinary(new Uint8Array(binary));
await doc.transform(dedup(), flatten(), join({ keepNamed: false }), weld(),
  simplify({ simplifier: MeshoptSimplifier, ratio: 0.52, error: 0.003 }), prune(), meshopt({ encoder: MeshoptEncoder, level: 'high' }));
const glb = await io.writeBinary(doc);
await writeFile(output, glb);

model.updateMatrixWorld(true);
const outputBounds = new Box3().setFromObject(model);
const sha256 = (data) => createHash('sha256').update(data).digest('hex');
await writeFile(report, JSON.stringify({
  inputSha256: sha256(bytes), outputSha256: sha256(glb), sourceBytes: bytes.length, outputBytes: glb.length,
  sourceAxis: source.match(/upAxis\s*=\s*"([XYZ])"/)?.[1] || 'Y',
  outputAxis: 'Y', textureDependencies: [], meshCount: meshes, materials: [...materials],
  drawPrimitives: doc.getRoot().listMeshes().reduce((count, mesh) => count + mesh.listPrimitives().length, 0),
  outputBoundsMeters: { min: outputBounds.min.toArray(), max: outputBounds.max.toArray() },
  triangles: doc.getRoot().listMeshes().flatMap((mesh) => mesh.listPrimitives())
    .reduce((count, primitive) => count + (primitive.getIndices()?.getCount() || primitive.getAttribute('POSITION').getCount()) / 3, 0),
}, null, 2) + '\n');
