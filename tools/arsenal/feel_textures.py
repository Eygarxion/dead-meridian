import math, sys, os
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageFilter

OUT = sys.argv[1] if len(sys.argv) > 1 else "res/assets/deadmeridian/textures/gui/feel"
os.makedirs(OUT, exist_ok=True)


def to_image(surface):
    w, h = surface.get_width(), surface.get_height()
    a = np.frombuffer(surface.get_data(), np.uint8).reshape(h, w, 4).astype(np.float32)
    alpha = a[..., 3:4]
    rgb = np.where(alpha > 0, a[..., :3] * 255.0 / np.maximum(alpha, 1), 0)
    out = np.concatenate([rgb[..., [2, 1, 0]], alpha], -1).clip(0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def vignette():
    s = 256
    y, x = np.mgrid[0:s, 0:s] / (s - 1) * 2 - 1
    r = np.sqrt((x * 0.92) ** 2 + (y * 1.0) ** 2)
    a = np.clip((r - 0.48) / 0.72, 0, 1) ** 2.0
    img = np.zeros((s, s, 4), np.uint8)
    img[..., :3] = 255
    img[..., 3] = (a * 255).astype(np.uint8)
    Image.fromarray(img, "RGBA").save(os.path.join(OUT, "vignette.png"))


def blob(ctx, rng, cx, cy, r):
    n = 18
    pts = []
    for i in range(n):
        ang = 2 * math.pi * i / n
        rr = r * rng.uniform(0.72, 1.18)
        pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
    ctx.move_to(*pts[0])
    for i in range(1, n + 1):
        p0 = pts[(i - 1) % n]
        p1 = pts[i % n]
        mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        ctx.curve_to(p0[0], p0[1], p0[0], p0[1], mx, my)
    ctx.close_path()
    ctx.fill()


def blood(index):
    rng = np.random.default_rng(100 + index)
    s = 256
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, s, s)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    base = (0.42, 0.02, 0.02)
    cx, cy = s / 2 + rng.uniform(-10, 10), s / 2 + rng.uniform(-10, 10)
    ctx.set_source_rgba(*base, 0.95)
    blob(ctx, rng, cx, cy, rng.uniform(24, 32))
    for _ in range(rng.integers(5, 9)):
        ang = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(10, 34)
        blob(ctx, rng, cx + math.cos(ang) * d, cy + math.sin(ang) * d, rng.uniform(9, 20))
    for _ in range(rng.integers(3, 6)):
        ang = rng.uniform(0, 2 * math.pi)
        length = rng.uniform(45, 100)
        width = rng.uniform(10, 18)
        ex, ey = cx + math.cos(ang) * length, cy + math.sin(ang) * length
        nx, ny = -math.sin(ang), math.cos(ang)
        bx, by = cx + math.cos(ang) * 18, cy + math.sin(ang) * 18
        ctx.move_to(bx + nx * width / 2, by + ny * width / 2)
        ctx.curve_to(bx + math.cos(ang) * length * 0.5 + nx * width * 0.25, by + math.sin(ang) * length * 0.5 + ny * width * 0.25,
                     ex + nx * 2, ey + ny * 2, ex, ey)
        ctx.curve_to(ex - nx * 2, ey - ny * 2,
                     bx + math.cos(ang) * length * 0.5 - nx * width * 0.25, by + math.sin(ang) * length * 0.5 - ny * width * 0.25,
                     bx - nx * width / 2, by - ny * width / 2)
        ctx.close_path()
        ctx.fill()
        blob(ctx, rng, ex, ey, rng.uniform(3, 6.5))
    for _ in range(rng.integers(25, 45)):
        ang = rng.uniform(0, 2 * math.pi)
        dist = rng.uniform(30, 120)
        x, y = cx + math.cos(ang) * dist, cy + math.sin(ang) * dist
        ctx.set_source_rgba(*base, rng.uniform(0.75, 0.95))
        ctx.arc(x, y, rng.uniform(1.0, 4.5) * (1.4 - dist / 140), 0, 2 * math.pi)
        ctx.fill()
    for _ in range(rng.integers(2, 4)):
        x = cx + rng.uniform(-22, 22)
        y0 = cy + rng.uniform(5, 20)
        length = rng.uniform(30, 90)
        w = rng.uniform(3, 6)
        g = cairo.LinearGradient(x, y0, x, y0 + length)
        g.add_color_stop_rgba(0, *base, 0.95)
        g.add_color_stop_rgba(0.85, *base, 0.9)
        g.add_color_stop_rgba(1, *base, 0.0)
        ctx.set_source(g)
        ctx.rectangle(x - w / 2, y0, w, length)
        ctx.fill()
        ctx.set_source_rgba(*base, 0.92)
        ctx.arc(x, y0 + length * 0.88, w * 0.8, 0, 2 * math.pi)
        ctx.fill()
    img = to_image(surf)
    arr = np.array(img).astype(np.float32)
    noise = np.random.default_rng(200 + index).normal(0, 1, arr.shape[:2])
    noise = np.array(Image.fromarray(((noise + 3) * 40).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))) / 255.0
    shade = 0.75 + 0.5 * noise
    arr[..., 0] = (arr[..., 0] * shade).clip(0, 255)
    arr[..., 1] = (arr[..., 1] * shade).clip(0, 255)
    a = arr[..., 3] / 255.0
    edge = np.array(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))) / 255.0
    arr[..., :3] *= (0.55 + 0.45 * edge[..., None])
    Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, f"blood_{index}.png"))


