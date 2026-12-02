"""v362 About hero (after mkvision.studio): an isometric drawing of the Resvés room — white walls, the arched window,
the long desk with yellow chairs, the green sofa, hanging plants, the shelf. Every object is its own <g class="iso-p">
with a scatter vector (data-dx/dy/r), so landing.js can assemble it on load, float it idly and blow it apart on scroll.
Colours are classes (landing.css v362) so the palette stays in tokens."""
import math

S = 26                      # px per unit
C30, S30 = math.cos(math.pi / 6), 0.5


def P(x, y, z):
    return ((x - y) * C30 * S, (x + y) * S30 * S - z * S)


def pts(*xyz):
    return ' '.join(f'{a:.1f},{b:.1f}' for a, b in (P(*p) for p in xyz))


def box(x, y, z, w, d, h, m):
    top = pts((x, y, z + h), (x + w, y, z + h), (x + w, y + d, z + h), (x, y + d, z + h))
    rgt = pts((x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h))
    lft = pts((x, y + d, z), (x + w, y + d, z), (x + w, y + d, z + h), (x, y + d, z + h))
    return (x + y + z, f'<polygon class="m-{m} f-r" points="{rgt}"/><polygon class="m-{m} f-l" points="{lft}"/><polygon class="m-{m} f-t" points="{top}"/>')


def boxes(*bs):
    return ''.join(b[1] for b in sorted(bs, key=lambda b: b[0]))


def blob(x, y, z, rx, ry, cls, rot=0):
    a, b = P(x, y, z)
    return f'<ellipse class="{cls}" cx="{a:.1f}" cy="{b:.1f}" rx="{rx}" ry="{ry}" transform="rotate({rot} {a:.1f} {b:.1f})"/>'


def arch_window():
    # on the left wall's inner face (x = 0): a rectangle with a half-circle top — the site's arch
    y0, y1, z0, zs, cy, r = 3.2, 7.2, 1.4, 4.0, 5.2, 2.0
    ring = [(0, y1, z0), (0, y1, zs)] + [(0, cy + r * math.cos(t), zs + r * math.sin(t)) for t in [i * math.pi / 16 for i in range(17)]] + [(0, y0, zs), (0, y0, z0)]
    glass = pts(*ring)
    sun = pts((0.05, y0, 0.02), (0.05, y1, 0.02), (3.6, y1 + 1.4, 0.02), (3.6, y0 + 1.4, 0.02))
    mull = f'<polyline class="iso-line" points="{pts((0, cy, z0), (0, cy, zs + r))}"/><polyline class="iso-line" points="{pts((0, y0, 3.0), (0, y1, 3.0))}"/>'
    return f'<polygon class="iso-sunpatch" points="{sun}"/><polygon class="iso-glass" points="{glass}"/>{mull}<polygon class="iso-frame" points="{glass}"/>'


def wall_window(x0, x1, z0, z1):
    g = pts((x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1))
    m = (x0 + x1) / 2
    return (f'<polygon class="iso-glass" points="{g}"/><polyline class="iso-line" points="{pts((m, 0, z0), (m, 0, z1))}"/>'
            f'<polygon class="iso-frame" points="{g}"/>')


def piece(name, body, dx, dy, r, depth):
    return f'<g class="iso-p iso-p--{name}" data-dx="{dx}" data-dy="{dy}" data-r="{r}" data-depth="{depth}">{body}</g>'


def leaves(x, y, z, n, spread, cls='iso-leaf'):
    out = []
    for i in range(n):
        t = i / max(1, n - 1) - 0.5
        a, b = P(x, y, z)
        out.append(f'<ellipse class="{cls}" style="--i:{i}" cx="{a + t * spread:.1f}" cy="{b - 10 - abs(t) * -8:.1f}" rx="7" ry="15" transform="rotate({t * 70:.0f} {a + t * spread:.1f} {b:.1f})"/>')
    return ''.join(out)


