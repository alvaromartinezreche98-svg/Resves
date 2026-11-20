"""One icon rule for every stroke icon in the page sprite: stroke = currentColor, width from
--icon-stroke (tokens.css), drawn non-scaling so a 24px UI icon and a 52px feature icon have the
same line weight. Accent fills in the feature icons come from --icon-tint-* tokens.
usage: python3 tools/make_icons.py pages/private-offices.html && python3 tools/icons_normalize.py
"""
import pathlib, re
p = pathlib.Path(__file__).resolve().parent.parent / 'pages' / 'private-offices.html'
s = p.read_text()

def fix(m):
    head, body = m.group(1), m.group(2)
    if 'stroke="currentColor"' not in head:
        return m.group(0)
    head = re.sub(r'\s*stroke-width="[^"]*"', '', head)
    head = re.sub(r'\s*style="[^"]*"', '', head)
    head = head.replace('<symbol ', '<symbol style="stroke-width:var(--icon-stroke)" ', 1)
    body = re.sub(r'<(path|rect|circle|line|polyline|polygon|ellipse)\b(?![^>]*vector-effect)', r'<\1 vector-effect="non-scaling-stroke"', body)
    return head + body + '</symbol>'

s2 = re.sub(r'(<symbol\b[^>]*>)(.*?)</symbol>', fix, s, flags=re.S)
p.write_text(s2)
print('stroke icons normalised:', len(re.findall(r'style="stroke-width:var\(--icon-stroke\)"', s2)))
