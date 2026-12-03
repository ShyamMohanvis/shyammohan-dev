zone_code = """import { Suspense, useRef, useState } from 'react';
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
"""

with open('src/scene/Zone.jsx', 'w', encoding='utf-8') as f:
    f.write(zone_code)
print("Zone.jsx updated with refined sliding window")

# In Experience.jsx, remove <Preload all /> if present
with open('src/scene/Experience.jsx', 'r', encoding='utf-8') as f:
    exp = f.read().replace('\r\n', '\n')

exp = exp.replace('        <Preload all />\n', '')
exp = exp.replace(', Preload', '')

with open('src/scene/Experience.jsx', 'w', encoding='utf-8') as f:
    f.write(exp)
print("Experience.jsx cleaned")

