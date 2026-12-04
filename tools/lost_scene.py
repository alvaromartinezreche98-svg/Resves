"""v591 drawings for the 404 and the privacy page, in the Features room's language (ink line, the office's colours,
small loops): fz_scene classes (.fh__scene .sc-ink / .sc-fill-*), so they share its CSS.

scene_404(): "4 ◠ 4" — the 0 is the arched street window; a signpost (two "?" boards) left, a hopping map pin
    with a "?" bubble right; v605 spaced so nothing touches (phones: no signpost).
scene_privacy(): a document with ruled lines and a tick, a clay padlock in front of it, two small sparks.
Both are decorative (aria-hidden); the page text carries the meaning."""
from fz_scene import window


def _win(x, y, s):
    w, h, m = window()
    return f'<g transform="translate({x} {y}) scale({s})"><g class="lost-win">{m}</g></g>'


def _sign():
    """a signpost whose two boards point opposite ways — a wrong turn"""
    return ('<g class="lost-sign"><line class="sc-ink" x1="0" y1="0" x2="0" y2="-150" stroke-width="4"/>'
            '<g class="lost-board lost-board--a"><path class="sc-fill-clay sc-ink" d="M-2 -146 h-62 l-14 14 l14 14 h62 Z"/>'
            '<text class="lost-q lost-q--w" x="-36" y="-125" text-anchor="middle">?</text></g>'
            '<g class="lost-board lost-board--b"><path class="sc-fill-sage sc-ink" d="M2 -110 h44 l14 14 l-14 14 h-44 Z"/>'
            '<text class="lost-q lost-q--ink" x="26" y="-89" text-anchor="middle">?</text></g>'
            '<path class="sc-fill-pine sc-ink sc-thin" d="M-14 0 h28 l-4 -8 h-20 Z"/></g>')


def _scene(compact):
    """v605 airier: the 4s step out from the window, the extra pot is gone (the window has its own plant),
    the signpost and the pin each get clear ground beside their 4"""
    four = lambda x: f'<text class="lost-4" x="{x}" y="300" text-anchor="middle">4</text>'
    px = 870 if compact else 888
    vb = '80 50 860 290' if compact else '-92 40 1060 300'
    side = '' if compact else f'<g transform="translate(2 312)">{_sign()}</g>'
    return (f'<svg class="fh__scene fh__scene--room lost lost--{"s" if compact else "l"}" viewBox="{vb}" aria-hidden="true" focusable="false"><g>'
            f'<line class="sc-ink" x1="{88 if compact else -82}" y1="312" x2="{930 if compact else 955}" y2="312"/>'
            + four(185) + _win(450, 310, 1.55) + four(715) +
            f'<g transform="translate({px} 312)"><ellipse class="fz-pinshadow sc-shadow" cx="0" cy="2" rx="13" ry="4"/>'
            '<g class="fz-pin"><path class="sc-fill-clay sc-ink" d="M0 -4 C-18 -30 -26 -44 -26 -60 a26 26 0 0 1 52 0 C26 -44 18 -30 0 -4 Z"/>'
            '<circle class="sc-fill-paper sc-ink sc-thin" cx="0" cy="-60" r="9"/></g>'
            '<g class="fz-bubble"><path class="sc-fill-paper sc-ink sc-thin" d="M14 -128 h34 a8 8 0 0 1 8 8 v18 a8 8 0 0 1 -8 8 h-20 l-8 8 v-8 h-6 a8 8 0 0 1 -8 -8 v-18 a8 8 0 0 1 8 -8 Z"/>'
            '<text class="lost-q" x="31" y="-104" text-anchor="middle">?</text></g></g>'
            + side + '</g></svg>')


def scene_404():
    return _scene(False) + _scene(True)


