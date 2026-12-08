"""v512 Features 'every feature, out of the room' — drawn in the Features hero's own language (tools/features_scene.py):
front view, ink outlines, the office's colours (pine counter, yellow duct and shell chairs, the 'foi por um triz' neon,
hanging pothos, sage and clay). The room is a corner of Resvés; six of its pieces are features and fly out of it on
scroll. Every feature object is drawn once (local coordinates: centred on x = 0, standing on y = 0) and used both in
the room and as its own small <svg>. Small loops keep them alive: steam, typing, swaying leaves, a ticking clock,
a wagging tail, a bobbing pin, a printing page, chat dots."""
from features_scene import _vine, _frame, _eames

# ---- the objects: (width, height, markup) — local coordinates, floor at y = 0 -------------------------------------
def laptop():
    return 132, 98, ('<g class="sc-laptop">'
        '<path class="fz-wifi sc-ink sc-thin" fill="none" d="M-16 -86 a22 22 0 0 1 32 0"/><path class="fz-wifi fz-wifi--2 sc-ink sc-thin" fill="none" d="M-26 -94 a36 36 0 0 1 52 0"/>'
        '<rect class="sc-fill-paper sc-ink" x="-48" y="-72" width="96" height="62" rx="6"/>'
        '<rect class="sc-code sc-code--1 sc-fill-clay" x="-36" y="-60" width="44" height="6" rx="3"/><rect class="sc-code sc-code--2 sc-fill-sage" x="-28" y="-47" width="62" height="6" rx="3"/>'
        '<rect class="sc-code sc-code--3 sc-fill-sun" x="-28" y="-34" width="34" height="6" rx="3"/><rect class="sc-cursor sc-fill-ink" x="12" y="-35" width="3" height="9"/>'
        '<path class="sc-fill-paper sc-ink" d="M-60 0 L60 0 L52 -6 L-52 -6 Z"/></g>')

def chair():
    return 84, 152, f'<g transform="translate(0 -418)">{_eames(0, False, 0)}</g>'

def chair_b():
    return 84, 152, f'<g transform="translate(0 -418)">{_eames(0, True, 0)}</g>'

def lockers():
    doors = ''.join(f'<rect class="sc-fill-sage sc-ink" x="{x}" y="-164" width="30" height="158" rx="3"/>'
                    f'<rect class="sc-fill-paper sc-ink sc-thin" x="{x + 9}" y="-150" width="12" height="7" rx="1.5"/>'
                    f'<line class="sc-ink" x1="{x + 23}" y1="-92" x2="{x + 23}" y2="-78"/>' for x in (-48, -15, 18))
    return 112, 196, (f'<rect class="sc-fill-pine sc-ink" x="-54" y="-170" width="108" height="170" rx="4"/>{doors}'
        '<g class="sc-crown"><path class="sc-fill-clay sc-ink" d="M-34 -170 h22 l-3 -16 h-16 Z"/>'
        '<path class="sc-fill-leaf sc-ink sc-thin" d="M-23 -186 C-30 -200 -26 -210 -18 -214 C-18 -204 -20 -194 -23 -186 Z"/>'
        '<path class="sc-fill-sage sc-ink sc-thin" d="M-23 -186 C-14 -196 -6 -198 2 -196 C-6 -190 -14 -186 -23 -186 Z"/></g>'
        '<line class="fz-key sc-ink sc-thin" x1="40" y1="-78" x2="40" y2="-66"/><circle class="fz-key sc-fill-sun sc-ink sc-thin" cx="40" cy="-62" r="4"/>')

