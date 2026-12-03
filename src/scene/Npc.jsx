import { useEffect, useMemo } from 'react';
import { useFrame } from '@react-three/fiber';
import { useGLTF } from '@react-three/drei';
import { AnimationMixer, Box3, Color, LoopRepeat, Vector3 } from 'three';
import { SkeletonUtils } from 'three-stdlib';
import { MODEL_URL } from './Character';
import { story } from '../lib/store';

// A supporting cast member built from the same CC0 model, re-coloured.
export default function Npc({ position = [0, 0, 0], yaw = 0, scale = 1, outfit = {}, clip = 'Idle', speed = 1 }) {
  const { scene, animations } = useGLTF(MODEL_URL);
  const { model, mixer, k, offsetY } = useMemo(() => {
    const model = SkeletonUtils.clone(scene);
    const box = new Box3().setFromObject(scene);
    const k = 1.74 / box.getSize(new Vector3()).y;
    const mixer = new AnimationMixer(model);
    const clipData = animations.find((a) => a.name === clip) || animations[0];
    const action = mixer.clipAction(clipData);
    action.setLoop(LoopRepeat, Infinity).play();
    action.time = Math.random() * clipData.duration;
    return { model, mixer, k, offsetY: -box.min.y * k };
  }, [scene, animations, clip]);

  useEffect(() => {
    model.traverse((o) => {
      if (!o.isMesh) return;
      o.frustumCulled = false;
      if (o.name === 'Backpack') {
        o.visible = false;
        return;
      }
      o.castShadow = story.tier === 'high';
      o.material = o.material.clone();
      const n = o.material.name;
      const hex = outfit[n] || (n === 'Green' ? outfit.Purple : n === 'LightGreen' ? outfit.White : n === 'Brown2' || n === 'Brown' ? outfit.LightBlue : undefined);
      if (hex) o.material.color = new Color(hex);
      o.material.roughness = 0.7;
      o.material.metalness = 0;
    });
  }, [model, outfit]);

  useFrame((_, dt) => mixer.update(Math.min(dt, 0.05) * speed));

  return (
    <group position={position} rotation={[0, yaw, 0]} scale={scale}>
      <group scale={k} position={[0, offsetY, 0]}>
        <primitive object={model} />
      </group>
    </group>
  );
}
