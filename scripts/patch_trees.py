import re

path = 'src/scene/sets/CivicCity.jsx'
with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

# Replace StreetTree canopy & railing
old_part = """      {/* Decorative vertical tree guard railing */}
      {Array.from({ length: 8 }, (_, i) => {
        const ang = (i / 8) * Math.PI * 2;
        return (
          <mesh key={i} position={[Math.cos(ang) * 0.42, 0.65, Math.sin(ang) * 0.42]}>
            <cylinderGeometry args={[0.015, 0.015, 1.3, 6]} />
            <meshStandardMaterial color="#2d3038" metalness={0.8} roughness={0.3} />
          </mesh>
        );
      })}
      <mesh position={[0, 1.28, 0]}>
        <torusGeometry args={[0.42, 0.02, 8, 20]} />
        <meshStandardMaterial color="#2d3038" metalness={0.8} roughness={0.3} />
      </mesh>
      {/* Organic tapered trunk */}
      <mesh position={[0, 1.8, 0]}>
        <cylinderGeometry args={[0.11, 0.19, 3.6, 10]} />
        <meshStandardMaterial color="#3d2d22" roughness={0.95} />
      </mesh>
      {/* Main canopy clusters with rich foliage tones */}
      <mesh position={[0, 3.6, 0]}>
        <sphereGeometry args={[1.25, 14, 12]} />
        <meshStandardMaterial color="#2c5436" roughness={0.85} />
      </mesh>
      <mesh position={[-0.45, 4.2, 0.35]}>
        <sphereGeometry args={[1.05, 12, 10]} />
        <meshStandardMaterial color="#35663f" roughness={0.82} />
      </mesh>
      <mesh position={[0.5, 4.0, -0.3]}>
        <sphereGeometry args={[1.1, 12, 10]} />
        <meshStandardMaterial color="#274830" roughness={0.88} />
      </mesh>
      <mesh position={[0, 4.8, 0]}>
        <sphereGeometry args={[0.85, 10, 8]} />
        <meshStandardMaterial color="#3d7248" roughness={0.8} />
      </mesh>"""

new_part = """      {/* Decorative vertical tree guard railing */}
      {[0, 1, 2, 3].map((i) => {
        const ang = (i / 4) * Math.PI * 2 + Math.PI / 4;
        return (
          <mesh key={i} position={[Math.cos(ang) * 0.42, 0.65, Math.sin(ang) * 0.42]}>
            <cylinderGeometry args={[0.02, 0.02, 1.3, 6]} />
            <meshStandardMaterial color="#2d3038" metalness={0.8} roughness={0.3} />
          </mesh>
        );
      })}
      <mesh position={[0, 1.28, 0]}>
        <torusGeometry args={[0.42, 0.02, 6, 16]} />
        <meshStandardMaterial color="#2d3038" metalness={0.8} roughness={0.3} />
      </mesh>
      {/* Organic tapered trunk */}
      <mesh position={[0, 1.8, 0]}>
        <cylinderGeometry args={[0.11, 0.19, 3.6, 8]} />
        <meshStandardMaterial color="#3d2d22" roughness={0.95} />
      </mesh>
      {/* Main canopy clusters with rich foliage tones */}
      <mesh position={[0, 3.7, 0]}>
        <sphereGeometry args={[1.35, 12, 10]} />
        <meshStandardMaterial color="#2c5436" roughness={0.85} />
      </mesh>
      <mesh position={[0.2, 4.4, -0.1]}>
        <sphereGeometry args={[1.05, 10, 8]} />
        <meshStandardMaterial color="#35663f" roughness={0.82} />
      </mesh>"""

text_norm = text.replace('\r\n', '\n')
old_part_norm = old_part.replace('\r\n', '\n')
new_part_norm = new_part.replace('\r\n', '\n')

if old_part_norm in text_norm:
    text_norm = text_norm.replace(old_part_norm, new_part_norm)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text_norm)
    print("SUCCESS: CivicCity trees optimized")
else:
    print("NOT FOUND: Check snippet match")

