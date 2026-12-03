// Web-optimises the Blender export of the photoreal-pipeline character (see hl_export_web_v06.py):
//   keep the clips the portfolio uses plus Point/Celebrate, fold the blink/morph clip (Idle_face) into Idle and Idle_Neutral,
//   then dedupe/weld/resample/prune/quantize and meshopt-compress.
// Usage: node scripts/character/optimize-human.mjs <input.glb> <output.glb>
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { dedup, prune, resample, weld, quantize } from '@gltf-transform/functions';
import { MeshoptEncoder } from 'meshoptimizer';

const [input, output] = process.argv.slice(2);
if (!input || !output) throw new Error('Usage: node scripts/character/optimize-human.mjs <input.glb> <output.glb>');

const KEEP = new Set(['Idle', 'Idle_Neutral', 'Walk', 'Run', 'Wave', 'Interact', 'Point', 'Celebrate']);

await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const doc = await io.read(input);
const root = doc.getRoot();
const byName = Object.fromEntries(root.listAnimations().map((a) => [a.getName(), a]));

const face = byName.Idle_face;
if (face) {
  for (const target of [byName.Idle, byName.Idle_Neutral].filter(Boolean)) {
    for (const ch of face.listChannels()) {
      const s = ch.getSampler();
      const s2 = doc.createAnimationSampler().setInput(s.getInput()).setOutput(s.getOutput()).setInterpolation(s.getInterpolation());
      const c2 = doc.createAnimationChannel().setTargetNode(ch.getTargetNode()).setTargetPath(ch.getTargetPath()).setSampler(s2);
      target.addSampler(s2).addChannel(c2);
    }
  }
  face.dispose();
}
for (const anim of root.listAnimations()) {
  if (!KEEP.has(anim.getName())) anim.dispose();
}
await doc.transform(dedup(), weld(), resample(), prune(), quantize());
doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
await io.write(output, doc);
console.log('wrote', output, 'clips:', root.listAnimations().map((a) => a.getName()).join(', '));
