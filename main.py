#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

Draws one caption-free 1024x1024 PNG: a giant, blissfully asleep orange
cat sprawled across a dawn bedroom, one heavy paw draped over a tiny,
utterly exhausted alarm clock that has clearly tried everything --
bent bells, a fallen megaphone, cymbals, confetti, a tipped bucket and
feathers -- and failed.  No text, letters or numerals anywhere; the
clock face carries plain ticks only, and the cat dreams in soft sleep
bubbles and a crescent moon instead of letters.

Pure Python standard library: a small signed-distance rasterizer with
analytic anti-aliasing, plus a hand-rolled PNG encoder (zlib/struct).
Deterministic: same bytes on every run.
"""

import math
import os
import struct
import zlib

W = H = 1024
PX = bytearray(W * H * 3)

# Warm dawn-bedroom palette, with a teal clock for contrast.
INK = (74, 42, 32)          # soft dark-brown outline
WALL_TOP = (255, 214, 165)
WALL_BOT = (255, 176, 138)
FLOOR = (176, 102, 72)
RUG = (146, 64, 84)
RUG_RING = (214, 120, 110)
CAT = (244, 140, 52)
CAT_DARK = (214, 104, 36)
CAT_CREAM = (255, 226, 184)
CAT_PINK = (244, 150, 150)
CLOCK = (32, 150, 158)
CLOCK_DARK = (22, 110, 120)
FACE = (255, 248, 230)
BELL = (250, 196, 64)
RED = (214, 64, 64)
WHITE = (255, 252, 246)
SKY = (255, 190, 110)
SUN = (255, 222, 110)
MOON = (255, 238, 170)
BUBBLE = (255, 240, 214)
SWEAT = (120, 200, 240)
FEATHER = (250, 246, 238)


def _blend(x, y, color, a):
    if a <= 0.0:
        return
    i = (y * W + x) * 3
    if a >= 1.0:
        PX[i], PX[i + 1], PX[i + 2] = color
    else:
        b = 1.0 - a
        PX[i] = int(PX[i] * b + color[0] * a)
        PX[i + 1] = int(PX[i + 1] * b + color[1] * a)
        PX[i + 2] = int(PX[i + 2] * b + color[2] * a)


def _bbox(x0, y0, x1, y1):
    return (max(0, int(math.floor(x0))), max(0, int(math.floor(y0))),
            min(W - 1, int(math.ceil(x1))), min(H - 1, int(math.ceil(y1))))


def ellipse(cx, cy, rx, ry, color, rot=0.0, alpha=1.0):
    """Filled ellipse, optionally rotated (radians), AA edges."""
    r = max(rx, ry) + 2
    x0, y0, x1, y1 = _bbox(cx - r, cy - r, cx + r, cy + r)
    cs, sn = math.cos(rot), math.sin(rot)
    m = min(rx, ry)
    for y in range(y0, y1 + 1):
        dy = y - cy
        for x in range(x0, x1 + 1):
            dx = x - cx
            u = (dx * cs + dy * sn) / rx
            v = (-dx * sn + dy * cs) / ry
            q = math.sqrt(u * u + v * v)
            d = (q - 1.0) * m
            _blend(x, y, color, alpha * min(1.0, max(0.0, 0.5 - d)))


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, 0.0, alpha)


def capsule(xa, ya, xb, yb, width, color, alpha=1.0):
    """Thick round-capped line segment."""
    hw = width / 2.0
    x0, y0, x1, y1 = _bbox(min(xa, xb) - hw - 2, min(ya, yb) - hw - 2,
                           max(xa, xb) + hw + 2, max(ya, yb) + hw + 2)
    vx, vy = xb - xa, yb - ya
    ll = vx * vx + vy * vy or 1.0
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            t = ((x - xa) * vx + (y - ya) * vy) / ll
            t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
            dx, dy = x - (xa + t * vx), y - (ya + t * vy)
            d = math.sqrt(dx * dx + dy * dy) - hw
            _blend(x, y, color, alpha * min(1.0, max(0.0, 0.5 - d)))


def polygon(points, color, alpha=1.0):
    """Filled polygon via signed distance to its edges."""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    x0, y0, x1, y1 = _bbox(min(xs) - 2, min(ys) - 2, max(xs) + 2, max(ys) + 2)
    n = len(points)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            inside = False
            dmin = 1e18
            for i in range(n):
                ax, ay = points[i]
                bx, by = points[(i + 1) % n]
                vx, vy = bx - ax, by - ay
                ll = vx * vx + vy * vy or 1.0
                t = ((x - ax) * vx + (y - ay) * vy) / ll
                t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
                dx, dy = x - (ax + t * vx), y - (ay + t * vy)
                dd = dx * dx + dy * dy
                if dd < dmin:
                    dmin = dd
                if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
                    inside = not inside
            d = math.sqrt(dmin) * (-1.0 if inside else 1.0)
            _blend(x, y, color, alpha * min(1.0, max(0.0, 0.5 - d)))


def arc(cx, cy, r, a0, a1, width, color, alpha=1.0):
    """Stroked circular arc; angles in radians, a0 < a1, may wrap past pi."""
    hw = width / 2.0
    x0, y0, x1, y1 = _bbox(cx - r - hw - 2, cy - r - hw - 2,
                           cx + r + hw + 2, cy + r + hw + 2)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx, dy = x - cx, y - cy
            dist = math.sqrt(dx * dx + dy * dy)
            ang = math.atan2(dy, dx)
            while ang < a0:
                ang += 2 * math.pi
            if ang > a1:
                # distance to the nearer arc endpoint instead
                ex0, ey0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
                ex1, ey1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
                d = min(math.hypot(x - ex0, y - ey0),
                        math.hypot(x - ex1, y - ey1)) - hw
            else:
                d = abs(dist - r) - hw
            _blend(x, y, color, alpha * min(1.0, max(0.0, 0.5 - d)))


def outlined_ellipse(cx, cy, rx, ry, color, rot=0.0, line=7.0):
    ellipse(cx, cy, rx + line, ry + line, INK, rot)
    ellipse(cx, cy, rx, ry, color, rot)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += PX[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def background():
    for y in range(H):
        t = y / (H - 1)
        if y < 800:
            c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                      for i in range(3))
        else:
            c = FLOOR
        row = bytes(c) * W
        PX[y * W * 3:(y + 1) * W * 3] = row
    # Dawn window, top right: the sun is up, the cat is not.
    polygon([(688, 58), (958, 58), (958, 318), (688, 318)], INK)
    polygon([(700, 70), (946, 70), (946, 306), (700, 306)], SKY)
    circle(862, 142, 46, SUN)
    polygon([(700, 306), (700, 268), (760, 238), (830, 262), (890, 240),
             (946, 272), (946, 306)], (232, 132, 96))
    polygon([(700, 306), (700, 290), (790, 262), (880, 288), (946, 278),
             (946, 306)], (214, 112, 88))
    capsule(823, 70, 823, 306, 10, INK)
    capsule(700, 188, 946, 188, 10, INK)
    polygon([(688, 58), (748, 58), (724, 318), (688, 318)], RED)
    polygon([(958, 58), (898, 58), (922, 318), (958, 318)], RED)
    # Rug the whole drama sprawls across.
    ellipse(535, 868, 478, 138, INK)
    ellipse(535, 868, 468, 130, RUG)
    ellipse(535, 868, 392, 100, RUG_RING)
    ellipse(535, 868, 318, 74, RUG)


def sleep_dream():
    # Soft bubbles drifting up from the cat's nose to a crescent moon.
    # (Bubbles and a moon, never letter shapes.)
    for cx, cy, r in [(508, 336, 19), (566, 268, 27), (618, 202, 36)]:
        circle(cx, cy, r, BUBBLE, 0.88)
        arc(cx, cy, r, 0.0, 2 * math.pi, 5, INK, 0.55)
        circle(cx - r * 0.35, cy - r * 0.35, max(4.0, r * 0.22), WHITE, 0.9)
    circle(648, 116, 44, MOON)
    arc(648, 116, 44, 0.0, 2 * math.pi, 5, INK, 0.45)
    circle(632, 100, 10, (242, 214, 140))
    circle(662, 132, 8, (242, 214, 140))
    circle(640, 140, 6, (242, 214, 140))
    # A couple of tiny stars for the dream.
    for cx, cy, s in [(540, 104, 14), (596, 150, 11)]:
        capsule(cx - s, cy, cx + s, cy, 6, MOON)
        capsule(cx, cy - s, cx, cy + s, 6, MOON)


def cat():
    # Tail curling up behind the body, tip flopped over in surrender.
    for wdt, col in [(86, INK), (68, CAT)]:
        capsule(880, 640, 948, 470, wdt, col)
        capsule(948, 470, 900, 338, wdt, col)
        capsule(900, 338, 812, 318, wdt, col)
    for x, y in [(936, 520), (930, 420), (872, 344)]:
        capsule(x - 26, y + 14, x + 26, y - 14, 17, CAT_DARK)
    # The enormous body: most of the frame is cat.
    outlined_ellipse(565, 612, 392, 238, CAT, rot=-0.05, line=8)
    ellipse(600, 700, 262, 142, CAT_CREAM, rot=-0.04)
    for x, y, a in [(700, 452, 0.5), (800, 492, 0.7), (862, 562, 0.9),
                    (640, 428, 0.35)]:
        capsule(x, y, x + 58 * math.sin(a), y + 74 * math.cos(a), 24, CAT_DARK)
    # One hind paw kicked out to the right, toe beans up.
    capsule(800, 740, 905, 792, 104, INK)
    capsule(800, 740, 905, 792, 88, CAT)
    outlined_ellipse(922, 798, 72, 56, CAT, rot=0.35)
    for dx, dy in [(-34, -16), (0, -28), (34, -14)]:
        ellipse(922 + dx, 798 + dy, 15, 19, CAT_PINK, rot=0.35)
    ellipse(922, 824, 27, 19, CAT_PINK, rot=0.35)
    # Ears, then the big round head.
    for pts, inner in [([(168, 348), (206, 168), (322, 272)],
                        [(202, 316), (224, 216), (290, 272)]),
                       ([(352, 268), (468, 176), (488, 352)],
                        [(382, 272), (448, 222), (456, 322)])]:
        polygon(pts, INK)
        cx = sum(p[0] for p in pts) / 3
        cy = sum(p[1] for p in pts) / 3
        polygon([(cx + (x - cx) * 0.88, cy + (y - cy) * 0.88)
                 for x, y in pts], CAT)
        polygon(inner, CAT_PINK)
    outlined_ellipse(318, 442, 192, 178, CAT, line=8)
    for x in (262, 318, 374):  # forehead stripes
        capsule(x, 282, x + (x - 318) * 0.25, 336, 19, CAT_DARK)
    ellipse(318, 548, 104, 72, CAT_CREAM)  # muzzle
    # Blissfully shut eyes, rosy cheeks, tiny smile.
    arc(232, 438, 44, 0.12 * math.pi, 0.88 * math.pi, 13, INK)
    arc(404, 438, 44, 0.12 * math.pi, 0.88 * math.pi, 13, INK)
    ellipse(196, 516, 40, 24, CAT_PINK, alpha=0.75)
    ellipse(440, 516, 40, 24, CAT_PINK, alpha=0.75)
    polygon([(298, 502), (338, 502), (318, 526)], (214, 90, 100))
    arc(296, 528, 24, 0.05 * math.pi, 0.95 * math.pi, 8, INK)
    arc(340, 528, 24, 0.05 * math.pi, 0.95 * math.pi, 8, INK)
    for sx, sy, ex, ey in [(210, 520, 108, 492), (212, 548, 116, 556),
                           (426, 520, 528, 492), (424, 548, 520, 556)]:
        capsule(sx, sy, ex, ey, 6, INK, 0.5)


def alarm_clock():
    # Splayed, wobbly legs.
    capsule(212, 938, 168, 986, 20, INK)
    capsule(330, 938, 382, 984, 20, INK)
    ellipse(160, 990, 30, 14, INK)
    ellipse(392, 988, 30, 14, INK)
    # Bent bells, drooping with exhaustion.
    outlined_ellipse(176, 742, 58, 34, BELL, rot=-0.75, line=6)
    outlined_ellipse(372, 736, 58, 34, BELL, rot=0.95, line=6)
    capsule(214, 772, 240, 800, 14, INK)
    capsule(336, 770, 314, 800, 14, INK)
    circle(275, 742, 15, RED)  # hammer, slumped mid-ring
    capsule(275, 742, 275, 776, 10, INK)
    # Round teal body and cream face; ticks only, no numerals.
    outlined_ellipse(275, 862, 112, 112, CLOCK, line=8)
    circle(275, 862, 88, FACE)
    arc(275, 862, 88, 0.0, 2 * math.pi, 6, CLOCK_DARK)
    for k in range(12):
        a = k * math.pi / 6
        big = (k % 3 == 0)
        r0 = 66 if big else 74
        capsule(275 + r0 * math.sin(a), 862 - r0 * math.cos(a),
                275 + 82 * math.sin(a), 862 - 82 * math.cos(a),
                9 if big else 6, INK)
    # Hands: nearly seven, and the second hand has given up entirely.
    capsule(275, 862, 238, 902, 13, INK)
    capsule(275, 862, 282, 796, 10, INK)
    capsule(275, 862, 322, 922, 6, RED)
    circle(275, 862, 12, RED)
    # Ringing motion arcs and sweat: it is trying SO hard.
    for r in (140, 172):
        arc(275, 830, r, 1.12 * math.pi, 1.52 * math.pi, 10, RED, 0.85)
        arc(275, 830, r, 1.58 * math.pi, 1.94 * math.pi, 10, RED, 0.85)
    for cx, cy, s in [(128, 820, 17), (420, 806, 15), (150, 700, 13)]:
        polygon([(cx, cy - s * 1.5), (cx - s * 0.8, cy + s * 0.4),
                 (cx + s * 0.8, cy + s * 0.4)], SWEAT)
        circle(cx, cy + s * 0.35, s * 0.8, SWEAT)


def failed_attempts():
    # Everything the clock already tried, strewn around it.
    # Tipped bucket and its puddle (the water did nothing).
    ellipse(112, 972, 86, 22, SWEAT, alpha=0.8)
    polygon([(52, 884), (150, 884), (132, 966), (70, 966)], INK)
    polygon([(62, 892), (140, 892), (126, 958), (76, 958)], (150, 170, 185))
    arc(101, 884, 49, math.pi, 2 * math.pi, 8, INK)
    # Fallen megaphone, pointing at the cat, ignored.
    polygon([(492, 884), (492, 946), (614, 990), (614, 840)], INK)
    polygon([(502, 892), (502, 938), (602, 974), (602, 856)], RED)
    ellipse(614, 915, 20, 75, WHITE)
    ellipse(614, 915, 11, 56, (190, 60, 60))
    capsule(520, 946, 540, 986, 14, INK)
    # Cymbal and crossed drumsticks.
    outlined_ellipse(716, 952, 84, 30, BELL, rot=-0.12, line=5)
    circle(716, 940, 20, (232, 168, 44))
    capsule(648, 856, 748, 934, 13, (196, 138, 84))
    capsule(776, 852, 690, 938, 13, (196, 138, 84))
    circle(648, 856, 15, (220, 170, 110))
    circle(776, 852, 15, (220, 170, 110))
    # Feathers from the tickling attempt, and spent confetti.
    for cx, cy, rot in [(452, 982, 0.5), (828, 906, -0.6), (92, 722, 0.9),
                        (856, 700, 0.4)]:
        ellipse(cx, cy, 46, 15, FEATHER, rot=rot)
        capsule(cx - 42 * math.cos(rot), cy - 42 * math.sin(rot),
                cx + 42 * math.cos(rot), cy + 42 * math.sin(rot),
                5, (205, 190, 165))
    confetti = [(452, 760, RED), (486, 812, BELL), (96, 700, CLOCK),
                (540, 716, (150, 110, 220)), (884, 640, RED),
                (420, 676, (90, 190, 120)), (160, 624, BELL),
                (792, 748, CLOCK)]
    for i, (cx, cy, col) in enumerate(confetti):
        capsule(cx - 13, cy + (9 if i % 2 else -9),
                cx + 13, cy + (-9 if i % 2 else 9), 9, col)


def draped_paw():
    # The punchline: one heavy paw draped over the clock, snoozing it.
    outlined_ellipse(392, 822, 96, 64, CAT, rot=0.28, line=7)
    for dx in (-46, -6, 34):
        capsule(392 + dx, 858, 398 + dx, 886, 8, INK, 0.65)


def main():
    background()
    failed_attempts()
    cat()
    alarm_clock()
    draped_paw()
    sleep_dream()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path)
    print(f"wrote {path}: {size} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
