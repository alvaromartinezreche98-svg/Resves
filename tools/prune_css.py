"""Remove CSS rules that can no longer match anything (classes that exist in no page and no script).

A selector is dead when, outside :is()/:where()/:not()/:has() (left untouched to stay on the safe side), it
names a class that appears in none of the staged pages' HTML and in no script (classes JS adds are found by
name in the JS files). Rules whose selectors are all dead are removed; dead selectors are dropped from
mixed lists; empty @media blocks go. Comments, @keyframes, @font-face and everything else stay as written.
Verified by a pixel diff of every page before/after (scratchpad refshots.mjs + pxdiff.py).
usage: python3 tools/prune_css.py <staged-dir> <css> [<css> …] [--write]
"""
import pathlib, re, sys

def used_classes(staged, scripts):
    used = set()
    for f in pathlib.Path(staged).rglob('*.html'):
        for c in re.findall(r'class="([^"]*)"', f.read_text(errors='ignore')): used |= set(c.split())
    words = set()
    for s in scripts: words |= set(re.findall(r'[A-Za-z][\w-]*', pathlib.Path(s).read_text()))
    return used, words

def strip_pseudo_args(sel):
    out, depth = [], 0
    i = 0
    while i < len(sel):
        m = re.match(r':(is|where|not|has)\(', sel[i:])
        if m and depth == 0:
            # skip the whole argument list
            j = i + len(m.group(0)); d = 1
            while j < len(sel) and d:
                d += (sel[j] == '(') - (sel[j] == ')'); j += 1
            out.append(' '); i = j; continue
        out.append(sel[i]); i += 1
    return ''.join(out)

def split_top(prelude):
    parts, depth, cur = [], 0, ''
    for ch in prelude:
        if ch in '([': depth += 1
        elif ch in ')]': depth -= 1
        if ch == ',' and depth == 0: parts.append(cur); cur = ''
        else: cur += ch
    parts.append(cur); return parts

def dead(sel, used, words):
    for c in re.findall(r'\.(-?[_a-zA-Z][\w-]*)', strip_pseudo_args(sel)):
        if c not in used and c not in words: return True
    return False

def prune(css, used, words, stats):
    out, i, n = [], 0, len(css)
    while i < n:
        if css.startswith('/*', i):
            j = css.find('*/', i) + 2; out.append(css[i:j]); i = j; continue
        if css[i].isspace():
            out.append(css[i]); i += 1; continue
        # read a prelude up to '{' or ';'
        j = i
        while j < n and css[j] not in '{;':
            if css.startswith('/*', j): j = css.find('*/', j) + 2; continue
            j += 1
        if j >= n: out.append(css[i:]); break
        prelude = css[i:j]
        if css[j] == ';': out.append(css[i:j + 1]); i = j + 1; continue
        # find the matching '}'
        k, d = j + 1, 1
        while k < n and d:
            if css.startswith('/*', k): k = css.find('*/', k) + 2; continue
            d += (css[k] == '{') - (css[k] == '}'); k += 1
        body = css[j + 1:k - 1]
        p = prelude.strip()
        if p.startswith('@media') or p.startswith('@supports'):
            inner = prune(body, used, words, stats)
            if re.sub(r'/\*.*?\*/', '', inner, flags=re.S).strip(): out.append(prelude + '{' + inner + '}')
            else: stats['media'] += 1
        elif p.startswith('@'):
            out.append(css[i:k])
        else:
            sels = split_top(prelude)
            live = [s for s in sels if not dead(s, used, words)]
            if not live: stats['rules'] += 1
            elif len(live) < len(sels): stats['sel'] += len(sels) - len(live); out.append(','.join(live).rstrip() + ' {' + body + '}')
            else: out.append(css[i:k])
        i = k
    return ''.join(out)

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--write']; write = '--write' in sys.argv
    staged, files = args[0], args[1:]
    root = pathlib.Path(__file__).resolve().parent.parent
    scripts = [root / 'pages/assets/landing.js', root / 'pages/assets/home.js', root / 'pages/assets/site.js', root / 'design-system/components.js']
    used, words = used_classes(staged, scripts)
    for f in files:
        css = pathlib.Path(f).read_text(); stats = {'rules': 0, 'sel': 0, 'media': 0}
        new = prune(css, used, words, stats)
        print(f'{f}: {len(css):,} → {len(new):,} bytes · rules removed {stats["rules"]} · selectors dropped {stats["sel"]} · empty @media {stats["media"]}')
        if write: pathlib.Path(f).write_text(new)
