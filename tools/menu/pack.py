import json
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import binary_closing, binary_fill_holes, binary_opening, gaussian_filter, maximum_filter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import anim
import post
import shot

OUT = os.environ.get('MENU_OUT', '/home/claude/menu/out')
WORK = os.path.join(OUT, 'frames')
W, H = 1920, 1080
DIST = {'player': 4.9}
_plate = {}


def plate():
    if not _plate:
        rgb = post.read(os.path.join(WORK, 'plate.exr'))
        depth = post.read(os.path.join(WORK, 'plate_z.exr'))[..., 0]
        _plate['rgb'], _plate['depth'] = rgb, depth
        _plate['final'] = grade(rgb, depth, (0, 0))
    return _plate


def grade(rgb, depth, origin, exposure=2.2):
    img, _ = post.fog(rgb, depth, shot.FOG, 1 / 62.0, start=2.0)
    img = post.bloom(img, exposure)
    img = post.srgb(post.tonemap(img, exposure))
    h, w = img.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    x = x + origin[0]
    y = y + origin[1]
    r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2) / 1.414
    return img * (1 - 0.28 * np.clip(r, 0, 1) ** 2.2)[..., None]


def rows(box):
    x0, y0, x1, y1 = box
    return slice(H - y1, H - y0), slice(x0, x1)


_cam = {}


def project(points):
    if not _cam:
        def conv(p):
            return np.array([p[0], -p[2], p[1]], dtype=np.float64)
        c = conv(shot.CAM['pos'])
        f = conv(shot.CAM['target']) - c
        f /= np.linalg.norm(f)
        r = np.cross(f, np.array([0.0, 0.0, 1.0]))
        r /= np.linalg.norm(r)
        u = np.cross(r, f)
        _cam.update(c=c, f=f, r=r, u=u, k=shot.CAM['lens'] / 18.0 * W / 2)
    p = np.stack([points[:, 0], -points[:, 2], points[:, 1]], axis=1) - _cam['c']
    z = p @ _cam['f']
    x = W / 2 + (p @ _cam['r']) / z * _cam['k']
    y = H / 2 - (p @ _cam['u']) / z * _cam['k']
    return x, y, np.linalg.norm(p, axis=1)


_actors = {}


def silhouette(name, f, box):
    import entity
    from PIL import ImageDraw
    if not _actors:
        _actors['player'] = entity.Operator()
        _actors['bulwark'] = entity.Bulwark()
    t = f / anim.FPS
    if name == 'player':
        q = shot.player_quads(_actors['player'], anim.player(t))
        verts = np.concatenate([q[k][0] for k in ('skin', 'armor', 'goggles')])
    else:
        verts = shot.bulwark_quads(_actors['bulwark'], anim.bulwark(t))[0]
    x, y, d = project(verts.reshape(-1, 3))
    x = x.reshape(-1, 4) - box[0]
    y = y.reshape(-1, 4) - (H - box[3])
    d = d.reshape(-1, 4).mean(axis=1)
    w, h = box[2] - box[0], box[3] - box[1]
    k = 2
    img = Image.new('F', (w * k, h * k), 1e6)
    draw = ImageDraw.Draw(img)
    for i in np.argsort(-d):
        draw.polygon([(float(x[i, j]) * k, float(y[i, j]) * k) for j in range(4)], fill=float(d[i]))
    depth = np.asarray(img).reshape(h, k, w, k)
    return depth.min(axis=(1, 3))


