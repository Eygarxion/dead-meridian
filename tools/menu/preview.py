import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image


def load(path):
    return np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255


def run(src, out, fps=30, seconds=None, size=(1280, 720)):
    info = json.load(open(os.path.join(src, 'film.json')))
    plate = load(os.path.join(src, 'plate.jpg'))
    mist = [np.asarray(Image.open(os.path.join(src, 'mist%d.png' % i)).resize((1920, 1080), Image.BILINEAR)).astype(np.float32) / 255 for i in range(3)]
    loop = info['frames'] / info['fps']
    seconds = seconds or loop
    cache = {}

    def tile(layer, f):
        key = (layer['name'], f)
        if key not in cache:
            if len(cache) > 8:
                cache.clear()
            img = load(os.path.join(src, layer['name'], '%04d.jpg' % f))
            w = layer['width']
            cache[key] = (img[:, :w], img[:, w:, :1])
        return cache[key]

    proc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % size, '-r', str(fps), '-i', '-',
                             '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', out], stdin=subprocess.PIPE)
    n = int(seconds * fps)
    for k in range(n):
        t = (k / fps) % loop
        img = plate.copy()
        phase = t / loop * 3
        for i in range(3):
            d = abs(phase - i)
            d = min(d, 3 - d)
            w = 1 - d
            if w > 0:
                a = mist[i][..., 3:4] * w
                img = img * (1 - a) + mist[i][..., :3] * a
        pos = t * info['fps']
        f = int(pos) % info['frames']
        blend = pos - int(pos)
        for layer in info['layers']:
            for g, alpha in ((f, 1.0), ((f + 1) % info['frames'], blend)):
                x, y, w, h = layer['rects'][g]
                color, mask = tile(layer, g)
                a = mask[:h, :w] * alpha
                img[y:y + h, x:x + w] = img[y:y + h, x:x + w] * (1 - a) + color[:h, :w] * alpha
        frame = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize(size, Image.BILINEAR)
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    proc.wait()


if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], seconds=float(sys.argv[3]) if len(sys.argv) > 3 else None)
