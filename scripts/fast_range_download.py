import concurrent.futures
import hashlib
import os
import sys
import time
import urllib.request

URL = "https://grab3d.com/dl/businessman-rigged/businessman-rigged.glb"
OUT_PATH = os.path.abspath("assets-src/grab3d/original/businessman-rigged.glb")
CHUNKS_DIR = os.path.abspath("assets-src/grab3d/original/chunks")
COPY_PATH = os.path.abspath("public/models/grab3d_businessman_rigged.glb")
TOTAL_BYTES = 12498476
NUM_CHUNKS = 16

os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
os.makedirs(CHUNKS_DIR, exist_ok=True)
os.makedirs(os.path.dirname(COPY_PATH), exist_ok=True)

chunk_size = (TOTAL_BYTES + NUM_CHUNKS - 1) // NUM_CHUNKS
ranges = []
for i in range(NUM_CHUNKS):
    start = i * chunk_size
    end = min((i + 1) * chunk_size - 1, TOTAL_BYTES - 1)
    if start <= end:
        ranges.append((i, start, end))

def download_chunk(item):
    idx, start, end = item
    expected_len = end - start + 1
    cpath = os.path.join(CHUNKS_DIR, f"chunk_{idx:02d}.bin")
    
    if os.path.exists(cpath) and os.path.getsize(cpath) == expected_len:
        print(f"Chunk {idx+1}/{len(ranges)} already cached ({expected_len} bytes)")
        return True

    req = urllib.request.Request(URL, headers={
        "Range": f"bytes={start}-{end}",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://grab3d.com/models/characters/businessman/"
    })
    for attempt in range(15):
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = resp.read()
                if len(data) == expected_len:
                    with open(cpath + ".tmp", "wb") as f:
                        f.write(data)
                    os.replace(cpath + ".tmp", cpath)
                    print(f"Chunk {idx+1}/{len(ranges)} complete ({len(data)} bytes)")
                    return True
                else:
                    print(f"Chunk {idx+1} incomplete: got {len(data)}, expected {expected_len}")
        except Exception as e:
            print(f"Chunk {idx+1} attempt {attempt+1} error: {e}")
            time.sleep(2)
    return False

t0 = time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
    results = list(executor.map(download_chunk, ranges))

if not all(results):
    print("ERROR: Still missing chunks!")
    sys.exit(1)

with open(OUT_PATH, "wb") as f_out:
    for idx, start, end in ranges:
        cpath = os.path.join(CHUNKS_DIR, f"chunk_{idx:02d}.bin")
        with open(cpath, "rb") as f_in:
            f_out.write(f_in.read())

file_size = os.path.getsize(OUT_PATH)
dur = time.time() - t0
print(f"SUCCESS: Saved {file_size} bytes to {OUT_PATH} in {dur:.2f}s")

with open(OUT_PATH, "rb") as f:
    data = f.read()
    sha = hashlib.sha256(data).hexdigest()
print(f"SHA-256: {sha}")

with open(COPY_PATH, "wb") as f:
    f.write(data)
print(f"Copied to working file: {COPY_PATH}")
