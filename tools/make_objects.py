"""(One-off, already applied. Since 21 Nov 2026 the scene uses the site's photos with soft edges instead of the
cut-outs: see the data-ox-o images in pages/private-offices.html and landing.css v91 refinements.)

What's included (offices landing) → the floating-objects scene (ref casamomo.at), inside the pinned stage.

Replaces the lamp statement + the four group slides with: the statement (stage 0) and three feature stages
(1 · Your office, fully equipped · 2 · Everything beyond your office · 3 · A community to be part of +
A location that makes life easier). Every text fragment is the existing one, unchanged (PT keeps working
through tools/make_pt.py). Objects: cut-outs of real Resvés furniture from the client's 2025 photos
(pages/img/objects, rembg). The stage steps (data-wi-slide) and the exit (data-wi-last → the offices
frame) are the pinned stage's own (landing.js); the object choreography is landing.js "ox" (GSAP).
usage: python3 tools/make_objects.py   (once; then make_pt, make_home, make_site, stage)
"""
import pathlib, re
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / 'pages' / 'private-offices.html'
OBJ = ROOT / 'pages' / 'img' / 'objects'

# object, stages it appears in, and per stage: x, y (centre, % of the stage), w (vw), rotation (deg), depth (float drift)
OBJECTS = {
  'workstation':  {0: (79, 66, 21, -3, 0.6), 1: (72, 60, 27, 0, 0.5)},
  'plant':        {0: (60, 19, 7, 6, 1.0),   1: (92, 66, 9, -4, 0.9)},
  'desk-lamp':    {0: (88, 24, 9, -8, 1.2),  1: (55, 24, 9, 6, 1.1)},
  'eames-chairs': {2: (74, 62, 16, -2, 0.6)},
  'coffee':       {2: (91, 50, 8, 4, 1.0)},
  'brass-lamp':   {2: (57, 26, 6.5, -10, 1.3)},
  'lounge-chair': {3: (70, 64, 25, 2, 0.6)},
}

def img_tag(name, stages):
    w, h = Image.open(OBJ / f'{name}-900.webp').size
    data = ';'.join(f'{k}:{x},{y},{vw},{r},{d}' for k, (x, y, vw, r, d) in stages.items())
    return (f'<img class="ox__o" data-ox-o="{data}" src="img/objects/{name}-900.webp" srcset="img/objects/{name}-480.webp 480w, img/objects/{name}-900.webp 900w" '
            f'sizes="(min-width: 900px) 24vw, 40vw" width="{w}" height="{h}" alt="" loading="lazy" decoding="async">')

def main():
    s = PAGE.read_text()
    start = s.index('        <!-- Pinned scene (ref: sereinwealth.com)')
    end = s.index('      <!-- ============ The offices (pricing)')
    old = s[start:end]
    # existing pieces, verbatim
    intro = re.search(r'<div class="wi__intro" data-wi-slide>(.*?)\n        </div>\n        <article', old, re.S).group(1)
    intro = re.sub(r'\s*<!-- a desk lamp.*?</div>\n', '\n', intro, flags=re.S)                 # the lamp goes
    groups = re.findall(r'<article class="wi__slide" data-wi-slide aria-labelledby="(wi-g0\d)">(.*?)</article>', old, re.S)
    G = {}
    for gid, body in groups:
        h3 = re.search(r'<h3 id="%s" class="wi__h">.*?</h3>' % gid, body).group(0)
        ul = re.search(r'<ul class="wi__list">.*?</ul>', body, re.S).group(0)
        cta = re.search(r'<a class="link wi__next".*?</a>', body)
        last = re.search(r'<figure class="wi__img" data-wi-last>.*?</figure>', body, re.S)
        G[gid] = (h3, ul, cta.group(0) if cta else '', last.group(0) if last else '')
    objs = '\n'.join('          ' + img_tag(n, st) for n, st in OBJECTS.items())
    photo = G['wi-g04'][3].replace('<figure class="wi__img" data-wi-last>', '<figure class="ox__photo" data-wi-last data-ox-o="3:88,26,13,3,0.8">')
    def stage(k, gid, extra=''):
        h3, ul, cta, _ = G[gid]
        h3 = h3.replace('class="wi__h"', 'class="wi__h ox__h"')
        return (f'        <article class="ox__stage" data-wi-slide data-ox-stage="{k}" aria-labelledby="{gid}">\n'
                f'          <p class="ox__num"><span>0{k}</span> / 03</p>\n          {h3}\n          {ul}\n{extra}        </article>\n')
    g4h3, g4ul, g4cta, _ = G['wi-g04']
    new = (
        '        <!-- What\'s included as a floating-objects scene (ref: casamomo.at; tools/make_objects.py):\n'
        '             stage 0 = the statement, stages 1–3 = the features, each with its own real objects (cut-outs\n'
        '             from the client\'s 2025 photos) floating around oversized type. Steps: the pinned stage\'s own\n'
        '             (data-wi-slide); objects: landing.js "ox" (GSAP). The lounge photo (data-wi-last) flies into the offices frame. -->\n'
        '        <div class="ox" data-ox>\n'
        '          <div class="ox__objs" aria-hidden="true">\n' + objs + '\n          ' + photo + '\n          </div>\n'
        '        <div class="ox__stage ox__intro" data-wi-slide data-ox-stage="0">' + intro.rstrip() + '\n        </div>\n'
        + stage(1, 'wi-g01') + stage(2, 'wi-g02')
        + stage(3, 'wi-g03', f'          {g4h3.replace(chr(34) + "wi__h" + chr(34), chr(34) + "wi__h ox__h2" + chr(34))}\n          {g4ul}\n          {g4cta}\n')
        + '        </div>\n      </div>\n'
    )
    s = s[:start] + new + s[end:]
    PAGE.write_text(s)
    print('scene written; groups:', list(G))

if __name__ == '__main__':
    main()
