import { useEffect, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { Html } from '@react-three/drei';
import { Vector3 } from 'three';
import { openPanel, story } from '../lib/store';
import { damp, smoothstep } from '../lib/world';

const wp = new Vector3();

// Wraps scene objects so they can be clicked (or focused with the keyboard via
// their label button) to open a detail panel and make the character react.
export default function Hotspot({
  panel, label, position = [0, 0, 0], hit = 1.6, hitY = 1, labelY = 2.8, hint = false, children,
}) {
  const group = useRef();
  const body = useRef();
  const button = useRef();
  const hovered = useRef(false);

  useEffect(() => () => {
    if (hovered.current) document.body.style.cursor = '';
  }, []);

  const activate = (e) => {
    if (!story.entered) return;
    e?.stopPropagation?.();
    body.current.getWorldPosition(wp);
    wp.y += hitY;
    openPanel(panel, wp);
  };

  useFrame((state, delta) => {
    const dt = Math.min(delta, 0.05);
    const s = damp(body.current.scale.x, hovered.current ? 1.1 : 1, 10, dt);
    body.current.scale.setScalar(s);
    if (button.current) {
      group.current.getWorldPosition(wp);
      const d = wp.distanceTo(story.pos);
      const o = story.entered ? 1 - smoothstep(16, 30, d) : 0;
      const interactive = o > 0.3;
      button.current.style.opacity = o.toFixed(2);
      // Keep the label fully on-screen: drei centres it on the projected point,
      // which clips at the edges on narrow phones — shift it back inside.
      if (o > 0.01) {
        wp.y += labelY;
        wp.project(state.camera);
        const half = button.current.offsetWidth / 2;
        const cx = ((wp.x + 1) / 2) * state.size.width;
        const shift = Math.min(Math.max(cx, half + 10), state.size.width - half - 10) - cx;
        button.current.style.transform = shift ? `translateX(${shift.toFixed(1)}px)` : '';
      }
      button.current.style.pointerEvents = interactive ? 'auto' : 'none';
      button.current.tabIndex = interactive ? 0 : -1;
      button.current.inert = !interactive;
    }
  });

  return (
    <group ref={group} position={position}>
      <group
        ref={body}
        onClick={activate}
        onPointerOver={(e) => {
          e.stopPropagation();
          hovered.current = true;
          document.body.style.cursor = 'pointer';
        }}
        onPointerOut={() => {
          hovered.current = false;
          document.body.style.cursor = '';
        }}
      >
        {children}
        <mesh position={[0, hitY, 0]}>
          <sphereGeometry args={[hit, 10, 8]} />
          <meshBasicMaterial transparent opacity={0} depthWrite={false} />
        </mesh>
      </group>
      <Html position={[0, labelY, 0]} center zIndexRange={[20, 0]} style={{ pointerEvents: 'none' }}>
        <button ref={button} type="button" inert tabIndex={-1} style={{ opacity: 0, pointerEvents: 'none' }} className={`tag${hint ? ' tag--hint' : ''}`} onClick={activate}>
          <span className="tag__dot" aria-hidden="true" />
          {label}
        </button>
      </Html>
    </group>
  );
}
