"""RESVÉS object system (v98): the workspace objects of the preloader, as one family of reusable assets.

Style (one rule set for every object, see docs/OBJECTS.md):
  · drawn in the logo's language: rounded geometric volumes, no outlines, no gradients
  · "soft 3D": every volume has three tones from the brand ramps — a lit face, a shade face (the right side,
    light comes from the upper left) and a highlight edge — so they read as small solid objects
  · palette: green / sage / sun / clay / oak / ink tokens only (tokens.css); the cup stays sun-yellow and the
    chair deep green, exactly as in the preloader
  · one canvas: viewBox 0 0 120 140, every object stands on the same ground line (y ≈ 128), so any object
    can take any frame without retuning

Each object carries a meaning and is used only where that meaning is the message:
  chair   your own office, ready to move in     → hero of Home and Private offices (the preloader's chair stays)
  laptop  work-ready: desks, internet, plans    → hero of Memberships · the Features sections
  lamp    focus, 24/7 access                    → hero of Features
  books   story, workshops, "a new chapter"     → hero of About · the offices' final call ("Your next chapter")
  plant   community, growing together           → the seam into Community (section transition)
  cup     "come by for a coffee"                → the Contact call at the end of every page

Markup (added at build by tools/stage.py → apply(); the page sources stay unchanged):
  <span class="obj obj--hero" data-obj="chair" aria-hidden="true"><svg class="obj__svg" viewBox="0 0 120 140"><use href="#o-chair"/></svg></span>
Styles: landing.css v98 · motion: landing.js "objects" (entrance turn, idle float, scroll drift).
"""
import re

T = {  # brand tokens (tokens.css) — the objects keep their colours in both themes, like a printed sticker
    'g9': 'var(--green-900, #162B21)', 'g8': 'var(--green-800)', 'g7': 'var(--green-700)', 'g6': 'var(--green-600)',
    's2': 'var(--sage-200)', 's3': 'var(--sage-300)', 's4': 'var(--sage-400)', 's7': 'var(--sage-700)',
    'u3': 'var(--sun-300)', 'u5': 'var(--sun-500)', 'u6': 'var(--sun-600)', 'u7': 'var(--sun-700)',
    'c3': 'var(--clay-300)', 'c5': 'var(--clay-500)', 'c6': 'var(--clay-600)', 'c7': 'var(--clay-700)',
    'o4': 'var(--carvalho-400)', 'o7': 'var(--carvalho-700)', 'cr': 'var(--cream, #F7F2EA)', 'ink': 'var(--ink, #151A16)',
}

def P(d, t, extra=''):
    return f'<path d="{d}" style="fill:{T[t]}"{extra}/>'

def E(cx, cy, rx, ry, t):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" style="fill:{T[t]}"/>'

