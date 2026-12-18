import gzip
import struct

END, BYTE, SHORT, INT, LONG, FLOAT, DOUBLE, BYTE_ARRAY, STRING, LIST, COMPOUND, INT_ARRAY, LONG_ARRAY = range(13)


class Tag:
    def __init__(self, kind, value, item_kind=None):
        self.kind = kind
        self.value = value
        self.item_kind = item_kind

    def __repr__(self):
        return 'Tag(%d, %r)' % (self.kind, self.value)


class Reader:
    def __init__(self, data):
        self.data = data
        self.pos = 0

    def take(self, n):
        chunk = self.data[self.pos:self.pos + n]
        self.pos += n
        return chunk

    def unpack(self, fmt):
        size = struct.calcsize(fmt)
        return struct.unpack('>' + fmt, self.take(size))[0]

    def string(self):
        n = self.unpack('H')
        return self.take(n).decode('utf-8', 'replace')

    def payload(self, kind):
        if kind == BYTE:
            return self.unpack('b')
        if kind == SHORT:
            return self.unpack('h')
        if kind == INT:
            return self.unpack('i')
        if kind == LONG:
            return self.unpack('q')
        if kind == FLOAT:
            return self.unpack('f')
        if kind == DOUBLE:
            return self.unpack('d')
        if kind == BYTE_ARRAY:
            n = self.unpack('i')
            return list(struct.unpack('>%db' % n, self.take(n)))
        if kind == STRING:
            return self.string()
        if kind == LIST:
            item = self.unpack('b')
            n = self.unpack('i')
            return Tag(LIST, [self.payload(item) for _ in range(n)], item)
        if kind == COMPOUND:
            out = {}
            while True:
                t = self.unpack('b')
                if t == END:
                    return out
                name = self.string()
                out[name] = Tag(t, self.payload(t)) if t not in (LIST,) else self.payload(t)
        if kind == INT_ARRAY:
            n = self.unpack('i')
            return list(struct.unpack('>%di' % n, self.take(4 * n)))
        if kind == LONG_ARRAY:
            n = self.unpack('i')
            return list(struct.unpack('>%dq' % n, self.take(8 * n)))
        raise ValueError(kind)


def plain(v):
    if isinstance(v, Tag):
        if v.kind == LIST:
            return [plain(x) for x in v.value]
        return plain(v.value)
    if isinstance(v, dict):
        return {k: plain(x) for k, x in v.items()}
    if isinstance(v, list):
        return [plain(x) for x in v]
    return v


def load_raw(path):
    raw = open(path, 'rb').read()
    try:
        raw = gzip.decompress(raw)
    except OSError:
        pass
    r = Reader(raw)
    kind = r.unpack('b')
    r.string()
    return r.payload(kind)


def load(path):
    return plain(load_raw(path))


class W:
    def __init__(self):
        self.parts = []

    def put(self, fmt, v):
        self.parts.append(struct.pack('>' + fmt, v))

    def string(self, s):
        b = s.encode('utf-8')
        self.put('H', len(b))
        self.parts.append(b)


def kind_of(v):
    if isinstance(v, Tag):
        return v.kind
    if isinstance(v, bool):
        return BYTE
    if isinstance(v, int):
        return INT
    if isinstance(v, float):
        return DOUBLE
    if isinstance(v, str):
        return STRING
    if isinstance(v, dict):
        return COMPOUND
    if isinstance(v, list):
        return LIST
    raise TypeError(type(v))


def write_payload(w, kind, v):
    if isinstance(v, Tag):
        if v.kind == LIST:
            item = v.item_kind if v.item_kind is not None else (kind_of(v.value[0]) if v.value else END)
            w.put('b', item)
            w.put('i', len(v.value))
            for x in v.value:
                write_payload(w, item, x)
            return
        v = v.value
    if kind == BYTE:
        w.put('b', int(v))
    elif kind == SHORT:
        w.put('h', v)
    elif kind == INT:
        w.put('i', v)
    elif kind == LONG:
        w.put('q', v)
    elif kind == FLOAT:
        w.put('f', v)
    elif kind == DOUBLE:
        w.put('d', v)
    elif kind == STRING:
        w.string(v)
    elif kind == LIST:
        item = kind_of(v[0]) if v else END
        w.put('b', item)
        w.put('i', len(v))
        for x in v:
            write_payload(w, item, x)
    elif kind == COMPOUND:
        for k, x in v.items():
            t = kind_of(x)
            w.put('b', t)
            w.string(k)
            write_payload(w, t, x)
        w.put('b', END)
    elif kind == INT_ARRAY:
        w.put('i', len(v))
        for x in v:
            w.put('i', x)
    elif kind == BYTE_ARRAY:
        w.put('i', len(v))
        for x in v:
            w.put('b', x)
    elif kind == LONG_ARRAY:
        w.put('i', len(v))
        for x in v:
            w.put('q', x)
    else:
        raise ValueError(kind)


def save(path, root):
    w = W()
    w.put('b', COMPOUND)
    w.string('')
    write_payload(w, COMPOUND, root)
    open(path, 'wb').write(gzip.compress(b''.join(w.parts)))
