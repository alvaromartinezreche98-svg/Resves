"""v509 Features 'every feature, out of the room': the isometric objects that stand for the features (the About room's
style, tools/iso_room.py). The six of the first step are the room's own pieces (same markup), so on scroll they fly
out of the room to their places; the other twelve drop in as the steps change. Each object also renders as its own
small <svg> (viewBox fitted to its drawing)."""
import math, re
from iso_room import P, pts, box, boxes, blob, wall_window, piece, leaves, hanging


def _chair(x, y):
    return boxes(box(x + 0.1, y + 0.1, 0, 0.12, 0.12, 1.5, 'ink'), box(x + 1.0, y + 0.1, 0, 0.12, 0.12, 1.5, 'ink'),
                 box(x + 0.1, y + 1.0, 0, 0.12, 0.12, 1.5, 'ink'), box(x + 1.0, y + 1.0, 0, 0.12, 0.12, 1.5, 'ink'),
                 box(x, y, 1.5, 1.25, 1.25, 0.22, 'sun'), box(x, y + 1.1, 1.72, 1.25, 0.18, 1.5, 'sun'))


def _steam(x, y, z, n=3):
    a, b = P(x, y, z)
    return ''.join(f'<path class="iso-steam" style="--i:{i}" d="M{a + i * 6 - 6:.1f} {b - 4:.1f} c -4 -6 4 -10 0 -16 s 4 -10 0 -16"/>' for i in range(n))


def _ring(x, cy, cz, r, cls, n=24):
    """a circle on a plane facing +x (the left walls' face)"""
    return f'<polygon class="{cls}" points="{pts(*[(x, cy + r * math.cos(t), cz + r * math.sin(t)) for t in [i * 2 * math.pi / n for i in range(n)]])}"/>'


# ---- the room's own pieces (room coordinates) -------------------------------------------------------------
def laptop():
    return boxes(box(5.0, 5.8, 2.64, 1.5, 1.0, 0.08, 'ink'), box(5.0, 5.7, 2.72, 1.5, 0.1, 1.0, 'ink'))

def chair_a():
    return _chair(4.3, 8.4)

def lockers():
    lk = boxes(box(0.0, 1.0, 0, 1.0, 3.2, 4.2, 'sage'))
    lk += ''.join(f'<polyline class="iso-line" points="{pts((1.0, y, 0.15), (1.0, y, 4.05))}"/>' for y in (2.07, 3.13))
    lk += ''.join(f'<polyline class="iso-line" points="{pts((1.0, y + 0.75, 2.0), (1.0, y + 0.75, 2.4))}"/>' for y in (1.0, 2.07, 3.13))
    return lk

def table():
    return boxes(*[box(x, y, 0, 0.18, 0.18, 2.4, 'ink') for x in (4.2, 7.4) for y in (5.4, 7.6)], box(4.0, 5.2, 2.4, 3.8, 2.8, 0.24, 'wood'))

def printer():
    return boxes(box(0.3, 5.6, 0, 1.7, 1.7, 1.7, 'wood'), box(0.45, 5.8, 1.7, 1.4, 1.3, 0.62, 'ink'), box(0.6, 6.0, 2.32, 0.9, 0.9, 0.05, 'wall'))

def coffee():
    return boxes(box(8.6, 0.25, 2.76, 1.1, 0.9, 1.3, 'ink'), box(8.75, 0.95, 2.76, 0.8, 0.25, 0.12, 'clay'),
                 box(10.4, 0.6, 2.76, 0.35, 0.35, 0.42, 'sun'), box(11.0, 0.7, 2.76, 0.35, 0.35, 0.42, 'clay')) + _steam(9.2, 0.7, 4.1)

def bed():
    a, b = P(8.2, 10.6, 0.25)
    return boxes(box(8.8, 9.0, 0, 2.6, 2.0, 0.35, 'clay'), box(9.05, 9.25, 0.35, 2.1, 1.5, 0.08, 'sun')) + f'<circle class="iso-ball" cx="{a:.1f}" cy="{b:.1f}" r="6"/>'


# ---- the other objects (own coordinates) ------------------------------------------------------------------
def booth():
    door = pts((0.3, 1.6, 0.25), (1.3, 1.6, 0.25), (1.3, 1.6, 3.5), (0.3, 1.6, 3.5))
    side = pts((1.6, 0.3, 1.2), (1.6, 1.3, 1.2), (1.6, 1.3, 3.3), (1.6, 0.3, 3.3))
    return (boxes(box(0, 0, 0, 1.6, 1.6, 4.0, 'sage'), box(0.3, 0.3, 4.0, 1.0, 1.0, 0.14, 'sun'))
            + f'<polygon class="iso-glass" points="{door}"/><polygon class="iso-frame iso-frame--thin" points="{door}"/>'
            + f'<polygon class="iso-glass" points="{side}"/><polyline class="iso-line" points="{pts((1.15, 1.6, 1.7), (1.15, 1.6, 2.1))}"/>')

