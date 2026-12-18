import math
import os
import sys

import cairocffi as cairo

SIZE = 32
INK = (0.07, 0.07, 0.08)
BONE = (0.91, 0.88, 0.80)
STEEL = (0.62, 0.66, 0.70)
WOOD = (0.55, 0.38, 0.22)
DARK = (0.20, 0.21, 0.23)

ACCENTS = {
    'butcher': (0.80, 0.16, 0.14),
    'tough': (0.86, 0.52, 0.16),
    'survival': (0.45, 0.72, 0.25),
    'tech': (0.90, 0.76, 0.22),
    'gunner': (0.30, 0.62, 0.86),
    'shadow': (0.60, 0.42, 0.85),
}


class Pen:
    def __init__(self, ctx, accent):
        self.c = ctx
        self.a = accent

    def finish(self, fill, width=2.2):
        c = self.c
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_source_rgb(*INK)
        c.set_line_width(width)
        c.stroke_preserve()
        c.set_source_rgb(*fill)
        c.fill()

    def poly(self, points, fill, width=2.2):
        c = self.c
        c.move_to(*points[0])
        for p in points[1:]:
            c.line_to(*p)
        c.close_path()
        self.finish(fill, width)

    def circle(self, x, y, r, fill, width=2.2):
        self.c.new_sub_path()
        self.c.arc(x, y, r, 0, math.tau)
        self.finish(fill, width)

    def dot(self, x, y, r, fill):
        self.c.new_sub_path()
        self.c.arc(x, y, r, 0, math.tau)
        self.c.set_source_rgb(*fill)
        self.c.fill()

    def rect(self, x, y, w, h, fill, r=1.5, width=2.2):
        c = self.c
        c.new_sub_path()
        c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
        c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
        c.arc(x + r, y + r, r, math.pi, math.pi * 1.5)
        c.close_path()
        self.finish(fill, width)

    def line(self, points, fill, width=2.6, outline=True):
        c = self.c
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        passes = [(INK, width + 2.2)] if outline else []
        passes.append((fill, width))
        for color, w in passes:
            c.move_to(*points[0])
            for p in points[1:]:
                c.line_to(*p)
            c.set_source_rgb(*color)
            c.set_line_width(w)
            c.stroke()

    def heart(self, x, y, s, fill):
        c = self.c
        c.move_to(x, y + s * 0.95)
        c.curve_to(x - s * 1.5, y - s * 0.1, x - s * 0.75, y - s * 1.15, x, y - s * 0.35)
        c.curve_to(x + s * 0.75, y - s * 1.15, x + s * 1.5, y - s * 0.1, x, y + s * 0.95)
        c.close_path()
        self.finish(fill)

    def drop(self, x, y, s, fill):
        c = self.c
        c.move_to(x, y - s * 1.3)
        c.curve_to(x + s * 0.3, y - s * 0.5, x + s, y - s * 0.1, x + s, y + s * 0.4)
        c.arc(x, y + s * 0.4, s, 0, math.pi)
        c.curve_to(x - s, y - s * 0.1, x - s * 0.3, y - s * 0.5, x, y - s * 1.3)
        c.close_path()
        self.finish(fill)

    def bolt(self, x, y, s, fill):
        self.poly([(x + s * 0.3, y - s), (x - s * 0.6, y + s * 0.15), (x - s * 0.05, y + s * 0.15), (x - s * 0.3, y + s),
                   (x + s * 0.6, y - s * 0.15), (x + s * 0.05, y - s * 0.15)], fill, 1.8)

    def gear(self, x, y, r, fill, teeth=8):
        c = self.c
        points = []
        for i in range(teeth * 4):
            angle = math.tau * i / (teeth * 4) - math.tau / (teeth * 8)
            radius = r if i % 4 in (0, 1) else r * 0.74
            points.append((x + math.cos(angle) * radius, y + math.sin(angle) * radius))
        self.poly(points, fill)
        self.circle(x, y, r * 0.32, DARK, 1.6)

    def skull(self, x, y, s, fill, eyes):
        self.rect(x - s * 0.55, y + s * 0.35, s * 1.1, s * 0.8, fill, 1.2)
        self.circle(x, y - s * 0.1, s, fill)
        self.dot(x - s * 0.42, y, s * 0.27, eyes)
        self.dot(x + s * 0.42, y, s * 0.27, eyes)
        self.poly([(x, y + s * 0.3), (x - s * 0.14, y + s * 0.58), (x + s * 0.14, y + s * 0.58)], INK, 0.5)
        for dx in (-0.28, 0.0, 0.28):
            self.line([(x + dx * s, y + s * 0.82), (x + dx * s, y + s * 1.1)], INK, 0.9, False)


