# Patch store.js
with open('src/lib/store.js', 'r', encoding='utf-8') as f:
    store_text = f.read().replace('\r\n', '\n')

if "import { detectTier } from './device';" not in store_text:
    store_text = "import { detectTier } from './device';\n" + store_text
    store_text = store_text.replace("tier: 'high',", "tier: typeof window !== 'undefined' ? detectTier() : 'high',")
    with open('src/lib/store.js', 'w', encoding='utf-8') as f:
        f.write(store_text)
    print("store.js patched")

# Patch Zone.jsx
zone_content = """import { Suspense, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { story } from '../lib/store';

// All sets stay mounted in the scene graph with Drei <Preload all /> warming
// shaders upfront. Three.js `.visible` toggling ensures only the active chapter
// and immediate adjacent vistas render, with zero React reconciliation or
// synchronous shader compilation freezes during scroll.
export default function Zone({ z0, z1, margin = 60, children }) {
  const ref = useRef();

  useFrame(() => {
    const z = story.pos.z;
    if (ref.current) {
      const visible = z < z0 + margin && z > z1 - margin;
      if (ref.current.visible !== visible) {
        ref.current.visible = visible;
      }
    }
  });

  return (
    <group ref={ref}>
      <Suspense fallback={null}>{children}</Suspense>
    </group>
  );
}
"""

with open('src/scene/Zone.jsx', 'w', encoding='utf-8') as f:
    f.write(zone_content)
print("Zone.jsx patched")

# Patch Experience.jsx to add Preload
with open('src/scene/Experience.jsx', 'r', encoding='utf-8') as f:
    exp_text = f.read().replace('\r\n', '\n')

if 'Preload' not in exp_text:
    exp_text = exp_text.replace(
        "import { AdaptiveDpr, Environment, Lightformer, PerformanceMonitor } from '@react-three/drei';",
        "import { AdaptiveDpr, Environment, Lightformer, PerformanceMonitor, Preload } from '@react-three/drei';"
    )
    exp_text = exp_text.replace(
        "<ReadySignal />",
        "<ReadySignal />\n        <Preload all />"
    )
    with open('src/scene/Experience.jsx', 'w', encoding='utf-8') as f:
        f.write(exp_text)
    print("Experience.jsx patched with Preload")