def sofa():
    return boxes(box(0.2, 0.3, 0, 2.0, 3.8, 1.0, 'sofa'), box(0.0, 0.3, 1.0, 0.6, 3.8, 1.2, 'sofa'),
                 box(0.2, 0.0, 0, 2.0, 0.35, 1.6, 'sofa'), box(0.2, 4.1, 0, 2.0, 0.35, 1.6, 'sofa'),
                 box(0.7, 0.8, 1.0, 0.5, 1.0, 0.8, 'sun'), box(0.7, 2.6, 1.0, 0.5, 1.0, 0.8, 'clay'))

def terrace():
    c, r, z = (1.6, 1.6), 1.5, 3.1
    rim = [(c[0] + r * math.cos(t), c[1] + r * math.sin(t), z) for t in [i * math.pi / 4 for i in range(8)]]
    top = (c[0], c[1], z + 0.5)
    canopy = ''.join(f'<polygon class="m-{"sun" if i % 2 else "clay"} f-t" points="{pts(rim[i], rim[(i + 1) % 8], top)}"/>' for i in range(8))
    return (boxes(box(0, 0, 0, 3.2, 3.2, 0.15, 'wood'), box(1.55, 1.55, 0.15, 0.1, 0.1, 2.95, 'ink'),
                  box(2.3, 0.4, 0.15, 0.7, 0.7, 0.7, 'clay')) + '<g class="iso-sway">' + leaves(2.65, 0.75, 0.85, 4, 22) + '</g>' + canopy)

def mat():
    a, b = P(1.6, 2.4, 0.45)
    return (boxes(box(0, 0, 0, 1.1, 3.2, 0.08, 'sage'), box(0.15, 3.0, 0.08, 0.8, 0.35, 0.3, 'sage'))
            + f'<circle class="iso-ball iso-ball--lg" cx="{a:.1f}" cy="{b:.1f}" r="15"/>')

def art():
    poster = pts((0.17, 0.25, 0.5), (0.17, 2.0, 0.5), (0.17, 2.0, 2.7), (0.17, 0.25, 2.7))
    sun = _ring(0.18, 1.45, 2.0, 0.35, 'iso-poster iso-poster--b', 16)
    hill = pts((0.18, 0.3, 0.55), (0.18, 1.0, 1.4), (0.18, 1.5, 0.9), (0.18, 1.95, 1.3), (0.18, 1.95, 0.55))
    return (boxes(box(0, 0, 0, 0.16, 2.3, 3.0, 'wood'), box(-0.6, 0.2, 0, 0.6, 0.12, 0.12, 'ink'), box(-0.6, 2.0, 0, 0.6, 0.12, 0.12, 'ink'))
            + f'<polygon class="iso-glass" points="{poster}"/>{sun}<polygon class="m-sofa f-t" points="{hill}"/><polygon class="iso-frame iso-frame--thin" points="{poster}"/>')

def mail():
    env = pts((0.35, 0.25, 1.86), (1.35, 0.25, 1.86), (1.35, 0.95, 1.86), (0.35, 0.95, 1.86))
    flap = pts((0.35, 0.25, 1.87), (0.85, 0.6, 1.87), (1.35, 0.25, 1.87))
    return (boxes(box(0, 0, 0, 1.8, 1.3, 1.05, 'wood'), box(0.2, 0.1, 1.05, 1.3, 1.0, 0.75, 'clay'))
            + f'<polygon class="m-wall f-t" points="{env}"/><polyline class="iso-line" points="{flap}"/>'
            + f'<polyline class="iso-line" points="{pts((0.9, 0, 0.05), (0.9, 0, 1.0))}"/>')

