import { Component, Suspense, useMemo } from 'react';
import { useGLTF } from '@react-three/drei';

class PropBoundary extends Component {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  render() { return this.state.failed ? this.props.fallback : this.props.children; }
}

function Model({ name, ...placement }) {
  const { scene } = useGLTF(`${import.meta.env.BASE_URL}models/sand3d/${name}.glb`);
  const instance = useMemo(() => scene.clone(), [scene]);
  return <primitive object={instance} {...placement} dispose={null} />;
}

export default function SandProp({ fallback = null, ...props }) {
  return (
    <PropBoundary fallback={fallback}>
      <Suspense fallback={fallback}><Model {...props} /></Suspense>
    </PropBoundary>
  );
}