def scratch(index):
    rng = np.random.default_rng(300 + index)
    w, h = 256, 256
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    tilt = rng.uniform(-0.5, 0.5)
    for k in range(3 + index % 2):
        ox = 70 + k * 38 + rng.uniform(-6, 6)
        x0, y0 = ox + tilt * -90, 30 + rng.uniform(-8, 8)
        x1, y1 = ox + tilt * 90, 226 + rng.uniform(-8, 8)
        steps = 40
        width = rng.uniform(7, 11)
        for i in range(steps):
            f0, f1 = i / steps, (i + 1) / steps
            bend = math.sin(f0 * math.pi) * 10
            ww = width * math.sin(max(0.08, f0) * math.pi) ** 0.6
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_line_width(ww)
            ctx.set_source_rgba(0.38, 0.02, 0.02, 0.92)
            ctx.move_to(x0 + (x1 - x0) * f0 + bend, y0 + (y1 - y0) * f0)
            ctx.line_to(x0 + (x1 - x0) * f1 + math.sin(f1 * math.pi) * 10, y0 + (y1 - y0) * f1)
            ctx.stroke()
            ctx.set_line_width(ww * 0.35)
            ctx.set_source_rgba(0.65, 0.08, 0.06, 0.9)
            ctx.move_to(x0 + (x1 - x0) * f0 + bend, y0 + (y1 - y0) * f0)
            ctx.line_to(x0 + (x1 - x0) * f1 + math.sin(f1 * math.pi) * 10, y0 + (y1 - y0) * f1)
            ctx.stroke()
        for _ in range(rng.integers(2, 5)):
            f = rng.uniform(0.3, 0.9)
            x = x0 + (x1 - x0) * f + math.sin(f * math.pi) * 10
            y = y0 + (y1 - y0) * f
            ln = rng.uniform(10, 35)
            ctx.set_source_rgba(0.38, 0.02, 0.02, 0.85)
            ctx.set_line_width(rng.uniform(2, 3.5))
            ctx.move_to(x, y)
            ctx.line_to(x, y + ln)
            ctx.stroke()
            ctx.arc(x, y + ln, 2.4, 0, 2 * math.pi)
            ctx.fill()
    to_image(surf).save(os.path.join(OUT, f"scratch_{index}.png"))


def indicator():
    w, h = 128, 48
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    cx, cy, r = w / 2, h + 170, 200
    span = math.radians(15)
    g = cairo.RadialGradient(cx, cy, r - 18, cx, cy, r + 4)
    g.add_color_stop_rgba(0, 1, 1, 1, 0)
    g.add_color_stop_rgba(0.7, 1, 1, 1, 0.95)
    g.add_color_stop_rgba(1, 1, 1, 1, 0)
    ctx.set_source(g)
    ctx.arc(cx, cy, r + 4, -math.pi / 2 - span, -math.pi / 2 + span)
    ctx.arc_negative(cx, cy, r - 18, -math.pi / 2 + span, -math.pi / 2 - span)
    ctx.close_path()
    ctx.fill()
    img = np.array(to_image(surf)).astype(np.float32)
    xs = np.abs(np.arange(w) - cx) / (w / 2)
    img[..., 3] *= np.clip(1.25 - xs ** 2 * 1.25, 0, 1)[None, :]
    Image.fromarray(img.clip(0, 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, "indicator.png"))


vignette()
for i in range(4):
    blood(i)
for i in range(2):
    scratch(i)
indicator()
print("ok")
