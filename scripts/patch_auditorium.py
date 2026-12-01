with open('src/scene/sets/Auditorium.jsx', 'r', encoding='utf-8') as f:
    c = f.read()

target = '<MeshReflectorMaterial blur={[260, 80]} resolution={512} mixBlur={1} mixStrength={0.4} mirror={0.4} depthScale={0} minDepthThreshold={0.9} color="#17151d" metalness={0.05} roughness={1} />'
replacement = '<MeshReflectorMaterial blur={[30, 20]} resolution={256} mixBlur={0.8} mixStrength={0.35} mirror={0.35} depthScale={0} minDepthThreshold={0.9} color="#17151d" metalness={0.05} roughness={0.85} />'

assert target in c, "target not found in Auditorium.jsx"
c = c.replace(target, replacement)

with open('src/scene/sets/Auditorium.jsx', 'w', encoding='utf-8') as f:
    f.write(c)

print('Successfully patched Auditorium.jsx!')