def fist(p):
    p.rect(8, 13, 17, 12, BONE, 3)
    for i in range(4):
        p.rect(7.5 + i * 4.4, 7, 4.6, 8.5, BONE, 2)
    p.rect(5, 16, 11, 5.5, BONE, 2.5)
    p.line([(10, 27.5), (22, 27.5)], p.a, 2.4)


def swift(p):
    p.poly([(11, 24), (24, 5), (27, 8), (15, 26)], STEEL)
    p.line([(8, 21), (17, 28)], WOOD, 2.6)
    for i in range(3):
        p.line([(4, 8 + i * 5), (11 - i * 1.5, 8 + i * 5)], p.a, 1.8)


def slayer(p):
    p.skull(16, 14, 9.5, BONE, p.a)


def axe(p):
    p.line([(9, 28), (21, 6)], WOOD, 3)
    p.poly([(17, 5), (25, 4), (29, 12), (26, 18), (21, 13), (15, 11)], p.a)
    p.line([(26, 6), (28, 12), (25.5, 16)], BONE, 1.2, False)


def care(p):
    p.poly([(6, 23), (20, 6), (24, 6), (24, 10), (10, 26)], STEEL)
    p.line([(5, 28), (9, 24)], WOOD, 3)
    spark(p, 24, 21, 5.5)


def spark(p, x, y, s):
    p.poly([(x, y - s), (x + s * 0.28, y - s * 0.28), (x + s, y), (x + s * 0.28, y + s * 0.28),
            (x, y + s), (x - s * 0.28, y + s * 0.28), (x - s, y), (x - s * 0.28, y - s * 0.28)], p.a, 1.8)


def bloodlust(p):
    p.drop(16, 15, 9.5, p.a)
    for dx in (-5, 0, 5):
        p.line([(18 + dx, 9), (13 + dx, 24)], BONE, 1.7)


def shield(p):
    p.poly([(16, 4), (26, 7), (26, 16), (22, 24), (16, 28), (10, 24), (6, 16), (6, 7)], STEEL)
    p.poly([(16, 8), (22, 10), (22, 16), (16, 23), (10, 16), (10, 10)], p.a, 1.4)


def heart(p):
    p.heart(16, 16, 10, p.a)
    p.line([(10, 11), (12, 9.5)], BONE, 1.6, False)


def weight(p):
    c = p.c
    c.new_sub_path()
    c.arc(16, 10, 4.5, 0, math.tau)
    c.set_source_rgb(*INK)
    c.set_line_width(4.6)
    c.stroke_preserve()
    c.set_source_rgb(*STEEL)
    c.set_line_width(2.4)
    c.stroke()
    p.poly([(10, 13), (22, 13), (26, 27), (6, 27)], p.a)
    p.line([(12, 22), (20, 22)], BONE, 1.6, False)


def vest(p):
    p.poly([(8, 5), (12, 5), (16, 9), (20, 5), (24, 5), (27, 12), (24, 14), (24, 27), (8, 27), (8, 14), (5, 12)], STEEL)
    p.rect(11, 15, 10, 4, p.a, 1, 1.4)
    p.rect(11, 21, 10, 3, DARK, 1, 1.2)


def cross(p):
    p.poly([(12, 5), (20, 5), (20, 12), (27, 12), (27, 20), (20, 20), (20, 27), (12, 27), (12, 20), (5, 20), (5, 12), (12, 12)], p.a)
    p.line([(14, 8), (14, 13)], BONE, 1.4, False)