def table():
    return 176, 168, ('<g class="fz-bubble"><path class="sc-fill-paper sc-ink" d="M-44 -168 h64 a10 10 0 0 1 10 10 v20 a10 10 0 0 1 -10 10 h-46 l-12 10 v-10 h-6 a10 10 0 0 1 -10 -10 v-20 a10 10 0 0 1 10 -10 Z"/>'
        '<circle class="fz-dot sc-fill-clay" cx="-26" cy="-143" r="4"/><circle class="fz-dot fz-dot--2 sc-fill-sun" cx="-12" cy="-143" r="4"/><circle class="fz-dot fz-dot--3 sc-fill-sage" cx="2" cy="-143" r="4"/></g>'
        '<line class="sc-ink" x1="-62" y1="-96" x2="-66" y2="0"/><line class="sc-ink" x1="62" y1="-96" x2="66" y2="0"/>'
        '<rect class="sc-fill-wood sc-ink" x="-84" y="-108" width="168" height="14" rx="6"/>'
        '<rect class="sc-fill-paper sc-ink sc-thin" x="-50" y="-118" width="34" height="10" rx="2"/><path class="sc-fill-clay sc-ink sc-thin" d="M26 -122 h18 v12 a4 4 0 0 1 -4 4 h-10 a4 4 0 0 1 -4 -4 Z"/>')

def printer():
    return 110, 150, ('<rect class="sc-fill-pine sc-ink" x="-48" y="-74" width="96" height="74" rx="4"/><line class="sc-ink sc-thin" x1="-48" y1="-38" x2="48" y2="-38"/>'
        '<circle class="sc-fill-ink" cx="0" cy="-56" r="3"/><circle class="sc-fill-ink" cx="0" cy="-20" r="3"/>'
        '<g class="fz-page"><rect class="sc-fill-paper sc-ink sc-thin" x="-24" y="-142" width="48" height="40" rx="2"/><line class="sc-ink sc-thin" x1="-16" y1="-130" x2="12" y2="-130"/><line class="sc-ink sc-thin" x1="-16" y1="-120" x2="6" y2="-120"/></g>'
        '<rect class="sc-fill-grey sc-ink" x="-46" y="-112" width="92" height="38" rx="8"/><rect class="sc-fill-paper sc-ink sc-thin" x="-30" y="-104" width="60" height="6" rx="3"/>'
        '<circle class="fz-led sc-fill-sun" cx="32" cy="-86" r="4"/>')

def coffee():
    return 104, 132, ('<rect class="sc-fill-grey sc-ink" x="-50" y="-112" width="62" height="112" rx="10"/><rect class="sc-fill-ink" x="-40" y="-100" width="42" height="18" rx="4"/>'
        '<circle class="fz-led sc-fill-sun" cx="-30" cy="-91" r="3.5"/><rect class="sc-fill-clay sc-ink" x="-30" y="-74" width="22" height="12" rx="3"/>'
        '<rect class="sc-fill-ink" x="-44" y="-12" width="50" height="6" rx="3"/>'
        '<path class="sc-steam sc-steam--1 sc-ink" fill="none" d="M26 -48 c-6 -7 6 -12 0 -19 s6 -12 0 -19"/><path class="sc-steam sc-steam--2 sc-ink" fill="none" d="M36 -46 c-6 -7 6 -12 0 -19 s6 -12 0 -19"/>'
        '<path class="sc-fill-clay sc-ink" d="M18 -40 H46 V-6 a6 6 0 0 1 -6 6 H24 a6 6 0 0 1 -6 -6 Z"/><path class="sc-ink" fill="none" d="M46 -32 h4 a7 7 0 0 1 0 14 h-4"/>')

def booth():
    return 112, 210, ('<rect class="sc-fill-sage sc-ink" x="-52" y="-204" width="104" height="204" rx="16"/><rect class="sc-fill-sun sc-ink" x="-36" y="-204" width="72" height="14" rx="4"/>'
        '<rect class="sc-fill-sky sc-ink" x="-34" y="-176" width="68" height="160" rx="10"/>'
        '<circle class="sc-fill-paper sc-ink sc-thin" cx="0" cy="-118" r="13"/><path class="sc-fill-clay sc-ink sc-thin" d="M-22 -16 V-80 a22 22 0 0 1 44 0 V-16 Z"/>'
        '<path class="fz-call sc-ink sc-thin" fill="none" d="M18 -126 a10 10 0 0 1 0 14"/><path class="fz-call fz-call--2 sc-ink sc-thin" fill="none" d="M24 -132 a18 18 0 0 1 0 26"/>'
        '<line class="sc-ink" x1="24" y1="-92" x2="24" y2="-76"/>')

