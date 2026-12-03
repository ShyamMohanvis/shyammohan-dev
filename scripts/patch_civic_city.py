with open('src/scene/sets/CivicCity.jsx', 'r', encoding='utf-8') as f:
    c = f.read()

# 1. Optimize Streetlight:
# Remove castShadow from streetlight base, pole, arm, head
c = c.replace(
"""      {/* Base mounting flange */}
      <mesh position={[0, 0.12, 0]} castShadow>""",
"""      {/* Base mounting flange */}
      <mesh position={[0, 0.12, 0]}>"""
)

c = c.replace(
"""      {/* Vertical architectural pole */}
      <mesh position={[0, 3.8, 0]} castShadow>""",
"""      {/* Vertical architectural pole */}
      <mesh position={[0, 3.8, 0]}>"""
)

c = c.replace(
"""      {/* Horizontal curved cantilever arm */}
      <mesh position={[-side * 0.95, 7.5, 0]} rotation={[0, 0, side * 0.18]} castShadow>""",
"""      {/* Horizontal curved cantilever arm */}
      <mesh position={[-side * 0.95, 7.5, 0]} rotation={[0, 0, side * 0.18]}>"""
)

c = c.replace(
"""      {/* LED Luminaire head */}
      <mesh position={[-side * 1.9, 7.35, 0]} castShadow>""",
"""      {/* LED Luminaire head */}
      <mesh position={[-side * 1.9, 7.35, 0]}>"""
)

# Replace unpooled pointLight with GlowLight anchor
old_light = """      {/* Subtle down-facing spotlight glow */}
      {!broken && (
        <pointLight position={[-side * 1.9, 6.8, 0]} color="#ffdca6" intensity={8} distance={14} />
      )}"""
new_light = """      {/* Subtle down-facing spotlight glow pooled via LightPool */}
      {!broken && (
        <GlowLight position={[side * 8.6 - side * 1.9, 6.8, z]} color="#ffdca6" intensity={5} distance={14} />
      )}"""
if old_light in c:
    c = c.replace(old_light, new_light)
    print("Replaced unpooled streetlight pointLights with pooled GlowLight")

# 2. Optimize StreetTree: remove castShadow from foliage spheres
old_tree_trunk = """      {/* Organic tapered trunk */}
      <mesh position={[0, 1.8, 0]} castShadow>"""
new_tree_trunk = """      {/* Organic tapered trunk */}
      <mesh position={[0, 1.8, 0]}>"""
c = c.replace(old_tree_trunk, new_tree_trunk)

old_canopy1 = """      {/* Main canopy clusters with rich foliage tones */}
      <mesh position={[0, 3.6, 0]} castShadow>"""
new_canopy1 = """      {/* Main canopy clusters with rich foliage tones */}
      <mesh position={[0, 3.6, 0]}>"""
c = c.replace(old_canopy1, new_canopy1)

c = c.replace("""      <mesh position={[-0.45, 4.2, 0.35]} castShadow>""", """      <mesh position={[-0.45, 4.2, 0.35]}>""")
c = c.replace("""      <mesh position={[0.5, 4.0, -0.3]} castShadow>""", """      <mesh position={[0.5, 4.0, -0.3]}>""")
c = c.replace("""      <mesh position={[0, 4.8, 0]} castShadow>""", """      <mesh position={[0, 4.8, 0]}>""")

with open('src/scene/sets/CivicCity.jsx', 'w', encoding='utf-8') as f:
    f.write(c)

print("Successfully patched CivicCity.jsx!")

