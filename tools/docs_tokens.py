"""Prints the token tables for docs/design-system.md from design-system/tokens.css (semantic layer)."""
import pathlib, re
s = (pathlib.Path(__file__).resolve().parent.parent / 'design-system/tokens.css').read_text()
blk = s[s.index('SEMANTIC TOKENS'):s.index('@media (min-width: 900px) and (max-height: 780px)')]
out, group = [], None
for line in blk.split('\n'):
    g = re.match(r'\s*/\* -+ (.+?) -+ \*/', line)
    if g:
        out += ['', f'### {g.group(1)}', '', '| Token | Value | Note |', '|---|---|---|']; continue
    note = re.search(r'/\*\s*(.*?)\s*\*/', line)
    for name, val in re.findall(r'(--[\w-]+)\s*:\s*([^;]+);', line):
        out.append(f'| `{name}` | `{val.strip()}` | {note.group(1) if note else ""} |')
print('\n'.join(out))
