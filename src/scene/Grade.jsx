import { useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { Bloom, BrightnessContrast, EffectComposer, HueSaturation, Noise, ToneMapping, Vignette } from '@react-three/postprocessing';
import { BlendFunction, ToneMappingMode } from 'postprocessing';
import { story } from '../lib/store';
import { GLOBAL, blendGrade, newGrade } from '../lib/look';

// High-tier post-processing chain: Bloom (HDR) -> ToneMapping -> Grade -> Vignette -> Noise.
// Dynamically reduces expensive full-screen passes during fast camera movement to preserve 60 FPS.
export default function Grade({ quality = 1 }) {
  const bloom = useRef();
  const hue = useRef();
  const bc = useRef();
  const vig = useRef();
  const noise = useRef();
  const g = useMemo(newGrade, []);

  useFrame(() => {
    blendGrade(story.progress, g);
    const intro = story.entered ? 1 : story.intro;
    const isMoving = story.speed > 0.35;

    if (bloom.current) {
      bloom.current.intensity = isMoving ? g.bloom * 0.8 : g.bloom;
      bloom.current.luminanceMaterial.threshold = g.threshold;
    }
    if (hue.current) hue.current.saturation = g.saturation;
    if (bc.current) {
      bc.current.brightness = (g.exposure * GLOBAL.baseExposure - 1) * 0.35 - (1 - intro) * 0.08;
      bc.current.contrast = g.contrast;
    }
    if (vig.current) vig.current.darkness = g.vignette;
    if (noise.current) {
      // Film grain is imperceptible during rapid travel; disable soft-light pass during movement
      noise.current.blendMode.opacity.value = isMoving ? 0 : quality ? GLOBAL.grain : 0;
    }
  });

  const mode = GLOBAL.tone === 'AGX' ? ToneMappingMode.AGX : ToneMappingMode.ACES_FILMIC;
  return (
    <EffectComposer multisampling={0} disableNormalPass>
      <Bloom ref={bloom} mipmapBlur luminanceThreshold={0.88} luminanceSmoothing={0.2} intensity={quality ? 0.3 : 0} radius={0.55} />
      <ToneMapping mode={mode} />
      <HueSaturation ref={hue} saturation={0} />
      <BrightnessContrast ref={bc} brightness={0} contrast={0} />
      <Vignette ref={vig} offset={GLOBAL.vignetteOffset} darkness={0.4} />
      <Noise ref={noise} premultiply blendFunction={BlendFunction.SOFT_LIGHT} opacity={quality ? GLOBAL.grain : 0} />
    </EffectComposer>
  );
}
