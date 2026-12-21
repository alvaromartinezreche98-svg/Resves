"""Whole-page check: the body as header.php + page template + footer.php put it together, vs the staged page.
Run after build.py (uses the same specs). python3 verify_pages.py"""
import importlib, re, sys
import dom, engine as E, spec_chrome as C, run_chrome
from build import load, ORDER, chrome_parts_for

HEADER_PARTS = ('skip-link', 'header')
FOOTER_PARTS = ('footer', 'quote-bar', 'whatsapp', 'dialog-quote', 'dialog-quote-offices', 'dialog-visit', 'dialog-visit-offices')


def main():
    strings, report = {}, {}
    E.ICONS.clear()
    chrome = run_chrome.build(strings, report)
    parts = {name: (sel, chrome[name]) for name, sel, *_ in C.PARTS}
    built = {}
    for key in ORDER:
        mod = importlib.import_module('spec_' + key.replace('-', '_'))
        A, B = load(key)
        E.CURRENT['page'] = key
        built[key] = [(name, sel, E.build(fields, A.one(sel), B.one(sel), E.Ctx(key, name, strings, report))) for name, sel, fields in mod.SECTIONS]
    ok = True
    for key in ORDER:
        if key == 'blog':
            continue          # story cards come from WordPress posts
        E.CURRENT['page'] = key
        have = chrome_parts_for(key)
        for li, lang in enumerate(('en', 'pt')):
            body = load(key)[li]
            want, got = [], []
            for el in body.elements():
                if el.tag in ('script', 'template') or (el.tag == 'svg') or 'preloader' in el.classes:
                    continue
                want.append(el.outer)
            for name in HEADER_PARTS:
                if name in have:
                    ir, ve, vp = parts[name][1]
                    got.append(E.render(ir, ve if lang == 'en' else vp, lang, strings))
            main = body.one('main')
            secs = built[key]
            nodes = {id(body.one(sel)): (ir, ve, vp) for name, sel, (ir, ve, vp) in secs}
            if id(main) in nodes:
                ir, ve, vp = nodes[id(main)]
                got.append(E.render(ir, ve if lang == 'en' else vp, lang, strings))
            else:
                inner = []
                for el in main.elements():
                    if id(el) in nodes:
                        ir, ve, vp = nodes[id(el)]
                        inner.append(E.render(ir, ve if lang == 'en' else vp, lang, strings))
                    else:
                        inner.append(el.outer)
                got.append(main.src[main.s:main.se] + ''.join(inner) + '</main>')
            for name in FOOTER_PARTS:
                if name in have:
                    ir, ve, vp = parts[name][1]
                    got.append(E.render(ir, ve if lang == 'en' else vp, lang, strings))
            g, w = E.canon(''.join(got)), E.canon(''.join(want))
            if g != w:
                ok = False
                i, a, b = E.first_diff(g, w)
                print('  ✗ %s %s @%d\n     got : %s\n     want: %s' % (key, lang, i, a, b))
            else:
                print('  ✓ %s %s: whole body (%d chars)' % (key, lang, len(w)))
    return ok


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
