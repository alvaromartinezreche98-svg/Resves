"""Draws the Location map (pages/img/map-campo-de-ourique.svg) from OpenStreetMap data.

Input: an Overpass `out geom tags` JSON of highways + parks around Campo de Ourique
(bbox 38.706,-9.176,38.731,-9.142). Data © OpenStreetMap contributors, ODbL:
the attribution is shown on the map card. Marker positions are printed as % of
the card so the HTML overlay (pins, labels) lines up with the drawing.

usage: python3 tools/make_map.py ways.json pages/img/map-campo-de-ourique.svg
"""
import json, math, sys

W, H = 600, 900                       # 2 : 3 card
LON0, LAT0 = -9.1608, 38.7172         # centre between the market (W) and Rato (E)
K = 0.42                              # px per metre
MX = 111320 * math.cos(math.radians(LAT0))
MY = 110950

def xy(lon, lat):
    return (W / 2 + (lon - LON0) * MX * K, H / 2 - (lat - LAT0) * MY * K)

POINTS = {                            # OSM / Nominatim coordinates
    'office': (-9.157844, 38.7185285),   # node "Resves Coworking Space"
    'rato': (-9.1548389, 38.7201029),    # Rato metro station
    'estrela': (-9.1590528, 38.7146949), # Jardim da Estrela
    'market': (-9.1667796, 38.7162138),  # Mercado de Campo de Ourique
}

STYLE = {  # class: (width, colour)
    'major': (7.5, '#FFFDF9'), 'tertiary': (5.0, '#FFFDF9'), 'minor': (3.0, '#FAF6EF'), 'ped': (2.2, '#FAF6EF'),
}
CLASS = {'motorway': 'major', 'trunk': 'major', 'primary': 'major', 'secondary': 'major', 'tertiary': 'tertiary',
         'residential': 'minor', 'unclassified': 'minor', 'living_street': 'minor', 'pedestrian': 'ped'}

def path(geom, close=False):
    pts, last = [], None
    for g in geom:
        p = xy(g['lon'], g['lat']); p = (round(p[0], 1), round(p[1], 1))
        if p != last: pts.append(p); last = p
    if len(pts) < 2: return ''
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    if max(xs) < -40 or min(xs) > W + 40 or max(ys) < -40 or min(ys) > H + 40: return ''
    d = 'M' + ' L'.join(f'{x:g} {y:g}' for x, y in pts)
    return d + ('Z' if close else '')

def main(src, out):
    els = json.load(open(src))['elements']
    green, lines = [], {k: [] for k in STYLE}
    for e in els:
        t, g = e.get('tags', {}), e.get('geometry')
        if not g: continue
        if t.get('leisure') == 'park' or t.get('landuse') == 'cemetery' or t.get('amenity') == 'grave_yard':
            d = path(g, True)
            if d: green.append(d)
        elif t.get('highway') in CLASS:
            d = path(g)
            if d: lines[CLASS[t['highway']]].append(d)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
           f'<rect width="{W}" height="{H}" fill="#ECE5D8"/>',
           f'<path fill="#D2DDC2" d="{" ".join(green)}"/>']
    for cls in ('ped', 'minor', 'tertiary', 'major'):
        w, c = STYLE[cls]
        if cls == 'major':
            svg.append(f'<path fill="none" stroke="#D6C6AC" stroke-width="{w + 2.4}" stroke-linecap="round" stroke-linejoin="round" d="{" ".join(lines[cls])}"/>')
        svg.append(f'<path fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" d="{" ".join(lines[cls])}"/>')
    svg.append('</svg>')
    open(out, 'w').write('\n'.join(svg))
    for k, (lon, lat) in POINTS.items():
        x, y = xy(lon, lat); print(f'{k}: left {x / W * 100:.2f}%  top {y / H * 100:.2f}%')

if __name__ == '__main__':
    main(*sys.argv[1:3])