def hanging(x, z):
    a, b = P(x, 0.3, z)
    vines = ''.join(f'<path class="iso-vine" style="--i:{i}" d="M{a + o:.1f} {b:.1f} q {4 - i * 3} {22 + i * 10} {-2 + i * 2} {44 + i * 16}"/>' for i, o in enumerate((-8, 0, 8)))
    drops = ''.join(f'<ellipse class="iso-leaf iso-leaf--sm" cx="{a + o:.1f}" cy="{b + 18 + k * 13:.1f}" rx="4.5" ry="7"/>' for o in (-7, 1, 9) for k in range(3))
    return vines + drops


def room(lang):
    p = []
    p.append(piece('floor', boxes(box(-0.4, -0.4, -0.5, 12.4, 12.4, 0.5, 'floor')), 0, 90, 3, 0.2))
    p.append(piece('wall-l', boxes(box(-0.4, 0, 0, 0.4, 12, 7, 'wall')), -520, -120, -18, 0.6))
    p.append(piece('wall-b', boxes(box(0, -0.4, 0, 12, 0.4, 7, 'wall')), 480, -260, 16, 0.6))
    p.append(piece('arch', arch_window(), -620, 40, -28, 0.9))
    p.append(piece('wins', wall_window(1.2, 3.6, 2.4, 5.2) + wall_window(4.6, 7.0, 2.4, 5.2), 120, -460, 22, 0.9))
    shelf = boxes(*[box(8.4, 0, z, 3.0, 0.9, 0.14, 'wood') for z in (2.0, 3.6, 5.2)],
                  box(8.7, 0.1, 2.14, 0.3, 0.6, 0.9, 'clay'), box(9.05, 0.1, 2.14, 0.25, 0.6, 0.7, 'sun'), box(9.4, 0.1, 2.14, 0.3, 0.6, 1.0, 'sage'),
                  box(10.2, 0.1, 3.74, 0.6, 0.6, 0.6, 'clay'), box(9.0, 0.1, 3.74, 0.28, 0.6, 1.0, 'ink'))
    p.append(piece('shelf', shelf, 560, -200, 34, 1.0))
    a, b = P(5.6, 0, 6.2)
    frame = (f'<polygon class="iso-poster" points="{pts((7.4, 0.02, 5.6), (8.2, 0.02, 5.6), (8.2, 0.02, 6.6), (7.4, 0.02, 6.6))}"/>'
             f'<polygon class="iso-poster iso-poster--b" points="{pts((3.9, 0.02, 5.7), (4.4, 0.02, 5.7), (4.4, 0.02, 6.5), (3.9, 0.02, 6.5))}"/>')
    p.append(piece('posters', frame, 260, -520, -26, 1.0))
    p.append(piece('vines', hanging(1.6, 6.6) + hanging(6.2, 6.6), -200, -560, 18, 1.1))
    p.append(piece('rug', boxes(box(4.6, 8.4, 0, 4.4, 2.8, 0.06, 'rug')), 520, 120, -14, 0.4))
    pot = boxes(box(10.2, 2.4, 0, 1.1, 1.1, 1.1, 'clay')) + '<g class="iso-sway">' + leaves(10.75, 2.95, 1.1, 5, 34) + '</g>'
    p.append(piece('plant', pot, 600, 80, 30, 1.2))
    sofa = boxes(box(0.2, 7.6, 0, 2.0, 3.8, 1.0, 'sofa'), box(0.0, 7.6, 1.0, 0.6, 3.8, 1.2, 'sofa'),
                 box(0.2, 7.3, 0, 2.0, 0.35, 1.6, 'sofa'), box(0.2, 11.4, 0, 2.0, 0.35, 1.6, 'sofa'),
                 box(0.7, 8.1, 1.0, 0.5, 1.0, 0.8, 'sun'), box(0.7, 9.9, 1.0, 0.5, 1.0, 0.8, 'sun'))
    p.append(piece('sofa', sofa, -620, -40, -24, 1.3))
    desk = boxes(box(3.0, 4.8, 0, 0.18, 0.18, 2.6, 'ink'), box(7.8, 4.8, 0, 0.18, 0.18, 2.6, 'ink'),
                 box(3.0, 6.9, 0, 0.18, 0.18, 2.6, 'ink'), box(7.8, 6.9, 0, 0.18, 0.18, 2.6, 'ink'))
    desk += boxes(box(2.8, 4.6, 2.6, 5.4, 2.6, 0.25, 'wood'))
    lap = boxes(box(4.0, 5.3, 2.85, 1.7, 1.2, 0.08, 'ink'), box(4.0, 5.2, 2.93, 1.7, 0.1, 1.2, 'ink'))
    sa, sb = P(4.85, 5.31, 3.6)
    lap += f'<rect class="iso-code" x="{sa - 16:.1f}" y="{sb - 4:.1f}" width="22" height="3" rx="1.5" transform="skewY(30)" style="transform-box:fill-box;transform-origin:center"/>'
    ma, mb = P(6.9, 5.9, 3.3)
    mug = boxes(box(6.7, 5.7, 2.85, 0.4, 0.4, 0.45, 'clay')) + ''.join(
        f'<path class="iso-steam" style="--i:{i}" d="M{ma + i * 6 - 6:.1f} {mb - 4:.1f} c -4 -6 4 -10 0 -16 s 4 -10 0 -16"/>' for i in range(3))
    p.append(piece('desk', desk, -60, -380, 14, 1.5))
    p.append(piece('laptop', lap, -160, -420, -40, 1.8))
    p.append(piece('mug', mug, 360, -360, 50, 1.9))
    def chair(x):
        return boxes(box(x + 0.1, 7.7, 0, 0.12, 0.12, 1.5, 'ink'), box(x + 1.0, 7.7, 0, 0.12, 0.12, 1.5, 'ink'),
                     box(x + 0.1, 8.6, 0, 0.12, 0.12, 1.5, 'ink'), box(x + 1.0, 8.6, 0, 0.12, 0.12, 1.5, 'ink'),
                     box(x, 7.6, 1.5, 1.25, 1.25, 0.22, 'sun'), box(x, 8.7, 1.72, 1.25, 0.18, 1.5, 'sun'))
    p.append(piece('chair-a', chair(3.6), -640, 90, -38, 2.0))
    p.append(piece('chair-b', chair(6.2), 640, 60, 42, 2.0))
    return (f'<svg class="iso" viewBox="-300 -215 600 545" role="img" aria-labelledby="iso-t-{lang}">'
            f'<title id="iso-t-{lang}">{"A drawing of the Resvés room: white walls, an arched window, a long desk with yellow chairs, a green sofa and hanging plants." if lang == "en" else "Um desenho da sala do Resvés: paredes brancas, uma janela em arco, uma mesa comprida com cadeiras amarelas, um sofá verde e plantas suspensas."}</title>'
            + ''.join(p) + '</svg>')


