import { Suspense, useRef, useState } from 'react';
import { useFrame } from '@react-three/fiber';
import { story } from '../lib/store';

// Mount nearby sets before they are visible, with a wider buffer on the high tier.
export default function Zone({ z0, z1, margin = 45, arrival = false, children }) {
  const ref = useRef();
  const low = story.tier === 'low';
  const [mounted, setMounted] = useState(arrival);
  const mountAhead = low ? 66 : 95;
  const unmountAt = low ? 108 : 150;

  useFrame(() => {
    const z = story.pos.z;
    const dist = z > z0 ? z - z0 : z < z1 ? z1 - z : 0;

    if (!mounted && (arrival || story.entered) && dist < mountAhead) {
      setMounted(true);
    } else if (mounted && dist > unmountAt) {
      setMounted(false);
    }

    if (ref.current) {
      const visible = z < z0 + margin && z > z1 - margin;
      if (ref.current.visible !== visible) {
        ref.current.visible = visible;
      }
    }
  });

  return (
    <group ref={ref}>
      {mounted && <Suspense fallback={null}>{children}</Suspense>}
    </group>
  );
}
