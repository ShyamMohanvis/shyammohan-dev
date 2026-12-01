import { useEffect, useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { Color, Vector3 } from 'three';
import { story } from '../lib/store';
import { damp } from '../lib/world';

// Point lights are expensive in a forward renderer, and this world has dozens
// of lanterns and windows. Instead of one light per prop, props register an
// "anchor" and a small fixed pool of real lights is reassigned every frame to
// the nearest anchors. The light count never changes, so shaders never recompile.
const anchors = new Set();

export function GlowLight({ position, color = '#ffb86b', intensity = 8, distance = 14, flicker = 0 }) {
  const anchor = useMemo(
    () => ({ pos: new Vector3(...position), color: new Color(color), intensity, distance, flicker }),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [],
  );
  useEffect(() => {
    anchors.add(anchor);
    return () => anchors.delete(anchor);
  }, [anchor]);
  return null;
}

export function LightPool() {
  const size = story.tier === 'high' ? 6 : 3;
  const refs = useRef([]);
  const state = useMemo(() => Array.from({ length: size }, () => ({ i: 0 })), [size]);

  useFrame((_, delta) => {
    const dt = Math.min(delta, 0.05);
    const list = [...anchors]
      .map((a) => ({ a, d: a.pos.distanceToSquared(story.pos) }))
      .sort((x, y) => x.d - y.d)
      .slice(0, size);
    for (let n = 0; n < size; n++) {
      const light = refs.current[n];
      if (!light) continue;
      const pick = list[n];
      if (!pick) {
        state[n].i = damp(state[n].i, 0, 8, dt);
        light.intensity = state[n].i;
        continue;
      }
      const { a, d } = pick;
      const fade = 1 - Math.min(1, Math.max(0, (Math.sqrt(d) - a.distance * 1.4) / (a.distance * 1.2)));
      const flick = a.flicker ? 1 + Math.sin(story.time * 11 + n) * a.flicker : 1;
      const target = a.intensity * 2.4 * fade * flick;
      light.position.copy(a.pos);
      light.color.copy(a.color);
      light.distance = a.distance;
      state[n].i = damp(state[n].i, target, 10, dt);
      light.intensity = state[n].i;
    }
  });

  return (
    <>
      {state.map((_, n) => (
        <pointLight key={n} ref={(el) => (refs.current[n] = el)} intensity={0} decay={1.6} />
      ))}
    </>
  );
}