def compose(name, i, meta, distance, f=None):
    p = plate()
    box = json.load(open(os.path.join(WORK, '%s_%04d.json' % (name, i))))
    frame = np.load(os.path.join(WORK, '%s_%04d.npy' % (name, i))).astype(np.float32)
    ys, xs = rows(box)
    ubox = meta[name]['box']
    base = np.load(os.path.join(WORK, name + '_base.npy'))
    uys, uxs = rows(ubox)
    by = slice(ys.start - uys.start, ys.stop - uys.start)
    bx = slice(xs.start - uxs.start, xs.stop - uxs.start)
    ref = base[by, bx]
    scene_depth = p['depth'][ys, xs]
    own = silhouette(name, meta[name]['order'][i] if f is None else f, box)
    body = own < scene_depth + 0.2
    core = maximum_filter(body.astype(np.float32), size=3)
    soft = np.clip(gaussian_filter(core, 1.2) * 1.5, 0, 1)
    la = frame.mean(axis=2)
    lb = ref.mean(axis=2)
    rel = gaussian_filter(np.abs(la - lb) / (lb + 0.004), 2.0)
    near = np.clip(gaussian_filter(core, 28.0) * 6.0, 0, 1)
    shadow = np.clip((rel - 0.16) / 0.25, 0, 1) * near
    mask = np.maximum(soft, shadow)
    edge = np.ones_like(mask)
    ramp = 8
    for k in range(ramp):
        w = (k + 0.5) / ramp
        if box[0] > 0:
            edge[:, k] = np.minimum(edge[:, k], w)
        edge[:, -1 - k] = np.minimum(edge[:, -1 - k], w)
        edge[k, :] = np.minimum(edge[k, :], w)
        edge[-1 - k, :] = np.minimum(edge[-1 - k, :], w)
    mask = mask * edge
    depth = np.where(body, np.minimum(own, scene_depth), scene_depth)
    graded = grade(frame, depth, (xs.start, ys.start))
    final = p['final'][ys, xs] * (1 - mask[..., None]) + graded * mask[..., None]
    return final, mask, (xs.start, ys.start)


def distance(name, f):
    if name == 'player':
        s = anim.player(f / anim.FPS)
    else:
        s = anim.bulwark(f / anim.FPS)
    cam = shot.CAM['pos']
    return float(np.hypot(s['pos'][0] - cam[0], s['pos'][2] - cam[2])) - 0.4


if __name__ == '__main__':
    meta = json.load(open(os.path.join(WORK, 'meta.json')))
    name, i = sys.argv[1], int(sys.argv[2])
    final, mask, origin = compose(name, i, meta, distance(name, meta[name]['order'][i]))
    full = plate()['final'].copy()
    full[origin[1]:origin[1] + final.shape[0], origin[0]:origin[0] + final.shape[1]] = final
    post.save(full, os.path.join(OUT, 'check_%s_%d.png' % (name, i)))
    post.save(np.repeat(mask[..., None], 3, axis=2), os.path.join(OUT, 'check_mask.png'))
    print(origin, final.shape)


def noise_field(seed, shape, scale):
    r = np.random.default_rng(seed)
    small = r.random((shape[0] // scale + 3, shape[1] // scale + 3)).astype(np.float32)
    big = np.kron(small, np.ones((scale, scale), dtype=np.float32))[:shape[0], :shape[1]]
    return gaussian_filter(big, scale * 0.7)


def ambience(dest):
    p = plate()
    depth = p['depth'][::4, ::4]
    far = np.clip((np.minimum(depth, 400.0) - 14.0) / 60.0, 0, 1)
    far = far * far * (3 - 2 * far)
    far = np.where(depth > 1000, far * 0.55, far)
    far = gaussian_filter(far, 3.0)
    tone = post.srgb(post.tonemap(np.array(shot.FOG, dtype=np.float32) * 1.9, 2.2))
    for i in range(3):
        n = noise_field(40 + i, far.shape, 48) * 0.65 + noise_field(80 + i, far.shape, 20) * 0.35
        n = np.clip((n - n.min()) / (n.max() - n.min()), 0, 1)
        n = np.clip((n - 0.35) / 0.5, 0, 1)
        alpha = far * n * 0.34
        img = np.zeros(far.shape + (4,), dtype=np.float32)
        img[..., :3] = tone
        img[..., 3] = alpha
        Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), 'RGBA').resize((480, 270), Image.BILINEAR).save(os.path.join(dest, 'mist%d.png' % i))
    y, x = np.mgrid[0:128, 0:128]
    r = np.sqrt((x - 63.5) ** 2 + (y - 63.5) ** 2) / 64.0
    a = np.clip(1 - r, 0, 1) ** 2.4
    glow = np.zeros((128, 128, 4), dtype=np.float32)
    glow[..., 0], glow[..., 1], glow[..., 2] = 1.0, 0.86, 0.62
    glow[..., 3] = a * 0.5
    Image.fromarray((glow * 255).astype(np.uint8), 'RGBA').save(os.path.join(dest, 'lamp_glow.png'))


