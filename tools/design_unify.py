"""2026-12-24 · one design vocabulary (design review): coral marks ONE word per title.

In every h2/h3, a multi-word <span class="tw-hl"> keeps only its last word; the words before it move out of the
span (and lose their accent class), so "Solutions for *your growth.*" becomes "Solutions for your *growth.*".
Runs after client_answers. The hero h1 is left alone.
"""
import pathlib, re

TAG = re.compile(r'<(/?)(span|small|em|b|i)\b[^>]*>', re.I)
EXCEPT = {'arte original': 0}   # PT: the noun is the first word


def _close(s, start):
    """index just after the </span> that closes the <span ...> opening at start"""
    depth = 0
    for m in TAG.finditer(s, start):
        if m.group(2).lower() != 'span':
            continue
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return m.end()
    return -1


def _units(inner):
    """top-level words: plain text words or whole <span>…</span> word wrappers, with the spaces between them"""
    out, i = [], 0
    while i < len(inner):
        if inner[i].isspace():
            j = i
            while j < len(inner) and inner[j].isspace():
                j += 1
            out.append(('sp', inner[i:j])); i = j
        elif inner.startswith('<span', i):
            j = _close(inner, i)
            if j < 0:
                return None
            out.append(('w', inner[i:j])); i = j
        elif inner[i] == '<':
            return None
        else:
            j = i
            while j < len(inner) and not inner[j].isspace() and inner[j] != '<':
                j += 1
            out.append(('w', inner[i:j])); i = j
    return out


def _fix_title(h):
    pos, out = 0, []
    for m in re.finditer(r'<span class="tw-hl">', h):
        if m.start() < pos:
            continue
        end = _close(h, m.start())
        if end < 0:
            continue
        inner = h[m.end():end - len('</span>')]
        units = _units(inner)
        words = [u for u in units or [] if u[0] == 'w']
        if len(words) < 2:
            continue
        text = re.sub(r'<[^>]+>', '', inner).strip()
        keep = EXCEPT.get(text, len(words) - 1)
        kept = words[keep][1]
        rest, seen = [], 0
        for kind, v in units:
            if kind == 'w':
                if seen != keep:
                    rest.append(v.replace(' mw--acc', ''))
                seen += 1
            else:
                rest.append(v)
        rest_s = ''.join(rest).strip()
        new = (f'{rest_s} <span class="tw-hl">{kept}</span>' if keep else f'<span class="tw-hl">{kept}</span> {rest_s}')
        out.append(h[pos:m.start()] + new)
        pos = end
    out.append(h[pos:])
    return ''.join(out)


def apply(out):
    out = pathlib.Path(out)
    n = 0
    for f in sorted(out.rglob('*.html')):
        rel = f.relative_to(out).as_posix()
        if '-v1' in rel or '-v2' in rel:
            continue
        s = f.read_text()
        new = re.sub(r'(<(h[23])\b[^>]*>)(.*?)(</\2>)', lambda m: m.group(1) + _fix_title(m.group(3)) + m.group(4), s, flags=re.S)
        if new != s:
            n += 1
            f.write_text(new)
    print(f'design_unify: {n} pages, one coral word per title')