def sofa():
    return 196, 112, ('<line class="sc-ink sc-wood-leg" x1="-74" y1="-20" x2="-78" y2="0"/><line class="sc-ink sc-wood-leg" x1="76" y1="-20" x2="80" y2="0"/>'
        '<rect class="sc-fill-grey sc-ink" x="-72" y="-106" width="146" height="52" rx="12"/><rect class="sc-fill-grey sc-ink" x="-80" y="-62" width="162" height="42" rx="9"/>'
        '<rect class="sc-fill-grey sc-ink" x="-94" y="-80" width="24" height="60" rx="10"/><rect class="sc-fill-grey sc-ink" x="72" y="-80" width="24" height="60" rx="10"/>'
        '<g transform="rotate(-9 -35 -77)"><rect class="sc-pillow sc-fill-sun sc-ink" x="-56" y="-94" width="42" height="34" rx="9"/></g>'
        '<g transform="rotate(8 39 -77)"><rect class="sc-pillow sc-pillow--2 sc-fill-clay sc-ink" x="18" y="-94" width="42" height="34" rx="9"/></g>')

def terrace():
    return 178, 196, ('<line class="sc-ink" x1="-20" y1="-156" x2="-20" y2="0"/><path class="sc-ink" fill="none" d="M-40 0 L-20 -8 L0 0"/>'
        '<g class="fz-parasol"><path class="sc-fill-sun sc-ink" d="M-90 -150 Q-20 -210 50 -150 Z"/><path class="sc-fill-clay sc-ink sc-thin" d="M-43 -150 Q-20 -200 3 -150 Z"/></g>'
        '<line class="sc-ink" x1="18" y1="-62" x2="18" y2="0"/><rect class="sc-fill-wood sc-ink" x="-8" y="-70" width="52" height="10" rx="5"/>'
        '<path class="sc-fill-clay sc-ink" d="M10 -70 h12 v-8 h-12 Z"/>'
        '<path class="sc-fill-clay sc-ink" d="M56 -40 h30 l-4 40 h-22 Z"/>'
        '<g class="sc-crown"><path class="sc-fill-leaf sc-ink sc-thin" d="M70 -40 C60 -64 62 -82 70 -96 C78 -80 78 -62 72 -40 Z"/>'
        '<path class="sc-fill-sage sc-ink sc-thin" d="M72 -40 C82 -58 92 -66 100 -70 C96 -56 86 -46 74 -40 Z"/></g>')

def mat():
    return 170, 104, ('<rect class="sc-fill-sage sc-ink" x="-80" y="-14" width="132" height="14" rx="4"/><circle class="sc-fill-sage sc-ink" cx="56" cy="-17" r="17"/><circle class="sc-fill-paper sc-ink sc-thin" cx="56" cy="-17" r="7"/>'
        '<g class="sc-breath"><circle class="sc-fill-sun sc-ink sc-thin" cx="-30" cy="-58" r="11"/>'
        '<path class="sc-fill-clay sc-ink" d="M-52 -16 C-52 -36 -44 -46 -30 -46 C-16 -46 -8 -36 -8 -16 Z"/>'
        '<path class="sc-ink" fill="none" d="M-50 -26 C-62 -22 -66 -16 -60 -14 M-10 -26 C2 -22 6 -16 0 -14"/></g>'
        '<path class="fz-zen sc-ink sc-thin" fill="none" d="M-62 -78 q4 -6 8 0 M-6 -82 q4 -6 8 0"/>')

