import { Suspense, useRef, useState } from 'react';
import { useFrame } from '@react-three/fiber';
import { story } from '../lib/store';

// High-performance sliding-window scene management:
// Keeps at most 2-3 adjacent sets mounted (current chapter ± 1 neighbor).
// Sets mount 115m in advance to be ready well before the camera approaches.
// Sets unmount when > 190m away to eliminate draw calls and memory overhead.
const MOUNT_AHEAD = 115;
const UNMOUNT_AT = 190;

export default function Zone({ z0, z1, margin = 45, children }) {
  const ref = useRef();
  const [mounted, setMounted] = useState(false);

  useFrame(() => {
    const z = story.pos.z;
    const dist = z > z0 ? z - z0 : z < z1 ? z1 - z : 0;

    if (!mounted && dist < MOUNT_AHEAD) {
      setMounted(true);
    } else if (mounted && dist > UNMOUNT_AT) {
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
