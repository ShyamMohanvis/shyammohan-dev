// Builds web-ready character GLBs from the Quaternius "Ultimate Animated
// Character Pack" models (CC0, via poly.pizza):
//   keep only the animation clips the site uses, strip the armature prefix,
//   then dedupe/weld/prune and meshopt-compress.
// Usage: node scripts/optimize-model.mjs <input.glb> <output.glb>
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, prune, resample, weld, quantize } from '@gltf-transform/functions';
import { MeshoptEncoder } from 'meshoptimizer';
import { EXTMeshoptCompression } from '@gltf-transform/extensions';

const [input, output] = process.argv.slice(2);
if (!input || !output) throw new Error('Usage: node scripts/optimize-model.mjs <input.glb> <output.glb>');

const KEEP = new Set(['Idle', 'Idle_Neutral', 'Walk', 'Run', 'Wave', 'Interact', 'Run_Back']);

await MeshoptEncoder.ready;
const io = new NodeIO()
  .registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ 'meshopt.encoder': MeshoptEncoder });

const doc = await io.read(input);
const root = doc.getRoot();
for (const anim of root.listAnimations()) {
  const name = anim.getName().replace('CharacterArmature|', '');
  if (!KEEP.has(name)) anim.dispose();
  else anim.setName(name);
}
// resample() drops redundant keyframes, so exports that sample every bone on every frame
// (Blender's glTF exporter) shrink back to only the channels that actually move.
await doc.transform(dedup(), weld(), resample(), prune(), quantize());
doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
await io.write(output, doc);
console.log('wrote', output);
