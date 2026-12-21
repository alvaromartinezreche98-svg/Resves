import sys, dom, engine as E, spec_chrome as C
P = '/home/coder/resves-preview'
def load(k):
    en, pt = E.PAGES[k]
    return dom.parse(open(P + en + 'index.html').read()).one('body'), dom.parse(open(P + pt + 'index.html').read()).one('body')

def build(strings, report):
    out = {}
    for name, sel, fields, pages, src in C.PARTS:
        A, B = load(src)
        E.CURRENT['page'] = src
        ctx = E.Ctx(src, name, strings, report, chrome=True)
        out[name] = E.build(fields, A.one(sel), B.one(sel), ctx)
    return out

def verify(built, strings):
    ok = True
    for name, sel, fields, pages, src in C.PARTS:
        ir, ve, vp = built[name]
        bad = []
        for k in pages:
            A2, B2 = load(k)
            E.CURRENT['page'] = k
            for lang, node, v in (('en', A2.one(sel), ve), ('pt', B2.one(sel), vp)):
                got, want = E.canon(E.render(ir, v, lang, strings)), E.canon(node.outer)
                if got != want:
                    i, a, b = E.first_diff(got, want)
                    bad.append('%s %s @%d\n       got : %s\n       want: %s' % (k, lang, i, a, b))
        print(('  ✓ %s (%d pages × EN+PT)' % (name, len(pages))) if not bad else '  ✗ %s\n     %s' % (name, '\n     '.join(bad[:3])))
        ok = ok and not bad
    E.CURRENT['page'] = 'home'
    return ok

if __name__ == '__main__':
    strings, report = {}, {}
    verify(build(strings, report), strings)
    for c in E.CONFLICTS: print('   CONFLICT', c)
    if '-v' in sys.argv:
        for r in report.get('literal', []): print('    LIT', r[1], r[2][-50:], '|', r[3][:70])
