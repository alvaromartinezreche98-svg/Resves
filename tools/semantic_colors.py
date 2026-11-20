"""Colour pass: page and component CSS reference ROLE tokens only, never palette primitives.

Each primitive is mapped by the property it sits in:
  - text (color, fill, stroke, outline-color, caret, text-decoration, --*fg*) -> text roles
  - grounds (background*, --*bg*)                                             -> surface roles
  - lines (border*, box-shadow ring, --*ring*, --*line*)                      -> border roles
Shadows/tints keep a neutral role (--color-shadow) so every shadow has one warm-neutral base.
usage: python3 tools/semantic_colors.py [--write]
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FILES = ['design-system/base.css', 'design-system/components.css', 'pages/assets/site.css', 'pages/assets/landing.css']

TEXT = {'ink': 'color-text', 'papel-50': 'color-text-on-dark', 'papel-0': 'color-text-on-dark', 'sol-500': 'color-accent',
        'azul-200': 'color-text-muted-on-dark', 'pedra-600': 'color-text-muted', 'azul-900': 'color-surface-dark',
        'azul-950': 'color-surface-darkest', 'white': 'color-text-on-dark', 'carvalho-700': 'color-accent-text', 'sol-600': 'color-accent-hover',
        'black': 'color-text', 'pedra-500': 'color-text-muted'}
GROUND = {'ink': 'color-text', 'papel-50': 'color-surface', 'papel-0': 'color-surface', 'sol-500': 'color-accent', 'sol-600': 'color-accent-hover',
          'azul-900': 'color-surface-dark', 'azul-950': 'color-surface-darkest', 'linho-200': 'color-bg-alt', 'linho-100': 'color-bg-alt',
          'linho-warm': 'color-bg-alt', 'white': 'color-surface', 'azul-200': 'color-text-muted-on-dark', 'pedra-300': 'color-border-strong',
          'black': 'color-scrim', 'carvalho-400': 'color-accent-text', 'oak-900': 'color-scrim', 'whatsapp': 'color-whatsapp',
          'whatsapp-700': 'color-whatsapp-hover', 'ok-600': 'color-success'}
LINE = {'ink': 'color-border-strong', 'papel-50': 'color-text-on-dark', 'papel-0': 'color-text-on-dark', 'sol-500': 'color-accent',
        'azul-200': 'color-text-muted-on-dark', 'pedra-300': 'color-border', 'pedra-500': 'color-border-strong', 'oak-300': 'color-border',
        'carvalho-400': 'color-border', 'linho-200': 'color-border', 'white': 'color-text-on-dark', 'azul-900': 'color-surface-dark'}
SHADOW = {'ink': 'color-shadow', 'black': 'color-shadow', 'amber-900': 'color-shadow-accent', 'azul-950': 'color-shadow-dark',
          'azul-900': 'color-shadow-dark', 'oak-900': 'color-shadow'}

def role_for(prop):
    p = prop.lower()
    if 'shadow' in p: return SHADOW
    if 'background' in p or re.search(r'--[\w-]*(bg|ground|tone)\b', p): return GROUND
    if 'border' in p or 'outline' in p or re.search(r'--[\w-]*(ring|line)\b', p) or p.startswith('box'): return LINE
    return TEXT

def run(write):
    left = {}
    for f in FILES:
        p = ROOT / f; out = []
        for line in p.read_text().split('\n'):
            def decl(m):
                prop, sep, val = m.group(1), m.group(2), m.group(3)
                table = role_for(prop)
                def sub(v):
                    name = v.group(1)
                    if name in table: return f'var(--{table[name]})'
                    for t in (TEXT, GROUND, LINE):
                        if name in t: return f'var(--{t[name]})'
                    left[name] = left.get(name, 0) + 1
                    return v.group(0)
                return prop + sep + re.sub(r'var\(--(ink|papel-\d+|azul-\d+|sol-\d+|linho-[\w]+|pedra-\d+|carvalho-\d+|white|black|oak-\d+|amber-\d+|whatsapp[-\d]*|ok-\d+)\)', sub, val)
            out.append(re.sub(r'([-\w]+)(\s*:)([^;{}]*)', decl, line))
        if write: p.write_text('\n'.join(out))
    print('unmapped primitives:', left)

if __name__ == '__main__':
    run('--write' in sys.argv)