def art():
    return 132, 178, ('<line class="sc-ink sc-wood-leg" x1="-30" y1="-120" x2="-50" y2="0"/><line class="sc-ink sc-wood-leg" x1="30" y1="-120" x2="50" y2="0"/><line class="sc-ink sc-wood-leg" x1="0" y1="-140" x2="0" y2="-6"/>'
        '<g class="fz-sway"><rect class="sc-fill-paper sc-ink" x="-56" y="-172" width="112" height="92" rx="3"/><rect class="sc-fill-sky" x="-46" y="-162" width="92" height="72"/>'
        '<circle class="fz-sun sc-fill-sun sc-ink sc-thin" cx="20" cy="-140" r="12"/><path class="sc-fill-leaf sc-ink sc-thin" d="M-46 -90 L-18 -126 L4 -100 L20 -116 L46 -90 Z"/>'
        '<rect class="sc-fill-paper sc-ink" x="-56" y="-172" width="112" height="92" rx="3" fill-opacity="0"/></g>'
        '<rect class="sc-fill-wood sc-ink" x="-44" y="-82" width="88" height="8" rx="3"/>')

def mail():
    return 140, 142, ('<rect class="sc-fill-wood sc-ink" x="-64" y="-56" width="72" height="56" rx="4"/><line class="sc-ink sc-thin" x1="-28" y1="-56" x2="-28" y2="0"/>'
        '<rect class="sc-fill-pine sc-ink" x="-54" y="-98" width="52" height="42" rx="4"/><line class="sc-ink sc-thin" x1="-28" y1="-98" x2="-28" y2="-56"/>'
        '<line class="sc-ink" x1="40" y1="-60" x2="40" y2="0"/><path class="sc-fill-clay sc-ink" d="M14 -60 V-106 a26 26 0 0 1 52 0 V-60 Z"/>'
        '<g class="fz-env"><rect class="sc-fill-paper sc-ink sc-thin" x="24" y="-128" width="34" height="24" rx="2"/><path class="sc-ink sc-thin" fill="none" d="M24 -128 L41 -114 L58 -128"/></g>'
        '<g class="fz-flag"><line class="sc-ink" x1="66" y1="-84" x2="66" y2="-122"/><rect class="sc-fill-sun sc-ink sc-thin" x="66" y="-122" width="14" height="10"/></g>')

def pin():
    return 150, 150, ('<path class="sc-fill-paper sc-ink" d="M-70 -14 L-40 -40 L70 -40 L40 -14 Z"/><path class="sc-ink sc-thin" fill="none" d="M-52 -24 L48 -32 M-6 -40 L-22 -14 M24 -40 L14 -14"/>'
        '<path class="sc-fill-sage sc-ink sc-thin" d="M-46 -34 h18 l-6 8 h-18 Z"/>'
        '<ellipse class="fz-pinshadow sc-shadow" cx="4" cy="-26" rx="12" ry="4"/>'
        '<g class="fz-pin"><path class="sc-fill-clay sc-ink" d="M4 -30 C-14 -56 -22 -70 -22 -86 a26 26 0 0 1 52 0 C30 -70 22 -56 4 -30 Z"/><circle class="sc-fill-paper sc-ink sc-thin" cx="4" cy="-86" r="9"/></g>')

def clock():
    ticks = ''.join(f'<line class="sc-ink sc-thin" x1="0" y1="-128" x2="0" y2="-122" transform="rotate({a} 0 -88)"/>' for a in range(0, 360, 30))
    return 104, 108, ('<g transform="translate(0 36)"><line class="sc-ink" x1="0" y1="-140" x2="0" y2="-130"/><circle class="sc-fill-paper sc-ink" cx="0" cy="-88" r="46"/><circle class="sc-fill-sun" cx="0" cy="-88" r="40" opacity="0.25"/>'
        + ticks +
        '<line class="sc-hand sc-hand--h sc-ink" x1="0" y1="-88" x2="0" y2="-112"/><line class="sc-hand sc-hand--m sc-ink sc-thin" x1="0" y1="-88" x2="30" y2="-88"/>'
        '<circle class="sc-fill-clay sc-ink sc-thin" cx="0" cy="-88" r="4"/></g>')   # v617: no "24/7" under it (the item title says it)

