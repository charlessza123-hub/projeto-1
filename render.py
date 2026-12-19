"""The Human Loop / 30 fps. All coordinates refer to the 1080 x 1920 master."""

from pathlib import Path
from math import pi, sin, cos
from functools import lru_cache
from contextlib import contextmanager
import os, subprocess as sp
import skia as k
from score import master

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
W, H = 1080, 1920
R = k.Rect.MakeXYWH
B = 60 / 140
INK = 0x0E1724
OCEAN = 0x29B2FE
ORANGE = 0xF57207
WHITE = 0xFFFFFF
MIST = 0xEAF6FE
SLATE = 0x425973
STEEL = 0xAEC8DB
SKY = 0x9DDFFF
DARK = 0x192C40
LINE = 0x34506A
LOGO = k.Image.open("media-kit/FLN LOGO - WEB/FLN_LOGO_WEB.png")
CAST = k.Image.open("assets/cast.png")
ROBO = k.Typeface.MakeFromFile("fonts/Roboto.ttf")
sample = k.SamplingOptions(k.CubicResampler.Mitchell())
cl = lambda x: max(0, min(1, x))


def smooth(x):
    x = cl(x)
    return x * x * (3 - 2 * x)


def rise(x):
    return 1 - (1 - cl(x)) ** 4


def pop(x):
    x = cl(x) - 1
    return 1 + 2.38 * x * x * x + 1.38 * x * x


def go(at, d=0.35):
    return rise((t - at) / d)


def ease(at, d=0.35):
    return smooth((t - at) / d)


def punch(at, d=0.36):
    return pop((t - at) / d)


def pulse():
    return (1 - (t / B) % 1) ** 4


def mix(a, b, u):
    return a + (b - a) * u


def col(c, a=1):
    return c | (round(255 * cl(a)) << 24)


