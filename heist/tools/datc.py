import struct, json, sys
sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else '.')
import bundle
_cache = {}
def load(S, B, path):
    d = {x[0]: x for x in json.load(open(f'{S}/poe1-index.json'))}
    e = d[path]
    if e[1] not in _cache:
        _cache[e[1]] = bundle.read_bundle(open(f'{B}/{e[1]}.bundle.bin', 'rb').read())
    return _cache[e[1]][e[2]:e[2]+e[3]]
def table(raw):
    n = struct.unpack_from('<I', raw, 0)[0]
    sep = raw.index(b'\xbb' * 8)
    rs = (sep - 4) // n if n else 0
    rows = [raw[4 + i*rs: 4 + (i+1)*rs] for i in range(n)]
    return rows, raw[sep:]
def s(var, off):
    if off >= len(var): return None
    e = off
    while e + 4 <= len(var) and var[e:e+4] != b'\0\0\0\0': e += 2
    try: return var[off:e].decode('utf-16-le')
    except: return None
