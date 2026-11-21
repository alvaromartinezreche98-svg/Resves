"""Preloader markup (pages/private-offices.html; make_pt / make_home / make_site carry it to every page).

The Resvés wordmark (the logo's own paths, from the #logo symbol) drawn inline, one group per row so each
row's letters can rise from under a line, plus two objects standing in for the two E's:
  a coffee cup  → the E of RES   (logo path 1)
  an office chair → the É of VÉS (logo polygons 4–12, joined into one compound path; the accent is 13–15)
Each object is its own small SVG, cut to its letter's box and placed over it in % of the mark, so it can turn
in 3D (CSS perspective) and then morph (GSAP MorphSVG) into exactly the letter it covers.
usage: python3 tools/make_preloader.py   (then make_pt, make_home, make_site, stage)
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / 'pages' / 'private-offices.html'
VB_W, VB_H = 490.9, 410.6

def poly_to_d(points):
    nums = re.findall(r'-?[\d.]+', points)
    pts = [f'{nums[i]},{nums[i + 1]}' for i in range(0, len(nums), 2)]
    return 'M' + 'L'.join(pts) + 'Z'

# the two objects, drawn in the logo's own coordinates inside their letter's box
CUP = (   # E box: x 184–307, y 9–165
    'M196,62H276V112Q276,146 242,146H230Q196,146 196,112Z'                                         # cup
    'M276,74H286Q304,74 304,95Q304,116 286,116H276V104H285Q292,104 292,95Q292,86 285,86H276Z'       # handle
    'M186,152H304Q306,152 306,154V158Q306,162 302,162H188Q184,162 184,158V154Q184,152 186,152Z'     # saucer
    'M222,50C214,40 230,32 222,20L228,17C238,31 222,39 230,48Z'                                     # steam
    'M246,50C238,40 254,32 246,20L252,17C262,31 246,39 254,48Z'
)
CHAIR = (  # É body box: x 208–331, y 245–402
    'M246,247H292Q306,247 306,261V303Q306,317 292,317H246Q232,317 232,303V261Q232,247 246,247Z'   # backrest
    'M263,317H273V324H263Z'                                                                        # back post
    'M228,324H308Q316,324 316,332Q316,340 308,340H228Q220,340 220,332Q220,324 228,324Z'           # seat
    'M214,312H222V332H214ZM314,312H322V332H314Z'                                                   # armrests
    'M264,340H272V372H264Z'                                                                        # gas lift
    'M226,372H310Q314,372 314,376Q314,380 310,380H226Q222,380 222,376Q222,372 226,372Z'           # base
    'M222,392a8,8 0 1,0 16,0a8,8 0 1,0 -16,0Z'                                                    # wheels
    'M260,392a8,8 0 1,0 16,0a8,8 0 1,0 -16,0Z'
    'M298,392a8,8 0 1,0 16,0a8,8 0 1,0 -16,0Z'
)

def build(html):
    sym = re.search(r'<symbol id="logo" viewBox="[^"]+">(.*?)</symbol>', html, re.S).group(1)
    paths = re.findall(r'<path[^>]*\bd="([^"]+)"', sym)
    polys = re.findall(r'<polygon[^>]*\bpoints="([^"]+)"', sym)
    assert len(paths) == 5 and len(polys) == 11, (len(paths), len(polys))
    R, E, S1, V, S2 = paths
    e_body = ''.join(poly_to_d(polys[i]) for i in range(8))   # the É body: 8 polygons (logo elements 4–10 and 12)
    accent = ''.join(poly_to_d(polys[i]) for i in (8, 9, 10))
    boxes = {'cup': (184, 9, 123, 157), 'chair': (208, 245, 123, 157)}
    def obj(name, d, target):
        x, y, w, h = boxes[name]
        style = f'left:{x / VB_W * 100:.3f}%;top:{y / VB_H * 100:.3f}%;width:{w / VB_W * 100:.3f}%;height:{h / VB_H * 100:.3f}%'
        return (f'    <div class="pl-obj pl-obj--{name}" style="{style}"><svg viewBox="{x} {y} {w} {h}" overflow="visible">'
                f'<path d="{d}" data-pl-obj data-to="#pl-{target}"/></svg></div>\n')
    return (
        '<div class="preloader" aria-hidden="true">\n'
        '  <!-- preloader:start (tools/make_preloader.py) -->\n'
        '  <div class="preloader__mark" translate="no">\n'
        f'    <svg class="pl-word" viewBox="0 0 {VB_W} {VB_H}" overflow="visible">\n'
        '      <defs><clipPath id="pl-row1"><rect x="-20" y="-40" width="540" height="212"/></clipPath>'
        '<clipPath id="pl-row2"><rect x="-20" y="236" width="540" height="174"/></clipPath></defs>\n'
        f'      <g clip-path="url(#pl-row1)"><path class="pl-l" data-pl-l="0" d="{R}"/><path class="pl-e" id="pl-e1" d="{E}"/><path class="pl-l" data-pl-l="1" d="{S1}"/></g>\n'
        f'      <g clip-path="url(#pl-row2)"><path class="pl-l" data-pl-l="2" d="{V}"/><path class="pl-e" id="pl-e2" d="{e_body}"/><path class="pl-l" data-pl-l="3" d="{S2}"/></g>\n'
        f'      <path class="pl-accent" d="{accent}"/>\n'
        '    </svg>\n'
        + obj('cup', CUP, 'e1') + obj('chair', CHAIR, 'e2') +
        '  </div>\n'
        '  <!-- preloader:end -->\n'
    )

def main():
    s = PAGE.read_text()
    block = build(s)
    if '<!-- preloader:start' in s:
        s = re.sub(r'<div class="preloader" aria-hidden="true">\n  <!-- preloader:start.*?<!-- preloader:end -->\n', lambda m: block, s, flags=re.S)
    else:
        s = re.sub(r'<div class="preloader" aria-hidden="true">\n  <p class="preloader__word".*?</p>\n', lambda m: block, s, count=1, flags=re.S)
    PAGE.write_text(s)
    print('preloader written into', PAGE.relative_to(ROOT))

if __name__ == '__main__':
    main()