def paint(c, a=1, w=0):
    p = k.Paint(Color=col(c, a), AntiAlias=True)
    if w:
        p.setStyle(k.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(k.Paint.kRound_Cap)
        p.setStrokeJoin(k.Paint.kRound_Join)
    return p


@contextmanager
def tr(x=0, y=0, s=1, rot=0, cx=0, cy=0):
    C.save()
    C.translate(x + cx, y + cy)
    if rot:
        C.rotate(rot)
    C.scale(s, s)
    C.translate(-cx, -cy)
    yield
    C.restore()


def rr(x, y, w, h, r, c, a=1, st=0):
    C.drawRoundRect(R(x, y, w, h), r, r, paint(c, a, st))


def dot(x, y, r, c, a=1, st=0):
    if r > 0:
        C.drawCircle(x, y, r, paint(c, a, st))


def edge(pts, c, w=5, a=1, fill=False):
    p = k.Path()
    p.moveTo(*pts[0])
    for pt in pts[1:]:
        p.lineTo(*pt)
    if fill:
        p.close()
    C.drawPath(p, paint(c, a, 0 if fill else w))


def arc(x, y, r, start, deg, w=5, c=OCEAN, a=1):
    C.drawArc(R(x - r, y - r, 2 * r, 2 * r), start, deg, False, paint(c, a, w))


def pathdraw(p, c, w, a=1, u=1, trail=0, bulb=0):
    z = k.PathMeasure(p, False)
    d = z.getLength()
    line = k.Path()
    if z.getSegment(d * cl(trail), d * cl(u), line, True):
        C.drawPath(line, paint(c, a, w))
    if bulb and 0 < u <= 1:
        pt = z.getPosTan(d * u)[0]
        dot(pt.x(), pt.y(), bulb, c, a)


def grad(x, y, r, c, a):
    p = k.Paint()
    p.setShader(k.GradientShader.MakeRadial((x, y), r, [col(c, a), col(c, 0)]))
    C.drawRect(R(x - r, y - r, 2 * r, 2 * r), p)


def panel(x, y, w, h, r=48, fc=WHITE):
    p = paint(0x052C54, 0.15)
    p.setMaskFilter(k.MaskFilter.MakeBlur(k.BlurStyle.kNormal_BlurStyle, 23))
    C.drawRoundRect(R(x + 4, y + 22, w - 8, h - 8), r, r, p)
    rr(x, y, w, h, r, fc)


@lru_cache(None)
def font(size, wt, wd):
    V = k.FontArguments.VariationPosition
    v = V.Coordinates(
        [
            V.Coordinate(int.from_bytes(axis, "big"), val)
            for axis, val in [(b"wght", wt), (b"wdth", wd)]
        ]
    )
    f = k.Font(ROBO.makeClone(k.FontArguments().setVariationDesignPosition(V(v))), size)
    f.setSubpixel(True)
    f.setHinting(k.FontHinting.kNone)
    f.setLinearMetrics(True)
    f.setEdging(k.Font.Edging.kAntiAlias)
    return f


def txt(x, y, s, size=44, wt=600, c=INK, align="l", maxw=930, a=1, wd=100):
    assert not clean, "Text attempted on clean plate"
    if not s or a <= 0:
        return 0
    f = font(size, wt, wd)
    w = f.measureText(s)
    sx = min(1, maxw / max(1, w))
    x -= {"l": 0, "m": 0.5, "r": 1}[align] * w * sx
    C.save()
    C.translate(x, y)
    C.scale(sx, 1)
    C.drawString(s, 0, 0, f, paint(c, a))
    C.restore()
    return w * sx


def label(x, y, s, size=44, wt=600, c=INK, align="l", maxw=915, a=1, bar=0):
    if not clean:
        return txt(x, y, s, size, wt, c, align, maxw, a)
    if bar:
        x -= {"l": 0, "m": 0.5, "r": 1}[align] * bar
        rr(x, y - size * 0.54, bar, size * 0.34, 12, c, 0.22 * a)


def face(i, x, y, r, outline=0, bc=WHITE):
    if r < 1:
        return
    if outline:
        dot(x, y, r + outline, bc)
    C.save()
    C.clipPath(k.Path.Circle(x, y, r), True)
    C.drawImageRect(
        CAST, R(i * 512 + 2, [175, 155, 210][i], 508, 508), R(x - r, y - r, r * 2, r * 2), sample
    )
    C.restore()


def tick(x, y, r, c=INK, u=1):
    p = k.Path()
    p.moveTo(x - 0.67 * r, y)
    p.lineTo(x - 0.15 * r, y + 0.47 * r)
    p.lineTo(x + 0.72 * r, y - 0.47 * r)
    pathdraw(p, c, r * 0.21, 1, u)


def burst(x, y, r, c, rot=0):
    with tr(x, y, r, rot):
        p = k.Path()
        p.moveTo(0, -1)
        for j in range(4):
            a = j * pi / 2
            p.cubicTo(
                0.12 * cos(a) + 0.22 * sin(a),
                0.12 * sin(a) - 0.22 * cos(a),
                0.22 * cos(a) + 0.12 * sin(a),
                0.22 * sin(a) - 0.12 * cos(a),
                cos(a),
                sin(a),
            )
        p.close()
        C.drawPath(p, paint(c))


def ai(x, y, r, bc=OCEAN, fg=INK):
    dot(x, y, r, bc)
    burst(x - r * 0.1, y + r * 0.08, r * 0.66, fg, 5 * sin(5 * t))
    burst(x + 0.39 * r, y - 0.37 * r, 0.24 * r, fg)


def send(x, y, r, check=False):
    dot(x, y, r, OCEAN)
    if check:
        tick(x, y, r * 0.87)
    else:
        edge([(x - r * 0.37, y), (x, y - r * 0.37), (x + r * 0.37, y)], INK, r * 0.115)
        edge([(x, y - r * 0.27), (x, y + r * 0.4)], INK, r * 0.115)


def clock(x, y, r, clr):
    dot(x, y, r, clr, 1, r * 0.12)
    ang = 5 * t
    edge(
        [(x, y - r * 0.58), (x, y), (x + r * 0.52 * cos(ang), y + r * 0.52 * sin(ang))],
        clr,
        r * 0.13,
    )


def code(x, y, r, c):
    with tr(x, y, r):
        edge([(-0.48, -0.38), (-0.9, 0), (-0.48, 0.38)], c, 0.125)
        edge([(0.48, -0.38), (0.9, 0), (0.48, 0.38)], c, 0.125)
        edge([(0.19, -0.68), (-0.19, 0.68)], c, 0.125)


def connector(x, y, clr, center=False):
    if clean:
        return
    if center:
        x = 540 - (font(38, 650, 100).measureText("Freelancer MCP Connector") + 73) / 2
    ai(x + 25, y - 14, 26, OCEAN, INK)
    txt(x + 73, y, "Freelancer MCP Connector", 38, 650, clr)


def ribbon(flip, light, speed=1):
    # A streaming contour drawn across opposite margins, never masking copy.
    with tr(W if flip else 0, H if flip else 0, 1, 180 if flip else 0):
        phase = t * 1.45 * speed + 2.5 * flip
        for j in range(26):
            u = j / 25
            p = k.Path()
            p.moveTo(-60, 170 + 230 * u + 80 * sin(phase))
            p.cubicTo(
                365,
                -160 + 460 * u + 60 * cos(phase),
                670,
                485 - 570 * u,
                1150,
                50 + 315 * u + 70 * cos(phase),
            )
            C.drawPath(
                p,
                paint(OCEAN, (0.11 + 0.36 * u**2) * (0.62 if light else 1), 1.6 if j != 25 else 3),
            )
            if j in (6, 25):
                f = ((t * 0.37 + 0.25 * flip + 0.022 * j) % 1.5) - 0.2
                pathdraw(p, ORANGE if j == 25 else WHITE, 4, 1, f, f - 0.084, 5)


def bg(light=False, end=False):
    C.clear(col(WHITE if end else 0xE6F5FF if light else INK))
    if not end:
        grad(560, 1070, 1020, WHITE if light else 0x0064A1, 0.99 if light else 0.41)
        grad(90 + 140 * sin(t * 2), 1630, 660, OCEAN, 0.12)
    ribbon(0, light)
    ribbon(1, light)


def head(first, second, start, light=False, pay=False):
    clr = INK if light else WHITE
    connector(84, 384, clr)
    for j, (line, sz) in enumerate([(first, 112), (second, 112)]):
        q = go(start + 0.085 * j, 0.39)
        y = 535 + 118 * j
        C.save()
        C.clipRect(R(65, y - 102, 970, 125))
        txt(
            78, y + 112 * (1 - q), line, sz, 900, clr if j == 0 or light else OCEAN, "l", 916, 1, 96
        )
        C.restore()
    if light:
        q = go(start + 0.21, 0.49)
        rr(85, 692, 161 * q, 12, 6, ORANGE if pay else OCEAN)


def hero_title():
    connector(0, 382, WHITE, True)
    txt(540, 541 + 24 * (1 - go(-0.05)), "YOUR AI CAN HIRE", 110, 900, WHITE, "m", 945, 1, 94)
    with tr(s=0.84 + 0.16 * punch(0.02), cx=540, cy=614):
        txt(540, 676, "REAL PEOPLE.", 146, 900, OCEAN, "m", 952, 1, 93)


def hero():
    p = k.Path()
    p.moveTo(-50, 1180)
    p.cubicTo(285, 640, 1060, 747, 956, 1040)
    p.cubicTo(846, 1324, 115, 1290, 122, 1066)
    p.cubicTo(128, 820, 920, 760, 1150, 1180)
    C.drawPath(p, paint(OCEAN, 0.64, 5))
    pathdraw(p, ORANGE, 10, 1, t / 2.1, t / 2.1 - 0.09, 14)
    for i, x, delay in [(1, 237, -0.04), (2, 843, 0.055), (0, 540, 0.17)]:
        u = punch(delay, 0.46)
        r = (198 if i == 0 else 140) * (0.72 + 0.28 * u + 0.023 * pulse())
        yy = 1006 + 15 * (i != 0) + 9 * sin(t * 4 + i * 3) + 55 * (1 - u)
        face(i, x + (x - 540) * (0.43 * (1 - u)), yy, r, 11, INK)
    burst(347, 841, 45, WHITE, 45 * t)
    burst(760, 1185, 30, ORANGE, -90 * t)
    check = t >= 1.72
    u = ease(1.61, 0.12) - ease(1.74, 0.14)
    with tr(y=-33 * ease(1.71, 0.23), s=1 - 0.03 * u, cx=540, cy=1413):
        panel(72, 1294, 936, 235, 58)
        n = int(12 + 23 * cl(t / 0.63))
        line = "Hire someone to fix my checkout bug."[: n + 1]
        for j, string in enumerate((line[:19], line[19:].lstrip())):
            w = label(128, 1392 + 68 * j, string, 56, 620, INK, "l", 677, 1, 535 if j == 0 else 407)
            if (
                not clean
                and t < 1.38
                and (len(line) > 19) == j
                and (t < 0.7 or int(t * 6) % 2 == 0)
            ):
                rr(132 + w, 1341 + 68 * j, 5, 60, 2, OCEAN)
        send(884, 1412, 65 * (1 - 0.18 * u), check)


def posted():
    q = punch(2.14, 0.5)
    ok = go(3, 0.32)
    for i in range(3):
        a = ((t - 2.14) * 0.82 + i / 3) % 1
        dot(540, 1110, 205 + 486 * a, OCEAN, (1 - a) * 0.45, 3)
    with tr(0, (1 - q) * 165, 0.85 + 0.15 * q, -5 * (1 - q), 540, 1100):
        panel(88, 806, 904, 650, 56)
        rr(89, 808, 902, 647, 56, 0xC6E4F7, 1, 2)
        rr(150, 873, 134, 134, 35, INK)
        code(217, 940, 47, OCEAN)
        # live transmission
        for j in range(3):
            a = (t * 2 - j * 0.21) % 1
            arc(837, 958, 32 + j * 23, -135, 90, 8, INK, 0.28 + 0.72 * (1 - a))
        dot(837, 958, 12, ORANGE)
        label(147, 1118, "Fix checkout bug", 73, 800, INK, "l", 791, 1, 621)
        label(151, 1193, "Web development", 47, 500, SLATE, "l", 745, 1, 355)
        rr(148, 1248, 784, 4, 2, 0xE0EDF5)
        if not ok:
            arc(184, 1351, 29, t * 475, 254, 8, OCEAN)
            label(248, 1370, "Posting…", 50, 650, INK, "l", 664, 1, 303)
        else:
            dot(184, 1351, 36 * punch(3), OCEAN)
            tick(184, 1351, 32, INK, ok)
            label(246, 1368, "Posted on Freelancer.com", 51, 730, INK, "l", 694, ok, 524)
    for i in range(3):
        f = cl((t - 3 - i * 0.095) / 0.48)
        with tr(540, 1130, 1, [-21, -46, 21][i]):
            dot((522 + 68 * f) * [1, -1, 1][i], 0, 13 * sin(f * pi), [INK, OCEAN, ORANGE][i])


def find():
    # Expanding scan, then a match locks in and moves to the foreground.
    names = ["Maya R.", "Andre J.", "Lin C."]
    roles = ["Full-stack developer", "Frontend developer", "Web developer"]
    h = ease(6.67, 0.38)
    for i in range(4):
        u = ((t - 4.28) * 0.58 + 0.25 * i) % 1
        dot(542, 1130, 125 + u * 583, OCEAN, 0.4 * (1 - u), 3)
    for j in (2, 1, 0):
        q = punch(4.29 + j * B, 0.48)
        if q <= 0:
            continue
        y = 781 + 243 * j
        with tr(
            (1 - q) * 800 + (h * 1230 if j else 0),
            0 if j else h * 64,
            1 - (1 - q) * 0.11,
            0,
            540,
            y + 96,
        ):
            height = 207 + 479 * (h if not j else 0)
            panel(82, y, 916, height, 53, INK if not j and h > 0.45 else WHITE)
            if j or h <= 0.45:
                rr(82, y, 916, height, 53, 0xC9E3F4, 1, 2)
            if not j and h > 0.45:
                C.save()
                C.clipRect(R(82, y, 916, height - 18))
                face(j, mix(199, 540, h), mix(884, 1040, h), mix(78, 137, h), 6, OCEAN)
                label(540, 1291, "Maya R.", 75, 800, WHITE, "m", 738, h, 309)
                rr(261, 1334, 558, 87, 43, OCEAN)
                tick(335, 1378, 31, INK, go(6.95))
                label(588, 1395, "Hired for the job", 47, 750, INK, "m", 418, go(6.92), 316)
                burst(726, 948, 41 * go(6.87), WHITE, t * 48)
                burst(375, 1135, 26 * go(6.98), ORANGE, -50 * t)
                C.restore()
            else:
                face(
                    j,
                    mix(199, 540, h) if not j else 199,
                    mix(y + 103, 1040, h) if not j else y + 103,
                    mix(78, 137, h) if not j else 78,
                )
                label(312, y + 91, names[j], 55, 760, INK, "l", 435, 1 if j else 1 - cl(h * 6), 238)
                label(
                    313, y + 155, roles[j], 41, 490, SLATE, "l", 470, 1 if j else 1 - cl(h * 6), 369
                )
                progress = go(4.55 + j * B)
                arc(899, y + 103, 36, -90, 359.99 * progress, 6, OCEAN)
                tick(899, y + 103, 30, INK, go(4.68 + j * B))
                if not j and t > 6:
                    rr(82, y, 916, height, 53, OCEAN, go(6), 7)
    if h < 0.5:
        u = 1 - ease(6.55, 0.2)
        if t < 5.62:
            for j in range(3):
                dot(505 + j * 35, 1557 + 8 * sin(t * 13 - j), 9, INK)
        else:
            label(540, 1576, "3 matches on Freelancer.com", 44, 650, INK, "m", 893, u, 0)


def chat():
    # Same conversation throughout. Typing dots resolve to a message.
    # The thread rises as new messages arrive.
    scroll = 200 * (1 - ease(9.54, 0.43)) + 100 * (1 - ease(10.82, 0.38))
    for j, (at, name, line) in enumerate(
        [
            (8.14, "AI assistant", "Maya started the job."),
            (9.86, "Maya R.", "Found the bug. Fixing it."),
            (12.86, "AI assistant", "Your checkout is fixed."),
        ]
    ):
        if t < at:
            continue
        q = punch(at, 0.38)
        show = go(at + 0.42, 0.33)
        y = [768, 974, 1430][j] + (scroll if j < 2 else 0)
        x = 297 if j == 1 else 207
        w = [635, 685, 714][j]
        with tr((1 - q) * (125 if j == 1 else -125), 25 * (1 - q), 0.92 + 0.08 * q, 0, x, y):
            if j == 1:
                face(0, 192, y + 83, 66, 4, OCEAN)
            else:
                ai(130, y + 82, 55)
            c = OCEAN if j == 1 else WHITE
            rr(x, y, mix(193, w, show), 165, 47, c)
            if not show:
                for i in range(3):
                    dot(x + 56 + i * 39, y + 82 + 9 * sin(15 * t - i), 11, INK)
            else:
                C.save()
                C.clipRect(R(x + 24, y, mix(193, w, show) - 54, 165))
                label(
                    x + 44, y + 61, name, 37, 680, SLATE if j != 1 else INK, "l", w - 90, show, 152
                )
                label(x + 42, y + 124, line, 49, 610, INK, "l", w - 80, show, w - 132)
                C.restore()
    if 8.63 < t < 9.86 or 10.38 < t < 11.14 or 11.6 < t < 12.86:
        y = 1354 if t < 9.86 else 1445 if t < 11.14 else 1502
        for j in range(3):
            dot(506 + j * 34, y + 9 * sin(t * 13 - j), 9, OCEAN)
    state = go(11.14, 0.35)
    if state:
        with tr(0, (1 - state) * 55):
            rr(82, 1183, 913, 198, 47, DARK)
            rr(82, 1183, 913, 198, 47, LINE, 1, 2)
            v = sum(ease(t0, 0.41) for t0 in [11.14, 12, 13.28])
            n = int(v + 0.05)
            label(
                127,
                1266,
                ["Fix in progress", "Bug found", "Code fixed", "All tests passed"][n],
                50,
                660,
                WHITE,
                "l",
                605,
                1,
                380,
            )
            if n == 3:
                tick(908, 1249, 34, OCEAN, go(13.6))
            else:
                label(943, 1265, str(n) + " / 3", 45, 610, SKY, "r")
            for i in range(3):
                rr(127 + i * 280, 1315, 264, 21, 10, LINE)
                rr(127 + i * 280, 1315, 264 * cl(v - i), 21, 10, OCEAN)


def lock(x, y, r, c):
    with tr(x, y, r):
        arc(0, -0.21, 0.5, 180, 180, 0.18, c)
        rr(-0.75, -0.24, 1.5, 1.11, 0.21, c)
        dot(0, 0.2, 0.135, ORANGE)
        edge([(0, 0.24), (0, 0.52)], ORANGE, 0.104)


def pointer(x, y, s):
    with tr(x, y, s, -13):
        pts = [(0, 0), (84, 63), (47, 67), (66, 105), (45, 116), (25, 77), (0, 103), (0, 0)]
        edge(pts, WHITE, 14)
        edge(pts, INK, fill=True)


def pay():
    hit = 45 * B
    q = punch(15, 0.51)
    approved = t >= hit
    settle = go(hit, 0.53)
    push = ease(hit - 0.115, 0.115) - ease(hit, 0.19)
    if approved:
        dot(690, 1411, 1890 * ease(hit, 0.62), OCEAN)
        grad(230, 422, 775, WHITE, 0.48 * settle)
        for i in range(3):
            u = cl((t - hit - i * 0.21) / 1.27)
            dot(540, 1118, 230 + u * 605, WHITE, 0.75 * (1 - u), 4)
    with tr(0, 84 * (1 - q), 0.92 + 0.08 * q - 0.017 * push, 0, 540, 1100):
        panel(88, 780, 904, 772, 55)
        rr(89, 781, 902, 770, 55, 0xCEE3F1, 1, 2)
        face(0, 212, 899, 69)
        label(320, 891, "Maya R.", 56, 780, INK, "l", 550, 1, 216)
        label(320, 952, "Checkout fix", 43, 500, SLATE, "l", 550, 1, 270)
        for j in range(31):
            rr(142 + j * 25.85, 1017, 13, 4, 2, 0xC0D5E2)
        # Amount arrives on a beat and stays unchanged through approval.
        a = go(15.42)
        if clean:
            rr(398, 1081, 284, 174, 31, INK)
            rr(398, 1120, 284, 28, 0, OCEAN)
            rr(431, 1195, 61, 22, 7, WHITE)
            rr(567, 1200, 77, 12, 6, OCEAN)
        else:
            label(540, 1117, "Milestone payment", 43, 540, SLATE, "m", 790)
            label(540, 1261 + 33 * (1 - a), "$150.00", 141, 830, INK, "m", 787, a)
        if approved:
            with tr(s=0.85 + 0.15 * punch(hit, 0.45), cx=540, cy=1409):
                rr(154, 1330, 772, 157, 43, MIST)
                pos = 540 if clean else 342
                dot(pos, 1408, 47, OCEAN)
                tick(pos, 1408, 39, INK, go(hit + 0.035, 0.35))
                label(604, 1430, "Approved", 65, 780, INK, "m", 452, settle)
        else:
            with tr(s=(0.84 + 0.16 * punch(16.28)) * (1 - 0.066 * push), cx=540, cy=1409):
                if t >= 16.28:
                    rr(154, 1330, 772, 157, 43, ORANGE)
                    lock(540 if clean else 249, 1404, 45 if clean else 32, INK)
                    label(585, 1428, "Approve payment", 60, 780, INK, "m", 590, go(16.28))
                else:
                    for j in range(3):
                        dot(499 + 41 * j, 1400 + 11 * sin(t * 16 - j), 11, INK)
        if not approved:
            rr(663, 853, 282, 90, 45, 0xFFEBD9)
            clock(804 if clean else 714, 898, 26, INK)
            label(829, 912, "Pending", 40, 710, INK, "m", 174)
        else:
            dot(879, 899, 47 * punch(hit), INK)
            tick(879, 899, 38, OCEAN, settle)
    if approved:
        for j in range(18):
            u = cl((t - hit - 0.05 * (j % 4)) / (0.85 + 0.175 * (j % 3)))
            a = 2 * pi * j / 18
            x = 540 + (295 + 363 * rise(u)) * cos(a)
            y = 1100 + (330 + 205 * rise(u)) * sin(a) + 103 * u * u
            with tr(x, y, 1, (200 * u + j * 75)):
                if j % 2:
                    burst(0, 0, 32 * sin(pi * u), INK if j % 3 else ORANGE)
                else:
                    rr(-9, -21, 18, 42, 5, WHITE, sin(pi * u))
        u = cl((t - hit) / 0.47)
        dot(725, 1445, 138 * u, INK, 1 - u, 5)
    p = ease(18, 1.06)
    out = ease(hit + 0.06, 0.33)
    if p and out < 1:
        pointer(
            1140 - 415 * p + 75 * out,
            1610 - 165 * p - 80 * sin(p * pi) + 90 * out,
            (1 - 0.25 * push) * (1 - out),
        )


def infinity(x, y, r):
    # One continuous lemniscate. The two moving points trade places.
    with tr(x, y, r):

        def pos(a):
            return (cos(a), 0.485 * sin(2 * a))

        p = k.Path()
        p.moveTo(*pos(0))
        for j in range(1, 321):
            p.lineTo(*pos(pi * j / 160))
        u = go(21.84, 0.66)
        pathdraw(p, OCEAN, 0.074, 1, u)
        for j, c in enumerate([ORANGE, WHITE]):
            a = (t - 21.86) * 3.46 + j * pi
            xx, yy = pos(a)
            dot(xx, yy, 0.143 * u, INK)
            dot(xx, yy, 0.099 * u, c)
        if u > 0.9:
            ai(-0.56, 0, 0.205, OCEAN)
            dot(0.56, -0.075, 0.082, WHITE)
            arc(0.56, 0.172, 0.154, 180, 180, 0.068, WHITE)


def bridge():
    infinity(540, 864, 370)


def bridge_title():
    for j, (line, size) in enumerate([("HIRE SMARTER.", 123), ("STAY IN CONTROL.", 105)]):
        a = go(21.86 + 0.18 * j, 0.34)
        y = 1278 + j * 115
        C.save()
        C.clipRect(R(43, y - 103, 994, 118))
        txt(540, y + 112 * (1 - a), line, size, 900, WHITE if not j else OCEAN, "m", 931, 1, 94)
        C.restore()


def brand():
    w = 839
    h = w * LOGO.height() / LOGO.width()
    C.drawImageRect(LOGO, R((W - w) / 2, 755, w, h), sample)
    txt(540, 1105, "freelancer.com", 73, 690, INK, "m")


CUT = [0, 64, 129, 244, 450, 656, 720, 780]


def scene(n, mode):
    global t, clean, C
    t = n / 30
    clean = mode == "clean"
    index = sum(n >= i for i in CUT) - 1
    S = k.Surface(W, H)
    C = S.getCanvas()
    C.clear(0)
    if mode in ("action", "clean", "final"):
        bg(index in (1, 2, 4, 6), index == 6)
        if index != 6:
            offset = [-136, -135, -188, -168, -183, 96][index] if clean else 0
            with tr(y=offset):
                [hero, posted, find, chat, pay, bridge][index]()
        elif clean:
            dot(540, 960, 126, INK)
            tick(540, 960, 105, OCEAN, go(24, 0.4))
            for i in range(3):
                v = cl((t - 24 - 0.19 * i) / 1.65)
                dot(540, 960, 128 + v * 412, OCEAN, (1 - v) * 0.68, 5)
    if mode in ("titles", "final") and index < 6:
        if index == 0:
            hero_title()
        elif index == 1:
            head("You ask in chat.", "AI posts the job.", 2.11, True)
        elif index == 2:
            head("Your AI finds", "freelancers.", 4.27, True)
        elif index == 3:
            head("Your AI tracks", "the work.", 8.09)
        elif index == 4:
            head("YOU APPROVE", "EVERY PAYMENT.", 14.97, True, True)
        else:
            bridge_title()
    if mode in ("brand", "final", "branded") and index == 6:
        brand()
    return S.makeImageSnapshot()


FF = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
H264 = [
    "-vf",
    "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1",
    "-c:v",
    "libx264",
    "-threads",
    "3",
    "-preset",
    "veryfast",
    "-crf",
    "15",
    "-g",
    "60",
    "-profile:v",
    "high",
    "-level:v",
    "4.1",
    "-colorspace",
    "bt709",
    "-color_trc",
    "bt709",
    "-color_primaries",
    "bt709",
    "-force_key_frames",
    ",".join(str(x / 30) for x in CUT[1:-1]),
    "-movflags",
    "faststart",
    "-fps_mode",
    "cfr",
]


def plate(mode, name, nf=780, start=0):
    alpha = mode == "titles"
    codec = ["-c:v", "qtrle", "-pix_fmt", "argb"] if alpha else H264
    proc = sp.Popen(
        FF
        + ["-f", "rawvideo", "-s", "1080x1920", "-pix_fmt", "rgba", "-framerate", "30", "-i", "-"]
        + codec
        + [name],
        stdin=sp.PIPE,
    )
    for n in range(start, nf):
        if n % 90 == 0:
            print(name, n, flush=True)
        frame = scene(n, mode)
        data = frame.toarray(
            colorType=k.ColorType.kRGBA_8888_ColorType, alphaType=k.AlphaType.kUnpremul_AlphaType
        )
        proc.stdin.write(data)
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError(name)


def deliver(v, f):
    sp.run(
        FF
        + [
            "-i",
            v,
            "-i",
            "edit/Play_Techno_26s.wav",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-movflags",
            "faststart",
            f,
        ],
        check=True,
    )


def build():
    import tempfile

    master()
    scene(720, "brand").save("edit/End_lockup.png")
    plate("titles", "edit/Headlines.mov", 720)
    plate("action", "edit/Conversation.mp4")
    plate("clean", "edit/No_type.mp4")
    deliver("edit/No_type.mp4", "entry_clean.mp4")
    with tempfile.TemporaryDirectory(dir=".") as tmp:
        v = tmp + "/master.mp4"
        plate("final", v)
        deliver(v, "entry_final.mp4")
        # Both clean versions share the first 720 frames. Reuse the locked final 60.
        for idx, (file, params) in enumerate(
            [("edit/No_type.mp4", ["-t", "24"]), (v, ["-ss", "24"])]
        ):
            sp.run(
                FF
                + params
                + [
                    "-i",
                    file,
                    "-an",
                    "-c",
                    "copy",
                    "-frames:v",
                    "720" if idx == 0 else "60",
                    tmp + f"/{idx}.mp4",
                ],
                check=True,
            )
        Path(tmp + "/join.txt").write_text("file '0.mp4'\nfile '1.mp4'\n")
        sp.run(
            FF + ["-f", "concat", "-i", tmp + "/join.txt", "-c", "copy", tmp + "/branded.mp4"],
            check=True,
        )
        deliver(tmp + "/branded.mp4", "entry_clean_branded.mp4")
    for file, target in [("entry_final", "entry_preview"), ("entry_clean", "entry_clean_preview")]:
        sp.run(
            FF
            + [
                "-i",
                file + ".mp4",
                "-vf",
                "scale=360:640:flags=lanczos",
                "-c:v",
                "libx264",
                "-crf",
                "19",
                "-c:a",
                "aac",
                "-b:a",
                "128k",
                "-movflags",
                "faststart",
                target + ".mp4",
            ],
            check=True,
        )


if __name__ == "__main__":
    build()
