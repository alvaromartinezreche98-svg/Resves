"""v415 Features hero scene, drawn from the office itself (photos + videos): the yellow ceiling duct under the
skylight, the "foi por um triz" neon, the white wall with hanging pothos and small framed prints, the pine reception
counter, the round table with yellow shell chairs, the grey sofa with yellow cushions on the striped rug, a tall
plant, and the pendant lamp that hangs from the "Free coffee & tea" sticker. Every group carries its own --sd so the
room builds in order: ceiling → wall → floor → furniture → what is on the counter → the lamp."""
import math


def _vine(x, length, sd, k):
    pts = []
    for i in range(int(length // 9)):
        y = 146 + i * 9
        dx = (5 if i % 2 else -5) + math.sin(i * 0.9) * 2
        rot = 35 if i % 2 else -35
        pts.append(f'<ellipse class="sc-fill-leaf sc-ink sc-thin" cx="{x + dx:.1f}" cy="{y:.1f}" rx="6" ry="3.6" transform="rotate({rot} {x + dx:.1f} {y:.1f})"/>')
    short = []
    for i in range(int(length * 0.55 // 9)):
        y = 150 + i * 9
        dx = 12 + (4 if i % 2 else -3)
        short.append(f'<ellipse class="sc-fill-sage sc-ink sc-thin" cx="{x + dx:.1f}" cy="{y:.1f}" rx="5.5" ry="3.3" transform="rotate({30 if i % 2 else -30} {x + dx:.1f} {y:.1f})"/>')
    return (f'<g class="sc-vine" style="--sd:{sd}s;--vk:{k}"><g class="sc-vsway">'
            f'<path class="sc-ink sc-thin" fill="none" d="M{x} 144 C{x - 6} {144 + length * 0.4}, {x + 6} {144 + length * 0.7}, {x} {144 + length}"/>'
            + ''.join(pts) + ''.join(short) +
            f'<path class="sc-fill-paper sc-ink" d="M{x - 12} 128 H{x + 12} L{x + 9} 146 H{x - 9} Z"/></g></g>')


def _frame(x, y, cls, sd, tilt=0):
    return (f'<g class="sc-frame" style="--sd:{sd}s"><g transform="rotate({tilt} {x + 14} {y + 14})"><rect class="sc-fill-paper sc-ink" x="{x}" y="{y}" width="32" height="32" rx="1.5"/>'
            f'<rect class="{cls}" x="{x + 8}" y="{y + 8}" width="16" height="16"/></g></g>')


def _eames(cx, flip, sd):
    s = -1 if flip else 1
    X = lambda v: cx + s * v
    shell = (f'M{X(-26)} 268 Q{X(-30)} 300 {X(-20)} 328 L{X(28)} 328 Q{X(33)} 336 {X(24)} 340 L{X(-22)} 340 '
             f'Q{X(-40)} 334 {X(-40)} 300 Q{X(-40)} 274 {X(-26)} 268 Z')
    legs = (f'<line class="sc-ink sc-wood-leg" x1="{X(-14)}" y1="340" x2="{X(-26)}" y2="418"/><line class="sc-ink sc-wood-leg" x1="{X(16)}" y1="340" x2="{X(28)}" y2="418"/>'
            f'<line class="sc-ink sc-thin" x1="{X(-22)}" y1="392" x2="{X(24)}" y2="368"/><line class="sc-ink sc-thin" x1="{X(-18)}" y1="366" x2="{X(26)}" y2="394"/>')
    return f'<g class="sc-eames" style="--sd:{sd}s">{legs}<path class="sc-fill-sun sc-ink" d="{shell}"/></g>'


def scene():
    rug = ''.join(f'<ellipse class="sc-rugline" cx="600" cy="420" rx="{r}" ry="{r * 0.11:.1f}" fill="none"/>' for r in (96, 74, 52))
    grain = ''.join(f'<path class="sc-grain" fill="none" d="M{x} 292 C{x + 8} 330, {x - 8} 370, {x + 4} 414"/>' for x in (-20, 18, 56, 94, 132))
    vines = (_vine(236, 96, 0.55, 0) + _frame(266, 150, 'sc-fill-clay', 0.62, -2) + _vine(320, 118, 0.66, 1)
             + _frame(350, 140, 'sc-fill-primary', 0.72, 2) + _vine(404, 86, 0.78, 2) + _frame(434, 152, 'sc-fill-sun', 0.84, -1)
             + _vine(488, 58, 0.9, 3) + _frame(518, 144, 'sc-fill-sage', 0.96, 3))
    return f'''<svg class="fh__scene fh__scene--room" viewBox="-70 0 780 440" role="img" aria-labelledby="fh-art-{{lang}}"><title id="fh-art-{{lang}}">{{art}}</title>
  <path class="sc-wall" style="--sd:0.4s" d="M196 420 V196 A194 152 0 0 1 584 196 V420 Z"/>
  <g class="sc-sky" style="--sd:0.3s"><rect class="sc-fill-sky" x="190" y="46" width="420" height="22" rx="2"/><line class="sc-ink sc-thin" x1="295" y1="46" x2="295" y2="68"/><line class="sc-ink sc-thin" x1="400" y1="46" x2="400" y2="68"/><line class="sc-ink sc-thin" x1="505" y1="46" x2="505" y2="68"/></g>
  <g class="sc-duct" style="--sd:0.15s"><line class="sc-ink sc-thin" x1="20" y1="0" x2="20" y2="14"/><line class="sc-ink sc-thin" x1="270" y1="0" x2="270" y2="14"/><line class="sc-ink sc-thin" x1="520" y1="0" x2="520" y2="14"/>
    <rect pathLength="1" class="sc-dr sc-fill-sun sc-ink" x="-70" y="14" width="790" height="20" rx="10"/><line class="sc-ink sc-thin" x1="110" y1="14" x2="110" y2="34"/><line class="sc-ink sc-thin" x1="380" y1="14" x2="380" y2="34"/><line class="sc-ink sc-thin" x1="640" y1="14" x2="640" y2="34"/></g>
  <g class="sc-neonwrap" style="--sd:1.05s"><text class="sc-neon" x="-42" y="118">foi por um triz</text></g>
  {vines}
  <line pathLength="1" class="sc-dr sc-ink sc-floor" style="--sd:0.45s" x1="-64" y1="420" x2="704" y2="420"/>
  <g class="sc-shadows" style="--sd:0.6s"><ellipse class="sc-shadow" cx="62" cy="421" rx="116" ry="5"/><ellipse class="sc-shadow" cx="310" cy="421" rx="70" ry="5"/><ellipse class="sc-shadow" cx="480" cy="421" rx="26" ry="4"/></g>
  <g class="sc-rug" style="--sd:0.7s"><ellipse class="sc-fill-rug" cx="600" cy="420" rx="118" ry="13"/>{rug}</g>
  <g class="sc-desk" style="--sd:0.8s"><rect class="sc-fill-pine sc-ink" x="-44" y="286" width="214" height="134"/>{grain}<rect pathLength="1" class="sc-dr sc-fill-wood sc-ink" x="-54" y="272" width="234" height="15" rx="3"/></g>
  <g class="sc-table" style="--sd:0.95s"><line class="sc-ink" x1="310" y1="338" x2="310" y2="414"/><path class="sc-ink" fill="none" d="M282 419 L310 412 L338 419"/><rect class="sc-fill-wood sc-ink" x="252" y="328" width="116" height="10" rx="5"/></g>
  {_eames(232, False, 1.02)}{_eames(388, True, 1.1)}
  <g class="sc-sofa" style="--sd:1.15s"><line class="sc-ink sc-wood-leg" x1="526" y1="394" x2="522" y2="414"/><line class="sc-ink sc-wood-leg" x1="676" y1="394" x2="680" y2="414"/>
    <rect class="sc-fill-grey sc-ink" x="528" y="308" width="146" height="52" rx="12"/><rect class="sc-fill-grey sc-ink" x="520" y="352" width="162" height="42" rx="9"/>
    <rect class="sc-fill-grey sc-ink" x="506" y="334" width="24" height="60" rx="10"/><rect class="sc-fill-grey sc-ink" x="672" y="334" width="24" height="60" rx="10"/>
    <g transform="rotate(-9 565 337)"><rect class="sc-pillow sc-fill-sun sc-ink" x="544" y="320" width="42" height="34" rx="9"/></g><g transform="rotate(8 639 337)"><rect class="sc-pillow sc-pillow--2 sc-fill-sun sc-ink" x="618" y="320" width="42" height="34" rx="9"/></g></g>
  <g class="sc-tree" style="--sd:1.22s"><path class="sc-ink" fill="none" d="M478 372 C476 330, 486 300, 480 250 M480 300 C470 290, 462 280, 458 262 M482 318 C494 304, 502 290, 506 272"/>
    <g class="sc-crown"><ellipse class="sc-fill-leaf sc-ink sc-thin" cx="480" cy="244" rx="18" ry="10" transform="rotate(-20 480 244)"/><ellipse class="sc-fill-sage sc-ink sc-thin" cx="456" cy="258" rx="15" ry="8" transform="rotate(25 456 258)"/>
    <ellipse class="sc-fill-leaf sc-ink sc-thin" cx="506" cy="266" rx="15" ry="8" transform="rotate(-30 506 266)"/><ellipse class="sc-fill-sage sc-ink sc-thin" cx="494" cy="232" rx="13" ry="7" transform="rotate(30 494 232)"/>
    <ellipse class="sc-fill-sage sc-ink sc-thin" cx="466" cy="232" rx="12" ry="7" transform="rotate(-35 466 232)"/></g>
    <path class="sc-fill-paper sc-ink" d="M460 372 H500 L496 418 H464 Z"/></g>
  <g class="sc-snake" style="--sd:1.32s"><path class="sc-fill-leaf sc-ink sc-thin sc-leaf sc-leaf--1" d="M-36 272 C-40 250, -38 232, -32 214 C-26 236, -28 254, -30 272 Z"/>
    <path class="sc-fill-sage sc-ink sc-thin sc-leaf sc-leaf--2" d="M-28 272 C-24 252, -18 240, -10 228 C-10 248, -16 262, -22 272 Z"/>
    <path class="sc-fill-leaf sc-ink sc-thin sc-leaf sc-leaf--3" d="M-40 272 C-50 256, -54 244, -56 232 C-46 244, -40 258, -36 272 Z"/></g>
  <g class="sc-laptop" style="--sd:1.4s"><rect pathLength="1" class="sc-dr sc-fill-paper sc-ink" x="30" y="206" width="96" height="62" rx="6"/>
    <rect class="sc-code sc-code--1 sc-fill-clay" x="42" y="218" width="44" height="6" rx="3"/><rect class="sc-code sc-code--2 sc-fill-sage" x="50" y="231" width="62" height="6" rx="3"/>
    <rect class="sc-code sc-code--3 sc-fill-sun" x="50" y="244" width="34" height="6" rx="3"/><rect class="sc-cursor sc-fill-ink" x="90" y="243" width="3" height="9"/>
    <path class="sc-fill-paper sc-ink" d="M18 274 L138 274 L130 268 L26 268 Z"/></g>
  <g class="sc-mug" style="--sd:1.5s"><path class="sc-steam sc-steam--1 sc-ink" fill="none" d="M150 240 c-6 -7 6 -12 0 -19 s6 -12 0 -19"/><path class="sc-steam sc-steam--2 sc-ink" fill="none" d="M160 238 c-6 -7 6 -12 0 -19 s6 -12 0 -19"/>
    <path pathLength="1" class="sc-dr sc-fill-clay sc-ink" d="M142 246 H170 V266 a6 6 0 0 1 -6 6 H148 a6 6 0 0 1 -6 -6 Z"/><path class="sc-ink" fill="none" d="M170 251 h4 a7 7 0 0 1 0 14 h-4"/></g>
  <g class="sc-hang" style="--sd:1.7s"><g class="sc-swing"><line class="sc-ink" x1="622" y1="0" x2="622" y2="196"/><circle class="sc-glow sc-fill-sun" cx="622" cy="226" r="16"/>
    <path pathLength="1" class="sc-dr sc-fill-sun sc-ink" d="M596 222 L648 222 L636 196 L608 196 Z"/></g></g>
</svg>'''