def R(x, y, w, h, r, t, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" style="fill:{T[t]}"{extra}/>'

def L(d, t, w):
    return f'<path d="{d}" style="fill:none;stroke:{T[t]};stroke-width:{w};stroke-linecap:round;stroke-linejoin:round"/>'

OBJECTS = {
    # the preloader's cup: sun yellow body, shade on the right, a clay coffee surface, saucer, two wisps
    'cup': ''.join([
        E(60, 126, 44, 7, 'u7'), E(60, 123, 44, 7, 'u5'), E(60, 121.5, 30, 4, 'u6'),
        P('M86 76h5a14 14 0 0 1 0 28h-5v-7h5a7 7 0 0 0 0-14h-5Z', 'u6'),
        P('M32 70h56v30q0 22-22 22H54q-22 0-22-22Z', 'u5'),
        P('M62 70h26v30q0 22-22 22h-4Z', 'u6'),
        L('M37 77v21q0 9 5 14', 'u3', 3),
        E(60, 70, 28, 6.5, 'u3'), E(60, 70.5, 24, 4.6, 'c7'),
        L('M50 56c-6-7 6-12 0-20', 's4', 3.5), L('M66 56c-6-7 6-12 0-20', 's4', 3.5),
    ]),
    # the preloader's chair: deep green, the backrest with its own thickness, armrests, gas lift, star base
    'chair': ''.join([
        R(43, 22, 44, 58, 14, 'g8'), R(37, 20, 44, 58, 14, 'g7'), R(42, 26, 6, 40, 3, 'g6'),
        R(55, 76, 8, 10, 2, 'g8'),
        R(24, 64, 8, 26, 4, 'g8'), R(88, 64, 8, 26, 4, 'g8'),
        R(26, 84, 68, 10, 5, 'g6'), R(26, 90, 68, 9, 4.5, 'g8'),
        R(57, 99, 6, 16, 2, 'ink'),
        L('M60 115L34 121M60 115L86 121M60 115L60 124', 'g8', 5),
        f'<circle cx="34" cy="123" r="4.5" style="fill:{T["ink"]}"/><circle cx="86" cy="123" r="4.5" style="fill:{T["ink"]}"/><circle cx="60" cy="126" r="4.5" style="fill:{T["ink"]}"/>',
    ]),
    # laptop, three-quarter front: green lid, sage screen with a line of copy and a sun button, oak keyboard deck
    'laptop': ''.join([
        R(25, 50, 72, 54, 6, 'g8'), R(22, 48, 72, 54, 6, 'g7'), R(28, 54, 60, 42, 3, 's2'),
        R(34, 62, 30, 4, 2, 'g6'), R(34, 70, 42, 3, 1.5, 's4'), R(34, 76, 36, 3, 1.5, 's4'), R(34, 84, 16, 6, 3, 'u5'),
        P('M16 104h88l8 14q1.5 3-2 3H10q-3.5 0-2-3Z', 'o4'),
        P('M10 121h100q3 0 3 2v1q0 3-3 3H10q-3 0-3-3v-1q0-2 3-2Z', 'o7'),
        R(50, 109, 20, 6, 2, 'o7', ' opacity=".35"'),
    ]),
    # desk lamp: green base and arm, clay joints, a sun-yellow shade with its light
    'lamp': ''.join([
        E(60, 125, 26, 5.5, 'g8'), E(60, 121, 26, 5.5, 'g7'),
        L('M60 119L42 78L76 50', 'g8', 6),
        f'<circle cx="42" cy="78" r="5" style="fill:{T["c5"]}"/><circle cx="76" cy="50" r="5" style="fill:{T["c5"]}"/>',
        P('M70 38l26 6 4 30-14 6-26-26Z', 'u5'),
        P('M86 44l10 0 4 30-14 6Z', 'u6'),
        '<ellipse cx="73" cy="67" rx="18" ry="3.6" transform="rotate(45 73 67)" style="fill:var(--sun-300)"/>',
    ]),
    # a stack of three books (clay, green, sun), spines to the front, page edges in cream
    'books': ''.join([
        R(20, 104, 80, 20, 3, 'c6'), R(88, 106, 9, 16, 2, 'cr'), R(20, 120, 80, 4, 2, 'c7'), R(30, 110, 34, 3, 1.5, 'c3'),
        R(28, 84, 70, 20, 3, 'g7'), R(86, 86, 9, 16, 2, 'cr'), R(28, 100, 70, 4, 2, 'g8'), R(38, 90, 26, 3, 1.5, 's3'),
        f'<g transform="rotate(-6 60 74)">{R(24, 64, 72, 20, 3, "u5")}{R(84, 66, 9, 16, 2, "cr")}{R(24, 80, 72, 4, 2, "u6")}{R(34, 70, 30, 3, 1.5, "u3")}</g>',
        P('M74 60l6-2v14l-3-3-3 4Z', 'c5'),
    ]),
    # a plant in a clay pot: leaves in three greens, the pot with its rim and shade
    'plant': ''.join([
        P('M60 92C46 76 30 74 24 62c14-2 30 8 36 30Z', 's4'),
        P('M60 92C74 72 92 72 98 58c-16-2-34 10-38 34Z', 'g6'),
        P('M60 92C52 66 54 40 64 22c8 20 4 46-4 70Z', 'g7'),
        P('M60 92C44 62 36 50 40 34c12 12 20 34 20 58Z', 'g6'),
        P('M60 92c10-24 20-36 34-40-4 16-18 30-34 40Z', 's4'),
        P('M60 92c-2-20 6-42 16-50 2 16-6 36-16 50Z', 'g8'),
        P('M38 96h44l-6 26q-1 4-5 4H49q-4 0-5-4Z', 'c6'),
        P('M62 96h20l-6 26q-1 4-5 4h-9Z', 'c7'),
        R(34, 90, 52, 9, 3, 'c5'),
    ]),
}

def sprite():
    return ('<svg class="obj-sprite" aria-hidden="true" focusable="false" style="position:absolute;width:0;height:0;overflow:hidden">'
            + ''.join(f'<symbol id="o-{k}" viewBox="0 0 120 140">{v}</symbol>' for k, v in OBJECTS.items()) + '</svg>')

def tag(name, role, drift=False):
    d = ' data-obj-drift' if drift else ''
    return (f'<span class="obj obj--{role}" data-obj="{name}"{d} aria-hidden="true">'
            f'<svg class="obj__svg" viewBox="0 0 120 140" focusable="false"><use href="#o-{name}"/></svg></span>')

HERO = {
    'index.html': 'chair', 'pt/index.html': 'chair',
    'private-offices/index.html': 'chair', 'pt/escritorios-privados/index.html': 'chair',
    'membership/index.html': 'laptop', 'pt/planos/index.html': 'laptop',
    'the-space/index.html': 'lamp', 'pt/o-espaco/index.html': 'lamp',
    'about/index.html': 'books', 'pt/sobre-nos/index.html': 'books',
}

PLACE = False   # 21 Nov 2026, on request: no objects on the pages for now; the client will say where (set True / add placements)

def apply(html, dest):
    if not PLACE: return html
    used = False
    def sub(pat, repl):
        nonlocal html, used
        new, n = re.subn(pat, repl, html, count=1)
        if n: html = new; used = True
    if dest in HERO:                                                   # hero: stands on the band's white rule
        sub(r'(<div class="uh__foot sf-in"[^>]*>)', r'\1' + tag(HERO[dest], 'hero', True))
    sub(r'(<header class="ftr__head">)', r'\1' + tag('laptop', 'head'))           # features: work-ready
    sub(r'(<header class="fg__head">)', r'\1' + tag('laptop', 'head'))
    sub(r'(<section class="section tm[" ])', tag('plant', 'seam', True).replace('<span class="obj', '<div class="obj-seam"><span class="obj', 1) + '</div>\n  ' + r'\1')
    sub(r'(<div class="ct__copy">)', r'\1' + tag('cup', 'cta'))                    # final call: come by for a coffee
    sub(r'(<div class="qm__copy">)', r'\1' + tag('books', 'cta'))                  # "your next chapter starts here"
    if used:
        html = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + sprite(), html, count=1)
    return html
