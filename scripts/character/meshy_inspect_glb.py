"""Read-only inspection of a GLB (no execution of anything inside it): counts, meshes, materials, textures, skins, animations, extensions, accessor statistics.
Run: python -I meshy_inspect_glb.py <file.glb> [--dump-dir DIR]   (the optional dump dir receives the embedded images as files)
"""
import json
import os
import struct
import sys

path = sys.argv[1]
dump = sys.argv[sys.argv.index("--dump-dir") + 1] if "--dump-dir" in sys.argv else None
with open(path, "rb") as fh:
    magic, version, length = struct.unpack("<4sII", fh.read(12))
    assert magic == b"glTF", "not a GLB"
    chunks = []
    while fh.tell() < length:
        clen, ctype = struct.unpack("<II", fh.read(8))
        chunks.append((ctype, fh.tell(), clen))
        fh.seek(clen, 1)
    jc = next(c for c in chunks if c[0] == 0x4E4F534A)
    fh.seek(jc[1])
    j = json.loads(fh.read(jc[2]))
    bc = next((c for c in chunks if c[0] == 0x004E4942), None)
print("GLB version", version, "bytes", length, "chunks", [(hex(c[0]), c[2]) for c in chunks])
print("asset:", j.get("asset"))
print("extensionsUsed:", j.get("extensionsUsed"), "required:", j.get("extensionsRequired"))
print("scenes", len(j.get("scenes", [])), "nodes", len(j.get("nodes", [])), "meshes", len(j.get("meshes", [])), "materials", len(j.get("materials", [])),
      "textures", len(j.get("textures", [])), "images", len(j.get("images", [])), "skins", len(j.get("skins", [])), "animations", len(j.get("animations", [])))
acc = j.get("accessors", [])
tot_v = tot_t = 0
for mi, m in enumerate(j.get("meshes", [])):
    for pi, p in enumerate(m["primitives"]):
        pos = acc[p["attributes"]["POSITION"]]
        n = pos["count"]
        idx = acc[p["indices"]]["count"] if "indices" in p else n
        tris = idx // 3 if p.get("mode", 4) == 4 else 0
        tot_v += n
        tot_t += tris
        print("mesh %d %r prim %d: %d vertices, %d triangles, attrs %s, material %s, position min %s max %s" % (
            mi, m.get("name"), pi, n, tris, sorted(p["attributes"]), p.get("material"), [round(v, 3) for v in pos.get("min", [])], [round(v, 3) for v in pos.get("max", [])]))
print("TOTAL vertices %d triangles %d" % (tot_v, tot_t))
for i, m in enumerate(j.get("materials", [])):
    print("material", i, m.get("name"), json.dumps({k: v for k, v in m.items() if k != "name"})[:300])
for i, im in enumerate(j.get("images", [])):
    bv = j["bufferViews"][im["bufferView"]] if "bufferView" in im else None
    print("image", i, im.get("name"), im.get("mimeType"), "bytes", bv["byteLength"] if bv else im.get("uri", "")[:40])
    if dump and bv and bc:
        os.makedirs(dump, exist_ok=True)
        with open(path, "rb") as fh:
            fh.seek(bc[1] + bv.get("byteOffset", 0))
            data = fh.read(bv["byteLength"])
        ext = {"image/png": "png", "image/jpeg": "jpg"}.get(im.get("mimeType"), "bin")
        out = os.path.join(dump, "image_%d.%s" % (i, ext))
        with open(out, "wb") as o:
            o.write(data)
        print("   wrote", out)
for i, s in enumerate(j.get("skins", [])):
    print("skin", i, s.get("name"), "joints", len(s["joints"]))
    names = [j["nodes"][k].get("name") for k in s["joints"]]
    print("   joints:", names[:80])
for i, a in enumerate(j.get("animations", [])):
    print("animation", i, a.get("name"), "channels", len(a["channels"]))
print("node names (first 60):", [n.get("name") for n in j.get("nodes", [])][:60])
print("node trs of roots:", [(j["nodes"][k].get("name"), j["nodes"][k].get("translation"), j["nodes"][k].get("rotation"), j["nodes"][k].get("scale")) for k in j["scenes"][0]["nodes"]])