def bed():
    return 170, 96, ('<path class="sc-fill-clay sc-ink" d="M-80 0 Q-84 -34 -60 -36 H60 Q84 -34 80 0 Z"/><path class="sc-fill-sun sc-ink sc-thin" d="M-62 -10 Q-62 -26 -46 -26 H46 Q62 -26 62 -10 Z"/>'
        '<path class="sc-tail sc-ink" fill="none" d="M42 -34 q16 -8 18 -24"/>'
        '<g class="sc-breath"><path class="sc-fill-wood sc-ink" d="M-44 -22 Q-46 -56 -6 -56 Q38 -56 40 -26 Z"/>'
        '<circle class="sc-fill-wood sc-ink" cx="-40" cy="-52" r="16"/><path class="sc-fill-pine sc-ink sc-thin" d="M-52 -64 q-8 14 0 22 q6 -10 0 -22 Z"/>'
        '<path class="sc-ink sc-thin" fill="none" d="M-46 -52 q3 3 6 0"/><circle class="sc-fill-ink" cx="-54" cy="-48" r="2.5"/></g>'
        '<text class="sc-z sc-z--1" x="-20" y="-70">z</text><text class="sc-z sc-z--2" x="-8" y="-82">z</text>')

def cleaning():
    return 140, 136, ('<path class="sc-fill-sage sc-ink" d="M-64 -60 H-6 L-12 0 H-58 Z"/><path class="sc-ink" fill="none" d="M-60 -60 Q-35 -96 -10 -60"/>'
        '<ellipse class="sc-fill-sky sc-ink sc-thin" cx="-35" cy="-60" rx="29" ry="6"/>'
        '<path class="sc-fill-sun sc-ink" d="M14 0 V-70 a10 10 0 0 1 10 -10 h16 a10 10 0 0 1 10 10 V0 Z"/>'
        '<path class="sc-fill-clay sc-ink" d="M22 -80 V-100 h22 l12 8 v6 h-14 v6 Z"/><line class="sc-ink" x1="56" y1="-92" x2="62" y2="-92"/>'
        '<rect class="sc-fill-paper sc-ink sc-thin" x="20" y="-52" width="24" height="20" rx="3"/>'
        '<g class="fz-sparks"><path class="fz-spark sc-ink sc-thin" fill="none" d="M76 -112 v12 m-6 -6 h12"/><path class="fz-spark fz-spark--2 sc-ink sc-thin" fill="none" d="M62 -128 v8 m-4 -4 h8"/>'
        '<circle class="fz-bub sc-fill-paper sc-ink sc-thin" cx="-44" cy="-80" r="6"/><circle class="fz-bub fz-bub--2 sc-fill-paper sc-ink sc-thin" cx="-26" cy="-90" r="4"/></g>')

def desk():
    return 160, 150, ('<g class="fz-wave"><circle class="sc-fill-wood sc-ink" cx="-22" cy="-122" r="18"/><path class="sc-fill-pine sc-ink sc-thin" d="M-40 -126 q4 -22 22 -22 q20 0 22 20 q-14 -10 -44 2 Z"/>'
        '<path class="sc-ink sc-thin" fill="none" d="M-30 -116 q8 7 16 0"/><circle class="sc-fill-ink" cx="-29" cy="-125" r="2"/><circle class="sc-fill-ink" cx="-15" cy="-125" r="2"/>'
        '<path class="sc-fill-sage sc-ink" d="M-50 -66 Q-50 -100 -22 -102 Q6 -100 6 -66 Z"/>'
        '<g class="fz-hand"><path class="sc-fill-sage sc-ink" d="M2 -92 L22 -124 L32 -118 L14 -86 Z"/><circle class="sc-fill-wood sc-ink sc-thin" cx="28" cy="-128" r="7"/></g></g>'
        '<rect class="sc-fill-pine sc-ink" x="-74" y="-68" width="148" height="68" rx="3"/><rect class="sc-fill-wood sc-ink" x="-80" y="-76" width="160" height="10" rx="3"/>'
        '<path class="sc-fill-sun sc-ink" d="M36 -76 a12 12 0 0 1 24 0 Z"/><circle class="sc-fill-ink" cx="48" cy="-90" r="3"/>')