def pin():
    ha, hb = P(2.1, 0.9, 1.9); ta, tb = P(2.1, 0.9, 0.22)
    return (boxes(box(0, 0, 0, 3.2, 3.2, 0.2, 'sage'), box(1.4, 0, 0.2, 0.4, 3.2, 0.02, 'wall'), box(0, 1.6, 0.2, 3.2, 0.4, 0.02, 'wall'),
                  box(0.3, 2.3, 0.2, 0.8, 0.6, 0.5, 'wall'), box(2.3, 2.3, 0.2, 0.6, 0.6, 0.8, 'wall'))
            + f'<path class="iso-pin" d="M{ta:.1f} {tb:.1f} L{ha - 9:.1f} {hb + 6:.1f} A 11 11 0 1 1 {ha + 9:.1f} {hb + 6:.1f} Z"/>'
            + f'<circle class="iso-pin-dot" cx="{ha:.1f}" cy="{hb:.1f}" r="4"/>')

def clock():
    face = _ring(0.41, 1.2, 1.9, 0.95, 'm-wall f-t')
    return (boxes(box(0, 0, 0, 0.4, 2.4, 3.0, 'ink'), box(0.05, 0.9, 3.0, 0.3, 0.6, 0.25, 'sun'))
            + face + f'<polyline class="iso-line iso-line--hand" points="{pts((0.42, 1.2, 1.9), (0.42, 1.2, 2.6))}"/>'
            + f'<polyline class="iso-line iso-line--hand" points="{pts((0.42, 1.2, 1.9), (0.42, 1.7, 1.9))}"/>')

def cleaning():
    return (boxes(box(0, 0, 0, 1.2, 1.2, 1.0, 'sage'), box(0.1, 0.1, 1.0, 1.0, 1.0, 0.06, 'wall'),
                  box(1.6, 0.3, 0, 0.6, 0.6, 1.4, 'sun'), box(1.75, 0.45, 1.4, 0.3, 0.3, 0.3, 'ink'), box(1.75, 0.2, 1.6, 0.3, 0.3, 0.12, 'ink'))
            + ''.join(f'<path class="iso-spark" style="--i:{i}" d="M{P(1.9, -0.4 - i * 0.3, 1.9 + i * 0.3)[0]:.1f} {P(1.9, -0.4 - i * 0.3, 1.9 + i * 0.3)[1]:.1f} m -5 0 h 10 m -5 -5 v 10"/>' for i in range(2)))

def desk():
    a, b = P(2.3, 0.5, 2.05)
    return (boxes(box(0, 0, 0, 3.2, 1.2, 1.9, 'wood'), box(-0.1, -0.1, 1.9, 3.4, 1.4, 0.14, 'ink'), box(0.4, 0.3, 2.04, 0.7, 0.5, 0.06, 'wall'))
            + f'<ellipse class="iso-bell" cx="{a:.1f}" cy="{b - 5:.1f}" rx="9" ry="7"/><rect class="iso-bell" x="{a - 11:.1f}" y="{b - 1:.1f}" width="22" height="3" rx="1.5"/>')

def together():
    legs = [box(x, y, 0, 0.14, 0.14, 1.6, 'ink') for x in (0.2, 3.3) for y in (0.2, 1.2)]
    stools = [box(x, y, 0, 0.7, 0.7, 1.0, c) for (x, y, c) in ((0.4, -0.9, 'sun'), (1.6, -0.9, 'clay'), (2.8, -0.9, 'sage'),
                                                                (0.4, 1.8, 'clay'), (1.6, 1.8, 'sage'), (2.8, 1.8, 'sun'))]
    back = [s for s in stools[:3]]; front = [s for s in stools[3:]]
    return boxes(*back) + boxes(*legs, box(0, 0, 1.6, 3.6, 1.5, 0.15, 'wood'), box(1.0, 0.5, 1.75, 0.35, 0.35, 0.4, 'clay'), box(2.2, 0.6, 1.75, 0.35, 0.35, 0.4, 'sun')) + boxes(*front)


OBJ = {'laptop': laptop, 'chair-a': chair_a, 'lockers': lockers, 'table': table, 'printer': printer, 'coffee': coffee, 'bed': bed,
       'booth': booth, 'sofa': sofa, 'terrace': terrace, 'mat': mat, 'art': art, 'mail': mail, 'pin': pin, 'clock': clock,
       'cleaning': cleaning, 'desk': desk, 'together': together}