def lamp():
    f = plate()['final']
    region = f[430:600, 860:1060].sum(axis=2)
    y, x = np.unravel_index(np.argmax(gaussian_filter(region, 3)), region.shape)
    return [int(860 + x), int(430 + y), 300]


def export(dest, quality=84, limit=None, names=('bulwark', 'player')):
    meta = json.load(open(os.path.join(WORK, 'meta.json')))
    os.makedirs(dest, exist_ok=True)
    p = plate()
    post.save(p['final'], os.path.join(dest, 'plate.jpg'), 92)
    still = p['final'].copy()
    info = {'width': W, 'height': H, 'fps': anim.FPS, 'frames': anim.FRAMES if not limit else limit, 'lamp': lamp(), 'layers': []}
    total = 0
    for name in names:
        frames = info['frames']
        ubox = meta[name]['box']
        uys, uxs = rows(ubox)
        uh, uw = uys.stop - uys.start, uxs.stop - uxs.start
        back = p['final'][uys, uxs]
        index = meta[name]['index']

        def canvas(f):
            final, mask, origin = compose(name, index[f], meta, distance(name, f), f)
            color = back.copy()
            m = np.zeros((uh, uw), dtype=np.float32)
            oy, ox = origin[1] - uys.start, origin[0] - uxs.start
            color[oy:oy + final.shape[0], ox:ox + final.shape[1]] = final
            m[oy:oy + mask.shape[0], ox:ox + mask.shape[1]] = mask
            return color, m

        os.makedirs(os.path.join(dest, name), exist_ok=True)

        def window(both):
            ys_, xs_ = np.where(both > 0.004)
            if len(ys_) == 0:
                return 0, 0, 8, 8
            y0, y1 = max(0, ys_.min() - 2), min(uh, ys_.max() + 3)
            x0, x1 = max(0, xs_.min() - 2), min(uw, xs_.max() + 3)
            return x0, y0, x1 - x0, y1 - y0

        _, prev = canvas(frames - 1)
        last = prev
        rects = []
        for f in range(frames):
            _, m = canvas(f)
            rects.append(window(np.maximum(m, prev)))
            prev = m
        mw = max(r[2] for r in rects)
        mh = max(r[3] for r in rects)
        mw += (-mw) % 8
        mh += (-mh) % 8
        prev = last
        out = []
        for f in range(frames):
            color, m = canvas(f)
            both = np.maximum(m, prev)
            prev = m
            x0, y0, w, h = rects[f]
            tile = np.zeros((mh, mw * 2, 3), dtype=np.float32)
            a = both[y0:y0 + h, x0:x0 + w, None]
            tile[:h, :w] = color[y0:y0 + h, x0:x0 + w] * a
            tile[:h, mw:mw + w] = a
            path = os.path.join(dest, name, '%04d.jpg' % f)
            post.save(tile, path, quality)
            total += os.path.getsize(path)
            out.append([int(uxs.start + x0), int(uys.start + y0), int(w), int(h)])
            if f == 0:
                a0 = m[..., None]
                still[uys, uxs] = still[uys, uxs] * (1 - a0) + color * a0
        rects = out
        info['layers'].append({'name': name, 'width': int(mw), 'height': int(mh), 'rects': rects})
        print(name, 'max', mw, mh, 'bytes so far', total, flush=True)
    post.save(still, os.path.join(dest, 'still.jpg'), 92)
    ambience(dest)
    json.dump(info, open(os.path.join(dest, 'film.json'), 'w'), separators=(',', ':'))
    return info, total, still
