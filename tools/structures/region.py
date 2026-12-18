import math
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import nbt


class World:
    def __init__(self, region_dir):
        self.dir = region_dir
        self.chunks = {}

    def chunk(self, cx, cz):
        key = (cx, cz)
        if key in self.chunks:
            return self.chunks[key]
        path = os.path.join(self.dir, 'r.%d.%d.mca' % (cx >> 5, cz >> 5))
        data = open(path, 'rb').read()
        i = (cx & 31) + (cz & 31) * 32
        loc = struct.unpack('>I', data[i * 4:i * 4 + 4])[0]
        off = (loc >> 8) * 4096
        if off == 0:
            self.chunks[key] = None
            return None
        length = struct.unpack('>I', data[off:off + 4])[0]
        comp = data[off + 4]
        raw = data[off + 5:off + 4 + length]
        raw = zlib.decompress(raw) if comp == 2 else raw
        r = nbt.Reader(raw)
        kind = r.unpack('b')
        r.string()
        root = nbt.plain(r.payload(kind))
        sections = {s['Y']: s for s in root['sections']}
        bes = {(b['x'], b['y'], b['z']): b for b in root.get('block_entities', [])}
        self.chunks[key] = (sections, bes)
        return self.chunks[key]

    def block(self, x, y, z):
        c = self.chunk(x >> 4, z >> 4)
        if c is None:
            return None
        sections, _ = c
        s = sections.get(y >> 4)
        if s is None or 'block_states' not in s:
            return ('minecraft:air', {})
        bs = s['block_states']
        pal = bs['palette']
        if len(pal) == 1 or 'data' not in bs:
            p = pal[0]
        else:
            bits = max(4, math.ceil(math.log2(len(pal))))
            per = 64 // bits
            idx = ((y & 15) * 16 + (z & 15)) * 16 + (x & 15)
            word = bs['data'][idx // per] & 0xFFFFFFFFFFFFFFFF
            v = (word >> ((idx % per) * bits)) & ((1 << bits) - 1)
            p = pal[v]
        return (p['Name'], p.get('Properties', {}))

    def block_entity(self, x, y, z):
        c = self.chunk(x >> 4, z >> 4)
        return None if c is None else c[1].get((x, y, z))