def scene_privacy():
    lines = ''.join(f'<line class="sc-ink sc-thin" x1="{x1}" y1="{y}" x2="{x2}" y2="{y}"/>' for x1, x2, y in
                    ((112, 232, 96), (112, 252, 120), (112, 212, 144), (112, 246, 168), (112, 190, 192)))
    return ('<svg class="fh__scene fh__scene--room lost lost--priv" viewBox="0 0 360 320" aria-hidden="true" focusable="false">'
            '<g><ellipse class="sc-shadow" cx="190" cy="298" rx="120" ry="10"/>'
            '<g class="lost-doc"><rect class="sc-fill-paper sc-ink" x="88" y="48" width="190" height="236" rx="12"/>'
            '<rect class="sc-fill-sage sc-ink sc-thin" x="112" y="66" width="70" height="14" rx="7"/>' + lines +
            '<path class="sc-ink" fill="none" d="M212 214 l12 12 l22 -26"/></g>'
            '<g class="lost-lock"><path class="sc-ink" fill="none" stroke-width="10" d="M70 190 v-26 a30 30 0 0 1 60 0 v26"/>'
            '<rect class="sc-fill-clay sc-ink" x="52" y="186" width="96" height="84" rx="14"/>'
            '<circle class="sc-fill-paper sc-ink sc-thin" cx="100" cy="222" r="10"/><rect class="sc-fill-ink" x="97" y="228" width="6" height="18" rx="3"/></g>'
            '<g class="fz-spark"><path class="sc-fill-sun sc-ink sc-thin" d="M300 56 l6 14 l14 6 l-14 6 l-6 14 l-6 -14 l-14 -6 l14 -6 Z"/></g>'
            '<g class="fz-spark fz-spark--2"><path class="sc-fill-sun sc-ink sc-thin" d="M44 92 l4 9 l9 4 l-9 4 l-4 9 l-4 -9 l-9 -4 l9 -4 Z"/></g>'
            '</g></svg>')


def scene_blog():
    """v622 the blog: an open journal (a photo on the left page, ruled lines on the right), a coffee cup with steam
    and a pencil in front, two sparks — same ink language and pop-in classes as the privacy drawing"""
    lines = ''.join(f'<line class="sc-ink sc-thin" x1="{x1}" y1="{y}" x2="{x2}" y2="{y}"/>' for x1, x2, y in
                    ((212, 300, 92), (212, 316, 114), (212, 292, 136), (212, 310, 158), (212, 280, 180)))
    return ('<svg class="fh__scene fh__scene--room lost lost--blog" viewBox="0 0 400 320" aria-hidden="true" focusable="false">'
            '<g><ellipse class="sc-shadow" cx="200" cy="292" rx="170" ry="11"/>'
            '<g class="lost-doc">'
            '<path class="sc-fill-paper sc-ink" d="M40 62 q80 -18 160 6 v214 q-80 -22 -160 -6 Z"/>'
            '<path class="sc-fill-paper sc-ink" d="M200 68 q80 -24 160 -6 v214 q-80 -16 -160 6 Z"/>'
            '<rect class="sc-fill-sage sc-ink sc-thin" x="62" y="80" width="116" height="82" rx="8"/>'
            '<path class="sc-fill-pine sc-ink sc-thin" d="M66 158 l30 -34 l22 22 l16 -14 l40 26 Z"/>'
            '<circle class="sc-fill-sun sc-ink sc-thin" cx="150" cy="100" r="9"/>'
            '<line class="sc-ink sc-thin" x1="62" y1="186" x2="170" y2="186"/><line class="sc-ink sc-thin" x1="62" y1="206" x2="150" y2="206"/>'
            '<rect class="sc-fill-clay sc-ink sc-thin" x="212" y="196" width="64" height="16" rx="8"/>' + lines + '</g>'
            '<g class="lost-lock"><path class="sc-fill-clay sc-ink" d="M292 226 h64 l-6 54 a8 8 0 0 1 -8 7 h-36 a8 8 0 0 1 -8 -7 Z"/>'
            '<path class="sc-ink" fill="none" stroke-width="5" d="M354 238 a14 14 0 0 1 0 28 h-6"/></g>'
            '<g class="fz-steam"><path class="sc-ink sc-thin" fill="none" d="M312 214 q-8 -10 0 -20 q8 -10 0 -20"/>'
            '<path class="sc-ink sc-thin" fill="none" d="M334 214 q-8 -10 0 -20 q8 -10 0 -20"/></g>'
            '<g class="fz-sway"><path class="sc-fill-sun sc-ink" d="M70 274 l140 -26 l4 14 l-140 26 Z"/><path class="sc-fill-ink" d="M214 248 l16 4 l-12 10 Z"/></g>'
            '<g class="fz-spark"><path class="sc-fill-sun sc-ink sc-thin" d="M362 28 l6 14 l14 6 l-14 6 l-6 14 l-6 -14 l-14 -6 l14 -6 Z"/></g>'
            '<g class="fz-spark fz-spark--2"><path class="sc-fill-sun sc-ink sc-thin" d="M20 40 l4 9 l9 4 l-9 4 l-4 9 l-4 -9 l-9 -4 l9 -4 Z"/></g>'
            '</g></svg>')