def together():
    return 196, 140, ('<line class="sc-ink" x1="-70" y1="-60" x2="-74" y2="0"/><line class="sc-ink" x1="70" y1="-60" x2="74" y2="0"/>'
        '<rect class="sc-fill-pine sc-ink" x="-92" y="-72" width="184" height="14" rx="6"/>'
        '<path class="sc-fill-clay sc-ink" d="M-60 -72 h20 v-20 a4 4 0 0 0 -4 -4 h-12 a4 4 0 0 0 -4 4 Z"/>'
        '<path class="sc-fill-sun sc-ink" d="M-10 -72 h20 v-20 a4 4 0 0 0 -4 -4 h-12 a4 4 0 0 0 -4 4 Z"/>'
        '<path class="sc-fill-sage sc-ink" d="M40 -72 h20 v-20 a4 4 0 0 0 -4 -4 h-12 a4 4 0 0 0 -4 4 Z"/>'
        '<g class="fz-bubble"><path class="sc-fill-paper sc-ink" d="M-86 -136 h50 a10 10 0 0 1 10 10 v12 a10 10 0 0 1 -10 10 h-30 l-10 8 v-8 h-10 a10 10 0 0 1 -10 -10 v-12 a10 10 0 0 1 10 -10 Z"/>'
        '<circle class="fz-dot sc-fill-clay" cx="-74" cy="-120" r="3.5"/><circle class="fz-dot fz-dot--2 sc-fill-clay" cx="-61" cy="-120" r="3.5"/><circle class="fz-dot fz-dot--3 sc-fill-clay" cx="-48" cy="-120" r="3.5"/></g>'
        '<g class="fz-bubble fz-bubble--2"><path class="sc-fill-sun sc-ink" d="M30 -140 h50 a10 10 0 0 1 10 10 v12 a10 10 0 0 1 -10 10 h-10 v8 l-10 -8 h-30 a10 10 0 0 1 -10 -10 v-12 a10 10 0 0 1 10 -10 Z"/>'
        '<path class="sc-fill-clay" d="M55 -116 c-8 -6 -10 -12 -4 -14 c3 -1 4 1 4 3 c0 -2 1 -4 4 -3 c6 2 4 8 -4 14 Z"/></g>')


def window():
    """v531 About 'Light': the arched street window, sky and a glowing sun, a pothos on the sill (sways)."""
    return 150, 176, ('<path class="sc-fill-sky sc-ink" d="M-56 -24 V-112 A56 56 0 0 1 56 -112 V-24 Z"/>'
        '<g class="fz-sun"><circle class="sc-fill-sun sc-ink sc-thin" cx="20" cy="-118" r="17"/></g>'
        '<path class="sc-ink sc-thin" fill="none" d="M-56 -24 V-112 A56 56 0 0 1 56 -112 V-24 Z M0 -168 V-24 M-56 -100 H56"/>'
        '<rect class="sc-fill-pine sc-ink" x="-72" y="-26" width="144" height="12" rx="3"/>'
        '<g class="fz-sway"><path class="sc-fill-leaf sc-ink sc-thin" d="M-34 -56 C-50 -72 -46 -86 -36 -92 C-34 -78 -30 -66 -34 -56 Z"/>'
        '<path class="sc-fill-sage sc-ink sc-thin" d="M-30 -56 C-14 -70 -12 -84 -20 -92 C-26 -78 -30 -66 -30 -56 Z"/>'
        '<path class="sc-fill-leaf sc-ink sc-thin" d="M-38 -48 C-56 -44 -62 -30 -60 -18 C-50 -26 -42 -36 -38 -48 Z"/></g>'
        '<path class="sc-fill-clay sc-ink" d="M-46 -26 h28 l-3 -26 h-22 Z"/>'
        '<path class="sc-fill-paper sc-ink" d="M22 -26 h30 v-18 a6 6 0 0 0 -6 -6 h-18 a6 6 0 0 0 -6 6 Z"/><path class="sc-ink sc-thin" fill="none" d="M52 -42 a7 7 0 0 1 0 12"/>'
        '<line class="sc-ink" x1="-78" y1="0" x2="78" y2="0"/>')


