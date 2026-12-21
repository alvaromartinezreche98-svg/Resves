"""Build + verify sections. python3 run.py <page> [section]"""
import sys, json, importlib
import dom, engine as E
P = '/home/coder/resves-preview'
FILES = {k: (P + en + 'index.html', P + pt + 'index.html') for k, (en, pt) in E.PAGES.items()}

def load(page):
    en, pt = FILES[page]
    return dom.parse(open(en).read()), dom.parse(open(pt).read())

def run_section(page, name, sel, fields, verbose=True, strings=None, report=None):
    A, B = load(page)
    en, pt = A.one('body').one(sel) if ' ' in sel or True else None, B.one('body').one(sel)
    strings = {} if strings is None else strings
    report = {} if report is None else report
    ctx = E.Ctx(page, name, strings, report)
    ir, ve, vp = E.build(fields, en, pt, ctx)
    ok = True
    for lang, node, v in (('en', en, ve), ('pt', pt, vp)):
        got = E.canon(E.render(ir, v, lang, strings))
        want = E.canon(node.outer)
        if got != want:
            ok = False
            i, a, b = E.first_diff(got, want)
            print('  ✗ %s %s %s @%d\n     got : %s\n     want: %s' % (page, name, lang, i, a, b))
    if ok and verbose:
        print('  ✓ %s/%s round-trip EN+PT' % (page, name))
    return ir, ve, vp, ok

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('-')]; page = args[0]; sec = args[1] if len(args) > 1 else None
    mod = importlib.import_module('spec_' + page.replace('-', '_'))
    strings, report = {}, {}
    for name, sel, fields in mod.SECTIONS:
        if sec and name != sec: continue
        try:
            ir, ve, vp, ok = run_section(page, name, sel, fields, strings=strings, report=report)
        except E.SpecError as e:
            print('  ! ', e); continue
    if '-v' in sys.argv:
        for r in report.get('literal', []):
            if not sec or r[1] == sec: print('    LIT', r[1], r[2][-50:], '|', r[3][:70])
        for r in report.get('strings', []):
            if not sec or r[1] == sec: print('    STR', r[1], r[2], '|', r[3][:70])
