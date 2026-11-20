"""Replaces raw colour values in the page stylesheets with design tokens (design-system pass).

  #RRGGBB / #RGB          -> var(--token)
  rgb(r g b / a), rgba()  -> color-mix(in srgb, var(--token) a%, transparent)

Tokens come from design-system/tokens.css (exact match first, then the nearest token within a
small distance). Anything with no close token is reported and left alone.
usage: python3 tools/tokenize.py [--write]
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TARGETS = ['design-system/base.css', 'design-system/components.css', 'pages/assets/site.css', 'pages/assets/landing.css']
# preferred semantic names for the common values (else the primitive name from tokens.css)
PREFER = {
    '1D1D1B': '--color-text', 'F9BA24': '--color-accent', 'F0AA12': '--color-accent-hover', '183C51': '--color-surface-dark',
    '10293A': '--color-surface-darkest', 'F3EDE2': '--color-bg', 'EBE3D4': '--color-bg-alt', 'FBF8F2': '--color-surface',
    '9AA8B4': '--color-text-muted-on-dark', 'F6F2EA': '--color-text-on-dark', '655F56': '--color-text-muted', '4A4742': '--color-text-body',
    '8A5A0E': '--color-accent-text', '9C6611': '--color-accent-text', 'FFFFFF': '--white', '000000': '--black', '1F7A4D': '--color-whatsapp',
}

def hexnorm(h):
    h = h.lstrip('#').upper()
    return ''.join(c * 2 for c in h) if len(h) == 3 else h[:6]

def palette():
    pal = {}
    for name, val in re.findall(r'(--[\w-]+)\s*:\s*(#[0-9A-Fa-f]{3,6})\b', (ROOT / 'design-system/tokens.css').read_text()):
        pal.setdefault(hexnorm(val), name)
    pal.update({k: v for k, v in PREFER.items()})
    return pal

def nearest(h, pal, limit=10):
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    best = min(pal, key=lambda k: abs(int(k[0:2], 16) - r) + abs(int(k[2:4], 16) - g) + abs(int(k[4:6], 16) - b))
    d = abs(int(best[0:2], 16) - r) + abs(int(best[2:4], 16) - g) + abs(int(best[4:6], 16) - b)
    return pal[best] if d <= limit else None

def run(write):
    pal = palette(); missing = {}
    for f in TARGETS:
        p = ROOT / f; text = p.read_text(); out = []
        for line in text.split('\n'):
            if 'data:image' in line or re.match(r'\s*--[\w-]+\s*:\s*#', line):
                out.append(line); continue
            def rgb(m):
                if 'var(' in m.group(1): return m.group(0)   # alpha from a token: leave
                parts = re.split(r'[\s,/]+', m.group(1).strip())
                r, g, b = (int(float(x)) for x in parts[:3]); a = parts[3] if len(parts) > 3 else '1'
                a = float(a[:-1]) / 100 if a.endswith('%') else float(a)
                h = f'{r:02X}{g:02X}{b:02X}'; tok = pal.get(h) or nearest(h, pal)
                if not tok: missing.setdefault(m.group(0), f); return m.group(0)
                return f'var({tok})' if a >= 1 else f'color-mix(in srgb, var({tok}) {round(a * 100, 1):g}%, transparent)'
            line = re.sub(r'rgba?\(((?:[^()]|\([^()]*\))*)\)', rgb, line)
            def hx(m):
                h = hexnorm(m.group(0)); tok = pal.get(h) or nearest(h, pal)
                if not tok: missing.setdefault(m.group(0), f); return m.group(0)
                return f'var({tok})'
            line = re.sub(r'#[0-9A-Fa-f]{6}\b|#[0-9A-Fa-f]{3}\b(?![0-9A-Fa-f])', hx, line)
            out.append(line)
        if write: p.write_text('\n'.join(out))
    for v, f in missing.items(): print('no token for', v, 'in', f)
    print('missing:', len(missing))

if __name__ == '__main__':
    run('--write' in sys.argv)
