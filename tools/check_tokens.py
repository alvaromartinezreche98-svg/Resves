"""Design-token guardrail. Fails (exit 1) when a stylesheet or the page script uses
  - a raw colour (#hex, rgb(), rgba(), hsl()) anywhere outside design-system/tokens.css
  - a px font-size (font-size: 14px) outside design-system/tokens.css
Data-URIs (inline SVG backgrounds) and lines marked `check-tokens: allow` (a colour computed
from two tokens at runtime) are ignored. There is no package.json in this repo, so this
replaces a stylelint rule: run it before every deploy (tools/stage.py runs it first).
usage: python3 tools/check_tokens.py
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FILES = ['design-system/base.css', 'design-system/components.css', 'pages/assets/site.css',
         'pages/assets/landing.css', 'pages/assets/landing.js', 'pages/assets/home.css', 'pages/assets/home.js']
COLOR = re.compile(r'(?<![\w&])#[0-9A-Fa-f]{3,8}\b|\brgba?\(|\bhsla?\(')
PX_FONT = re.compile(r'font-size\s*:\s*[^;{}]*\b\d+(\.\d+)?px')

def main():
    errors = []
    for f in FILES:
        raw = (ROOT / f).read_text().split('\n'); text = '\n'.join(raw)
        text = re.sub(r'/\*.*?\*/', lambda m: '\n' * m.group(0).count('\n'), text, flags=re.S)
        for n, line in enumerate(text.split('\n'), 1):
            if 'data:image' in line or 'check-tokens: allow' in raw[n - 1]:
                continue
            code = re.sub(r'//.*$', '', line) if f.endswith('.js') else line
            for m in COLOR.finditer(code):
                errors.append(f'{f}:{n}: raw colour "{m.group(0)}" — use a token from tokens.css')
            if f.endswith('.css') and PX_FONT.search(code):
                errors.append(f'{f}:{n}: px font-size — use a --fs-* token')
    for e in errors:
        print(e)
    print(f'check_tokens: {len(errors)} problem(s) in {len(FILES)} files')
    return 1 if errors else 0

if __name__ == '__main__':
    sys.exit(main())