OBJ = {'laptop': laptop, 'chair': chair, 'lockers': lockers, 'table': table, 'printer': printer, 'coffee': coffee,
       'booth': booth, 'sofa': sofa, 'terrace': terrace, 'mat': mat, 'art': art, 'mail': mail,
       'pin': pin, 'clock': clock, 'bed': bed, 'cleaning': cleaning, 'desk': desk, 'together': together, 'window': window}


def svg(name, pad=10):
    w, h, m = OBJ[name]()
    return (f'<svg class="fh__scene fh__scene--room fz__mini" viewBox="{-w / 2 - pad:.0f} {-h - pad:.0f} {w + 2 * pad:.0f} {h + 2 * pad:.0f}" aria-hidden="true" focusable="false">'
            f'<g class="fz__g">{m}</g></svg>')


def _piece(name, body, x, y, dx, dy, r, sd, feat=False):
    attrs = f' is-feat" data-fz-piece="{name}"' if feat else '"'
    # the position sits on an inner group: the script moves the outer one (an inline transform would replace the attribute)
    return (f'<g class="fz-p fz-p--{name}{attrs} data-dx="{dx}" data-dy="{dy}" data-r="{r}"><g transform="translate({x} {y})">'
            f'<g class="fz-in" style="--sd:{sd}s">{body}</g></g></g>')


FEAT = ('laptop', 'chair', 'lockers', 'table', 'printer', 'coffee')