def clot(p):
    p.drop(16, 15, 9.5, (0.72, 0.12, 0.12))
    p.poly([(5, 15), (27, 11), (27, 17), (5, 21)], BONE)
    p.dot(13, 16.6, 1, p.a)
    p.dot(19, 15.4, 1, p.a)


def last_stand(p):
    p.heart(16, 16, 11, p.a)
    p.line([(18, 7), (13, 14), (19, 16), (14, 26)], INK, 2.6, False)
    p.line([(18, 7), (13, 14), (19, 16), (14, 26)], BONE, 1.1, False)


def can(p):
    p.rect(8, 7, 16, 20, STEEL, 2)
    p.rect(8, 12, 16, 9, p.a, 0.5, 1.6)
    p.line([(10, 9.5), (22, 9.5)], DARK, 1, False)
    p.line([(10, 24), (22, 24)], DARK, 1, False)
    p.dot(16, 16.5, 2.2, BONE)


def virus(p):
    for i in range(8):
        angle = math.tau * i / 8
        p.line([(16 + math.cos(angle) * 7, 16 + math.sin(angle) * 7), (16 + math.cos(angle) * 12, 16 + math.sin(angle) * 12)], p.a, 2)
    p.circle(16, 16, 7.5, p.a)
    p.dot(13.5, 14, 1.7, INK)
    p.dot(18.5, 17.5, 2, INK)
    p.dot(18, 12.5, 1.1, INK)


def boot(p):
    p.poly([(11, 5), (19, 5), (19, 17), (27, 20), (28, 26), (9, 26), (9, 18)], WOOD)
    p.line([(9, 26.5), (28, 26.5)], DARK, 2, False)
    p.line([(11.5, 9), (18.5, 9)], p.a, 1.6, False)
    for i in range(2):
        p.line([(3, 14 + i * 6), (7, 14 + i * 6)], p.a, 1.6)


def bandage(p):
    p.poly([(5, 20), (20, 5), (27, 12), (12, 27)], BONE)
    p.poly([(11, 14), (14, 11), (21, 18), (18, 21)], p.a, 1.4)
    for x, y in ((8.5, 20), (11.5, 23), (20.5, 9), (23.5, 12)):
        p.dot(x, y, 0.9, DARK)


def syringe(p):
    p.line([(5, 27), (11, 21)], STEEL, 1.6)
    p.poly([(9, 19), (19, 9), (23, 13), (13, 23)], BONE)
    p.poly([(9, 19), (14, 14), (18, 18), (13, 23)], p.a, 1.4)
    p.line([(20, 8), (24, 12)], STEEL, 2)
    p.line([(22, 10), (26, 6)], STEEL, 2)
    p.line([(24, 4), (28, 8)], STEEL, 2)


def trefoil(p):
    p.circle(16, 16, 12.5, DARK)
    for i in range(3):
        start = math.tau * i / 3 - math.pi / 2 - math.pi / 6
        c = p.c
        c.move_to(16, 16)
        c.arc(16, 16, 10.5, start, start + math.pi / 3)
        c.close_path()
        c.set_source_rgb(*p.a)
        c.fill()
    p.circle(16, 16, 3, DARK, 0.1)
    p.dot(16, 16, 1.8, p.a)


def mask(p):
    p.poly([(16, 3), (25, 7), (27, 16), (23, 24), (9, 24), (5, 16), (7, 7)], DARK)
    p.circle(11.5, 13, 3.6, p.a, 1.6)
    p.circle(20.5, 13, 3.6, p.a, 1.6)
    p.dot(10.5, 12, 1, BONE)
    p.dot(19.5, 12, 1, BONE)
    p.circle(16, 24, 5, STEEL)
    for dx in (-2, 0, 2):
        p.line([(16 + dx, 22), (16 + dx, 26)], INK, 0.8, False)