def bbox(m, pad=8):
    xs, ys = [], []
    for pl in re.findall(r'points="([^"]+)"', m):
        for xy in pl.split():
            x, y = xy.split(','); xs.append(float(x)); ys.append(float(y))
    for cx, cy, r in re.findall(r'<circle[^>]*cx="([-\d.]+)" cy="([-\d.]+)" r="([-\d.]+)"', m):
        xs += [float(cx) - float(r), float(cx) + float(r)]; ys += [float(cy) - float(r), float(cy) + float(r)]
    for cx, cy, rx, ry in re.findall(r'<ellipse[^>]*cx="([-\d.]+)" cy="([-\d.]+)" rx="([-\d.]+)" ry="([-\d.]+)"', m):
        xs += [float(cx) - float(rx), float(cx) + float(rx)]; ys += [float(cy) - float(ry), float(cy) + float(ry)]
    for x, y in re.findall(r'd="M([-\d.]+) ([-\d.]+)', m):
        xs.append(float(x)); ys.append(float(y) - 36)          # steam / sparks rise above their start
    x0, x1, y0, y1 = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
    return x0, y0, x1 - x0, y1 - y0


def svg(name):
    m = OBJ[name]()
    x, y, w, h = bbox(m)
    return f'<svg class="iso iso--obj" viewBox="{x:.1f} {y:.1f} {w:.1f} {h:.1f}" aria-hidden="true" focusable="false"><g class="fz__g">{m}</g></svg>'


FEAT = ('laptop', 'chair-a', 'lockers', 'table', 'printer', 'coffee')   # the room's pieces that become the first step's features


def room(lang):
    p = []
    p.append(piece('floor', boxes(box(-0.4, -0.4, -0.5, 12.4, 12.4, 0.5, 'floor')), 0, 260, 4, 0.2))
    p.append(piece('wall-l', boxes(box(-0.4, 0, 0, 0.4, 12, 7, 'wall')), -560, -60, -16, 0.6))
    p.append(piece('wall-b', boxes(box(0, -0.4, 0, 12, 0.4, 7, 'wall')), 520, -220, 14, 0.6))
    p.append(piece('rug', boxes(box(3.4, 8.0, 0, 5.0, 3.2, 0.06, 'rug')), -200, 260, -10, 0.4))
    p.append(piece('wins', wall_window(1.0, 3.4, 2.6, 5.4), -260, -420, -20, 0.9))
    frame = (f'<polygon class="iso-poster" points="{pts((4.4, 0.02, 4.4), (5.4, 0.02, 4.4), (5.4, 0.02, 5.8), (4.4, 0.02, 5.8))}"/>'
             f'<polygon class="iso-poster iso-poster--b" points="{pts((5.8, 0.02, 4.8), (6.4, 0.02, 4.8), (6.4, 0.02, 5.8), (5.8, 0.02, 5.8))}"/>')
    p.append(piece('posters', frame, 200, -520, 24, 1.0))
    p.append(piece('vines', hanging(2.2, 6.6), -320, -560, -18, 1.1))
    p.append(piece('counter', boxes(box(7.0, 0.1, 0, 4.8, 1.5, 2.6, 'wood'), box(6.9, 0.0, 2.6, 5.0, 1.7, 0.16, 'ink')), 600, -160, 22, 1.0))
    p.append(piece('coffee', coffee(), 640, -360, 36, 1.6))
    p.append(piece('lockers', lockers(), -640, -200, -26, 1.2))
    p.append(piece('printer', printer(), -660, 60, -34, 1.4))
    p.append(piece('table', table(), -80, -300, 12, 1.5))
    p.append(piece('laptop', laptop(), 140, -440, -30, 1.8))
    p.append(piece('chair-a', chair_a(), -560, 160, -32, 2.0))
    p.append(piece('chair-b', _chair(6.5, 8.4), 560, 180, 36, 2.0))
    pot = boxes(box(10.4, 4.2, 0, 1.1, 1.1, 1.1, 'clay')) + '<g class="iso-sway">' + leaves(10.95, 4.75, 1.1, 5, 34) + '</g>'
    p.append(piece('plant', pot, 680, -40, 28, 1.2))
    p.append(piece('bed', bed(), 620, 220, 24, 1.3))
    out = ''.join(p)
    for n in FEAT:
        out = out.replace(f'class="iso-p iso-p--{n}"', f'class="iso-p iso-p--{n} is-feat" data-fz-piece="{n}"', 1)
    title = ('A drawing of a corner of Resvés: the coffee counter, lockers, the printer, a meeting table with yellow chairs, a plant and a dog bed.'
             if lang == 'en' else 'Um desenho de um canto do Resvés: o balcão do café, os cacifos, a impressora, uma mesa de reuniões com cadeiras amarelas, uma planta e uma cama de cão.')
    return (f'<svg class="iso iso--fz" viewBox="-300 -215 600 545" role="img" aria-labelledby="isofz-t-{lang}">'
            f'<title id="isofz-t-{lang}">{title}</title>{out}</svg>')
