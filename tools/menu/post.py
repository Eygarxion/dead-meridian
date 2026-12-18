import numpy as np
import OpenEXR
from PIL import Image


def read(path):
    with OpenEXR.File(path) as f:
        ch = f.parts[0].channels
        if 'RGBA' in ch:
            return np.asarray(ch['RGBA'].pixels, dtype=np.float32)[..., :3]
        if 'RGB' in ch:
            return np.asarray(ch['RGB'].pixels, dtype=np.float32)
        return np.stack([np.asarray(ch[c].pixels, dtype=np.float32) for c in 'RGB'], axis=-1)


def srgb(x):
    x = np.clip(x, 0, None)
    return np.where(x < 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def tonemap(x, exposure=1.0):
    x = x * exposure
    a, b, c, d, e = 2.51, 0.03, 2.43, 0.59, 0.14
    return np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0, 1)


def fog(rgb, depth, color, density, height=None, start=0.0, cap=0.97):
    d = np.clip(depth - start, 0, 4000)
    f = 1.0 - np.exp(-(d * density) ** 1.35)
    f = np.clip(f, 0, cap)[..., None]
    return rgb * (1 - f) + np.array(color, dtype=np.float32) * f, f[..., 0]


def save(img, path, quality=None):
    im = Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8))
    if quality:
        im.save(path, quality=quality, subsampling=0)
    else:
        im.save(path)
    return im


def blur(img, radius):
    from scipy.ndimage import gaussian_filter
    small = img[::4, ::4]
    soft = gaussian_filter(small, sigma=(radius / 4.0, radius / 4.0, 0))
    big = np.repeat(np.repeat(soft, 4, axis=0), 4, axis=1)[:img.shape[0], :img.shape[1]]
    if big.shape != img.shape:
        pad = np.zeros_like(img)
        pad[:big.shape[0], :big.shape[1]] = big
        big = pad
    return gaussian_filter(big, sigma=(2, 2, 0))


def bloom(img, exposure, threshold=1.1, amount=0.55):
    scale = img.shape[1] / 1920.0
    bright = np.clip(img * exposure - threshold, 0, 12)
    glow = blur(bright, 9 * scale) * 0.6 + blur(bright, 34 * scale) * 0.4
    return img + glow * amount / exposure


def vignette(img, strength=0.28):
    h, w = img.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2) / 1.414
    return img * (1 - strength * np.clip(r, 0, 1) ** 2.2)[..., None]