def crate(p):
    p.rect(5, 8, 22, 19, WOOD, 1.5)
    p.line([(5.5, 14), (26.5, 14)], INK, 1.2, False)
    p.line([(5.5, 21), (26.5, 21)], INK, 1.2, False)
    p.rect(13, 12, 6, 6, p.a, 1, 1.4)


def eye(p):
    c = p.c
    c.move_to(3, 16)
    c.curve_to(9, 6, 23, 6, 29, 16)
    c.curve_to(23, 26, 9, 26, 3, 16)
    c.close_path()
    p.finish(BONE)
    p.circle(16, 16, 5.6, p.a, 1.6)
    p.dot(16, 16, 2.4, INK)
    p.dot(14.2, 14.2, 1, BONE)


def hammer(p):
    p.line([(8, 27), (19, 12)], WOOD, 3)
    p.poly([(12, 9), (19, 3), (28, 12), (25, 15), (21, 12), (17, 15)], STEEL)
    p.line([(20, 5.5), (26, 11.5)], p.a, 1.4, False)


def wrench(p):
    p.line([(8, 25), (21, 12)], STEEL, 3.6)
    c = p.c
    c.new_sub_path()
    c.arc(22.5, 9.5, 6, math.radians(-10), math.radians(280))
    c.line_to(22.5, 9.5)
    c.close_path()
    p.finish(STEEL)
    p.circle(7.5, 25.5, 3, p.a, 1.6)


def gear(p):
    p.gear(16, 16, 12, p.a)


def clover(p):
    p.line([(16, 18), (19, 29)], (0.25, 0.45, 0.18), 2)
    for dx, dy in ((-5, -5), (5, -5), (-5, 5), (5, 5)):
        p.heart(16 + dx * 0.95, 15 + dy * 0.95, 4.6, p.a)
    p.dot(16, 15, 1.6, BONE)


def engineer(p):
    p.gear(16, 16, 13, STEEL, 9)
    p.circle(16, 16, 7.6, DARK, 1.4)
    p.drop(16, 16.5, 4.6, p.a)


def jerry(p):
    p.line([(11, 8), (11, 4), (19, 4), (19, 8)], STEEL, 2)
    p.poly([(7, 8), (21, 8), (25, 12), (25, 28), (7, 28)], p.a)
    p.line([(11, 14), (21, 24)], INK, 1.6, False)
    p.line([(21, 14), (11, 24)], INK, 1.6, False)
    p.rect(21, 4.5, 5, 3.5, STEEL, 1, 1.6)


def bullet(p):
    p.poly([(12, 13), (12, 10), (16, 3), (20, 10), (20, 13)], STEEL)
    p.rect(11.5, 13, 9, 13, p.a, 0.8)
    p.rect(10.5, 25, 11, 3.2, WOOD, 0.8, 1.6)


def reticle(p, r=10.5):
    c = p.c
    for color, w in ((INK, 4.4), (p.a, 2.2)):
        c.new_sub_path()
        c.arc(16, 16, r, 0, math.tau)
        c.set_source_rgb(*color)
        c.set_line_width(w)
        c.stroke()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        p.line([(16 + dx * (r - 4), 16 + dy * (r - 4)), (16 + dx * (r + 3.5), 16 + dy * (r + 3.5))], BONE, 1.8)


def aim(p):
    reticle(p)
    p.dot(16, 16, 1.6, BONE)


def pistol(p):
    p.poly([(4, 9), (27, 9), (28, 14), (17, 15), (16, 18), (13, 18), (14, 27), (7, 27), (6, 16), (4, 15)], STEEL)
    p.line([(7, 11.5), (25, 11.5)], DARK, 1.2, False)
    p.line([(23, 6), (27, 3)], p.a, 1.8)
    p.line([(27, 8), (30, 6)], p.a, 1.8)


def spread(p):
    for dy in (-9, 0, 9):
        p.line([(4, 16 + dy), (20, 16 + dy * 0.2)], BONE, 1.8)
    p.circle(24, 16, 4.6, p.a)
    p.dot(24, 16, 1.5, INK)