def features_room(lang):
    """v508 Features 'every feature': a second isometric room in the About hero's style — the kitchen-and-meeting corner
    (coffee counter, lockers, printer, meeting table, plant, the dog's bed). Pieces carry scatter vectors: on scroll the
    room comes apart (left pieces fly left, right pieces right) and the features take their places."""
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
    # the coffee counter along the back wall (right), the machine and two mugs with steam
    counter = boxes(box(7.0, 0.1, 0, 4.8, 1.5, 2.6, 'wood'), box(6.9, 0.0, 2.6, 5.0, 1.7, 0.16, 'ink'))
    ma, mb = P(9.2, 0.7, 4.1)
    machine = boxes(box(8.6, 0.25, 2.76, 1.1, 0.9, 1.3, 'ink'), box(8.75, 0.95, 2.76, 0.8, 0.25, 0.12, 'clay'),
                    box(10.4, 0.6, 2.76, 0.35, 0.35, 0.42, 'sun'), box(11.0, 0.7, 2.76, 0.35, 0.35, 0.42, 'clay'))
    steam = ''.join(f'<path class="iso-steam" style="--i:{i}" d="M{ma + i * 6 - 6:.1f} {mb - 4:.1f} c -4 -6 4 -10 0 -16 s 4 -10 0 -16"/>' for i in range(3))
    p.append(piece('counter', counter, 600, -160, 22, 1.0))
    p.append(piece('coffee', machine + steam, 640, -360, 36, 1.6))
    # lockers on the left wall
    lk = boxes(box(0.0, 1.0, 0, 1.0, 3.2, 4.2, 'sage'))
    lk += ''.join(f'<polyline class="iso-line" points="{pts((1.0, y, 0.15), (1.0, y, 4.05))}"/>' for y in (2.07, 3.13))
    lk += ''.join(f'<polyline class="iso-line" points="{pts((1.0, y + 0.75, 2.0), (1.0, y + 0.75, 2.4))}"/>' for y in (1.0, 2.07, 3.13))
    p.append(piece('lockers', lk, -640, -200, -26, 1.2))
    # the printer on its low cabinet (left, front)
    pr = boxes(box(0.3, 5.6, 0, 1.7, 1.7, 1.7, 'wood'), box(0.45, 5.8, 1.7, 1.4, 1.3, 0.62, 'ink'), box(0.6, 6.0, 2.32, 0.9, 0.9, 0.05, 'wall'))
    p.append(piece('printer', pr, -660, 60, -34, 1.4))
    # the meeting table with two yellow chairs (centre)
    table = boxes(*[box(x, y, 0, 0.18, 0.18, 2.4, 'ink') for x in (4.2, 7.4) for y in (5.4, 7.6)], box(4.0, 5.2, 2.4, 3.8, 2.8, 0.24, 'wood'))
    lap = boxes(box(5.0, 5.8, 2.64, 1.5, 1.0, 0.08, 'ink'), box(5.0, 5.7, 2.72, 1.5, 0.1, 1.0, 'ink'))
    def chair(x, y):
        return boxes(box(x + 0.1, y + 0.1, 0, 0.12, 0.12, 1.5, 'ink'), box(x + 1.0, y + 0.1, 0, 0.12, 0.12, 1.5, 'ink'),
                     box(x + 0.1, y + 1.0, 0, 0.12, 0.12, 1.5, 'ink'), box(x + 1.0, y + 1.0, 0, 0.12, 0.12, 1.5, 'ink'),
                     box(x, y, 1.5, 1.25, 1.25, 0.22, 'sun'), box(x, y + 1.1, 1.72, 1.25, 0.18, 1.5, 'sun'))
    p.append(piece('table', table, -80, -300, 12, 1.5))
    p.append(piece('laptop', lap, 140, -440, -30, 1.8))
    p.append(piece('chair-a', chair(4.3, 8.4), -560, 160, -32, 2.0))
    p.append(piece('chair-b', chair(6.5, 8.4), 560, 180, 36, 2.0))
    # the plant (right) and the dog's bed with its ball (right, front)
    pot = boxes(box(10.4, 4.2, 0, 1.1, 1.1, 1.1, 'clay')) + '<g class="iso-sway">' + leaves(10.95, 4.75, 1.1, 5, 34) + '</g>'
    p.append(piece('plant', pot, 680, -40, 28, 1.2))
    bed = boxes(box(8.8, 9.0, 0, 2.6, 2.0, 0.35, 'clay'), box(9.05, 9.25, 0.35, 2.1, 1.5, 0.08, 'sun'))
    ba, bb = P(8.2, 10.6, 0.25)
    bed += f'<circle class="iso-ball" cx="{ba:.1f}" cy="{bb:.1f}" r="6"/>'
    p.append(piece('bed', bed, 620, 220, 24, 1.3))
    title = ('A drawing of a corner of Resvés: the coffee counter, lockers, the printer, a meeting table with yellow chairs, a plant and a dog bed.'
             if lang == 'en' else 'Um desenho de um canto do Resvés: o balcão do café, os cacifos, a impressora, uma mesa de reuniões com cadeiras amarelas, uma planta e uma cama de cão.')
    return (f'<svg class="iso iso--fz" viewBox="-300 -215 600 545" role="img" aria-labelledby="isofz-t-{lang}">'
            f'<title id="isofz-t-{lang}">{title}</title>' + ''.join(p) + '</svg>')