def room(lang):
    F = lambda n: OBJ[n]()[2]
    vines = (_vine(268, 92, 0.6, 0) + _frame(310, 150, 'sc-fill-clay', 0.68, -2) + _vine(390, 112, 0.74, 1)
             + _frame(432, 146, 'sc-fill-sun', 0.82, 2) + _vine(512, 80, 0.9, 2))
    grain = ''.join(f'<path class="sc-grain" fill="none" d="M{x} 292 C{x + 8} 330, {x - 8} 370, {x + 4} 414"/>' for x in (-20, 18, 56, 94, 132))
    p = [
        _piece('wall', '<path class="sc-wall" d="M196 420 V196 A194 152 0 0 1 584 196 V420 Z"/>', 0, 0, 0, 0, 0, 0.1).replace('class="fz-p fz-p--wall"', 'class="fz-p fz-p--wall is-arch" data-fz-arch', 1),
        _piece('duct', '<line class="sc-ink sc-thin" x1="20" y1="0" x2="20" y2="14"/><line class="sc-ink sc-thin" x1="270" y1="0" x2="270" y2="14"/><line class="sc-ink sc-thin" x1="520" y1="0" x2="520" y2="14"/>'
               '<rect class="sc-dr sc-fill-sun sc-ink" pathLength="1" x="-60" y="16" width="770" height="14" rx="7"/>', 0, 0, 0, -40, -2, 0.15),
        _piece('neon', '<text class="sc-neon" x="390" y="104" text-anchor="middle">foi por um triz</text>', 0, 0, 120, -60, 6, 0.9),
        _piece('floor', '<line class="sc-ink sc-floor" x1="-64" y1="420" x2="744" y2="420"/>'
               + ''.join(f'<ellipse class="sc-shadow" cx="{x}" cy="422" rx="{r}" ry="6"/>' for x, r in ((62, 120), (246, 60), (350, 44), (440, 92), (610, 56), (690, 30))), 0, 0, 0, 30, 0, 0.2),
        # v527 rug removed (read as a broken line)
#        _piece('rug', '<ellipse class="sc-fill-rug" cx="430" cy="420" rx="150" ry="14"/><ellipse class="sc-rugline" cx="430" cy="420" rx="112" ry="10" fill="none"/>', 0, 0, 0, 30, 0, 0.3),
        _piece('counter', f'<rect class="sc-fill-pine sc-ink" x="-44" y="286" width="214" height="134"/>{grain}<rect class="sc-dr sc-fill-wood sc-ink" pathLength="1" x="-54" y="272" width="234" height="15" rx="3"/>',
               0, 0, -520, 120, -12, 0.4),
        _piece('plant', '<path class="sc-fill-clay sc-ink" d="M664 380 h44 l-6 40 h-32 Z"/><g class="sc-crown"><path class="sc-fill-leaf sc-ink sc-thin" d="M684 380 C668 340 672 312 686 290 C698 316 698 346 690 380 Z"/>'
               '<path class="sc-fill-sage sc-ink sc-thin" d="M688 380 C704 350 722 340 736 336 C728 358 712 372 692 380 Z"/><path class="sc-fill-leaf sc-ink sc-thin" d="M680 380 C660 360 648 352 636 350 C644 368 660 378 680 380 Z"/></g>',
               0, 0, 520, 60, 18, 0.85),
        # the six features, in the room
        _piece('lockers', F('lockers'), 246, 420, 0, 0, 0, 0.45, True),
        _piece('laptop', F('laptop'), 22, 272, 0, 0, 0, 0.7, True),
        _piece('coffee', F('coffee'), 128, 272, 0, 0, 0, 0.75, True),
        _piece('table', F('table'), 430, 420, 0, 0, 0, 0.6, True),
        _piece('chair', F('chair'), 350, 420, 0, 0, 0, 0.7, True),
        _piece('printer', F('printer'), 600, 420, 0, 0, 0, 0.65, True),
    ]
    title = ('A drawing of a corner of Resvés: the yellow duct, the "foi por um triz" neon, hanging plants, the pine counter with a laptop and the coffee machine, lockers, a meeting table with yellow chairs, the printer and a plant.'
             if lang == 'en' else 'Um desenho de um canto do Resvés: a conduta amarela, o néon "foi por um triz", plantas suspensas, o balcão de pinho com um portátil e a máquina de café, cacifos, uma mesa de reuniões com cadeiras amarelas, a impressora e uma planta.')
    return (f'<svg class="fh__scene fh__scene--room fz__scene" viewBox="-70 -10 820 450" role="img" aria-labelledby="fzs-t-{lang}">'
            f'<title id="fzs-t-{lang}">{title}</title>' + ''.join(p) + '</svg>')


# v772 About panels, desktop: a small scene per panel (three objects on one floor) in place of the single icon
VIGNETTES = {
    'light':  (('art', -176), ('window', 0), ('terrace', 186)),
    'work':   (('printer', -170), ('desk', 0), ('booth', 168)),
    'people': (('coffee', -190), ('together', 0), ('sofa', 206)),
}


def vignette(name, pad=12):
    parts, x0, x1, top = [], 0, 0, 0
    for obj, x in VIGNETTES[name]:
        w, h, m = OBJ[obj]()
        parts.append(f'<ellipse class="sc-shadow" cx="{x}" cy="2" rx="{w * 0.38:.0f}" ry="5"/><g transform="translate({x} 0)">{m}</g>')
        x0, x1, top = min(x0, x - w / 2), max(x1, x + w / 2), max(top, h)
    floor = f'<line class="sc-ink sc-thin" x1="{x0 - 8:.0f}" y1="0" x2="{x1 + 8:.0f}" y2="0"/>'
    return (f'<svg class="fh__scene fh__scene--room fz__mini apn__vg" viewBox="{x0 - pad:.0f} {-top - pad:.0f} {x1 - x0 + 2 * pad:.0f} {top + 2 * pad:.0f}" aria-hidden="true" focusable="false">'
            f'<g class="fz__g">{floor}{"".join(parts)}</g></svg>')