def headshot(p):
    p.skull(16, 14.5, 7.5, BONE, INK)
    reticle(p, 12)


def steady(p):
    reticle(p, 11.5)
    p.poly([(16, 10), (22, 16), (16, 22), (10, 16)], p.a, 1.6)
    p.dot(16, 16, 1.8, BONE)


def foot(p):
    c = p.c
    c.save()
    c.translate(15, 19)
    c.rotate(0.25)
    c.scale(1, 1.55)
    c.new_sub_path()
    c.arc(0, 0, 5.2, 0, math.tau)
    c.restore()
    p.finish(p.a)
    for i, (x, y, r) in enumerate(((10.5, 8.5, 2.1), (14.5, 6.2, 1.9), (18.3, 6, 1.7), (21.5, 7.6, 1.5), (23.8, 10.4, 1.3))):
        p.circle(x, y, r, p.a, 1.6)


def chevrons(p):
    for i in range(3):
        x = 5 + i * 7.5
        p.line([(x, 7), (x + 8, 16), (x, 25)], p.a if i else BONE, 2.6)


def hood(p):
    p.poly([(16, 3), (25, 12), (27, 28), (5, 28), (7, 12)], p.a)
    p.poly([(16, 9), (21, 14), (21, 22), (11, 22), (11, 14)], INK, 0.8)
    p.dot(13.7, 17, 1.2, BONE)
    p.dot(18.3, 17, 1.2, BONE)


def feather(p):
    c = p.c
    c.move_to(7, 26)
    c.curve_to(5, 14, 14, 4, 27, 4)
    c.curve_to(27, 16, 19, 25, 7, 26)
    c.close_path()
    p.finish(BONE)
    p.line([(5, 28), (24, 7)], p.a, 1.4, False)
    for t in (0.35, 0.55, 0.75):
        x, y = 5 + 19 * t, 28 - 21 * t
        p.line([(x, y), (x + 4.5, y + 0.5)], DARK, 0.9, False)


def ghost(p):
    c = p.c
    c.move_to(6, 28)
    c.line_to(6, 14)
    c.arc(16, 14, 10, math.pi, 0)
    c.line_to(26, 28)
    c.line_to(22.6, 24.5)
    c.line_to(19.3, 28)
    c.line_to(16, 24.5)
    c.line_to(12.7, 28)
    c.line_to(9.4, 24.5)
    c.close_path()
    p.finish(BONE)
    p.circle(12.2, 14, 2.4, p.a, 1.4)
    p.circle(19.8, 14, 2.4, p.a, 1.4)


def category(p):
    p.skull(16, 14, 10, BONE, (0.80, 0.16, 0.14))


GLYPHS = {name: fn for name, fn in list(globals().items()) if callable(fn) and name not in ('Pen', 'spark', 'reticle', 'draw', 'render', 'main')}


def draw(ctx, name, accent, scale=1.0, dx=0.0, dy=0.0):
    ctx.save()
    ctx.translate(dx, dy)
    ctx.scale(scale, scale)
    GLYPHS[name](Pen(ctx, accent))
    ctx.restore()


def render(path, spec, accent):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, SIZE, SIZE)
    ctx = cairo.Context(surface)
    parts = spec.split('+')
    if len(parts) == 1:
        draw(ctx, parts[0], accent)
    else:
        draw(ctx, parts[0], accent, 0.66, 0, 0)
        draw(ctx, parts[1], accent, 0.66, 11, 11)
    surface.write_to_png(path)


def main():
    sys.path.insert(0, os.path.dirname(__file__))
    import tree
    out = 'res/assets/deadmeridian/textures/gui/skills'
    os.makedirs(out, exist_ok=True)
    for name in os.listdir(out):
        os.remove(os.path.join(out, name))
    for node in tree.nodes():
        render(os.path.join(out, node['id'] + '.png'), node['icon'], ACCENTS[node['sector']])
    render(os.path.join(out, 'category.png'), 'category', ACCENTS['butcher'])


if __name__ == '__main__':
    main()
