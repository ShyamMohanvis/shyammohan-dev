import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, meshopt, prune, resample, simplify, sparse, textureCompress, weld } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
import sharp from 'sharp';

await Promise.all([MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
for (const [name, resolution, ratio, error] of [['shyam_hero', 1536, 0.33, 0.001], ['shyam_hero_mobile', 1024, 0.18, 0.002]]) {
  const doc = await io.read('public/models/grab3d_businessman_rigged.glb');
  await doc.transform(dedup(), weld(), simplify({ simplifier: MeshoptSimplifier, ratio, error }), resample(), prune(), sparse(),
    textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [resolution, resolution] }),
    meshopt({ encoder: MeshoptEncoder, level: 'high' }));
  await io.write(`public/models/${name}.glb`, doc);
}
