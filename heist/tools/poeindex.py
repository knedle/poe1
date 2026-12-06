import struct, sys, re, json
sys.path.insert(0, sys.argv[1]); import bundle
idx = bundle.read_bundle(open(sys.argv[2],'rb').read())
p = 0
def u32():
    global p; v = struct.unpack_from('<I', idx, p)[0]; p += 4; return v
bundles = []
for _ in range(u32()):
    n = u32(); name = idx[p:p+n].decode(); p += n; size = u32(); bundles.append(name)
files = {}
for _ in range(u32()):
    h, bi, off, sz = struct.unpack_from('<QIII', idx, p); p += 20; files[h] = (bi, off, sz)
reps = []
for _ in range(u32()):
    reps.append(struct.unpack_from('<QIII', idx, p)); p += 20
pathdata = bundle.read_bundle(idx[p:])
paths = []
for h, off, sz, rsz in reps:
    d = pathdata[off:off+sz]; q = 0; base = False; temp = []
    while q + 4 <= len(d):
        i = struct.unpack_from('<I', d, q)[0]; q += 4
        if i == 0:
            base = not base
            if base: temp = []
            continue
        e = d.index(b'\0', q); s = d[q:e].decode('utf8', 'replace'); q = e + 1
        i -= 1
        if i < len(temp): s = temp[i] + s
        (temp if base else paths).append(s)
def murmur64a(key, seed=0x1337b33f):
    m = 0xc6a4a7935bd1e995; r = 47; M = (1 << 64) - 1
    h = (seed ^ (len(key) * m)) & M
    n = len(key) // 8
    for i in range(n):
        k = struct.unpack_from('<Q', key, i*8)[0]
        k = (k * m) & M; k ^= k >> r; k = (k * m) & M
        h ^= k; h = (h * m) & M
    t = key[n*8:]
    if t:
        h ^= int.from_bytes(t, 'little'); h = (h * m) & M
    h ^= h >> r; h = (h * m) & M; h ^= h >> r
    return h
def fnv(s):
    h = 0xcbf29ce484222325
    for c in (s.lower() + '++').encode(): h = ((h ^ c) * 0x100000001b3) & ((1 << 64) - 1)
    return h
hits = sum(1 for s in paths[:2000] if murmur64a(s.lower().encode()) in files)
hf = (lambda s: murmur64a(s.lower().encode())) if hits > 1000 else fnv
print('bundles', len(bundles), 'files', len(files), 'paths', len(paths), 'hash', 'murmur' if hits > 1000 else 'fnv', file=sys.stderr)
out = []
for s in paths:
    f = files.get(hf(s))
    out.append((s, bundles[f[0]] if f else None, f[1] if f else None, f[2] if f else None))
json.dump(out, open(sys.argv[3], 'w'))
