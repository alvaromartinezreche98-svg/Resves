"""v770 One table for every old address (docs/URL_REDIRECT_MAP.md), written out for each place it can run.

    python3 tools/redirects.py            → deploy/redirects/{htaccess.txt, nginx.conf, redirection-import.csv}
    python3 tools/redirects.py check URL  → asks the live server for each old URL and checks status + target
                                            (single hop, final page 200). Use it on staging and right after launch.

stage.py takes the 301s for the preview's vercel.json from here too, so there is only one list to change.
Rows marked approval=True wait for the client (Q41: live ads still point at them) — they are in the files,
commented out in .htaccess / nginx and listed last in the CSV, so nobody switches them on by accident.
"""
import csv, pathlib, sys, urllib.request, urllib.error

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'deploy' / 'redirects'

# (old path, status, new path or None, why, needs client approval before launch)
TABLE = [
    ('/homepage-pt/',                            301, '/pt/',                          'new PT home under /pt/',                   False),
    ('/politica-de-privacidade/',                301, '/pt/politica-de-privacidade/',  'PT pages live under /pt/',                 False),
    ('/memberships/',                            301, '/membership/',                  'plural spelling of the Memberships page',  False),
    ('/features/',                               301, '/the-space/',                   'Features page is called The space',        False),
    ('/membership-google/',                      301, '/membership/',                  'old Google Ads copy of /membership/',      True),
    ('/promo-google-direct-discount/',           301, '/membership/',                  'expired 20%-for-life offer',               True),
    ('/promo-google-3-for-2-test/',              301, '/membership/',                  'test page of an expired offer',            True),
    ('/promo-meta-direct-discount/',             301, '/membership/',                  'expired offer, Meta Ads version',          True),
    ('/thank-you-page-google-direct-discount/',  301, '/thank-you/visit/',             'old conversion page (check GA4/Ads goals)', True),
    ('/you-are-scheduled/',                      301, '/thank-you/visit/',             'Calendly redirect target (check Calendly)', True),
    ('/wordpress-resources-at-siteground/',      410, None,                            '2018 hosting sample post',                 False),
    ('/category/uncategorized/',                 410, None,                            'empty default archive',                    False),
]


def vercel():
    """the preview: 301s only (Vercel has no 410; those simply 404 there)"""
    return [{'source': a, 'destination': b, 'permanent': True} for a, s, b, _, _ in TABLE if s == 301]


def htaccess():
    out = ['# Resvés — old URLs (tools/redirects.py, docs/URL_REDIRECT_MAP.md). Paste ABOVE the "# BEGIN WordPress" block.',
           '# Lines starting "#APPROVE" wait for the client (live ads use them): remove "#APPROVE " to switch one on.',
           '<IfModule mod_rewrite.c>', 'RewriteEngine On']
    for a, s, b, why, appr in TABLE:
        pat = '^' + a.strip('/') + '/?$'
        rule = f'RewriteRule {pat} {b} [R=301,L]' if s == 301 else f'RewriteRule {pat} - [G,L]'
        out += [f'# {why}', ('#APPROVE ' if appr else '') + rule]
    out.append('</IfModule>')
    return '\n'.join(out) + '\n'


def nginx():
    out = ['# Resvés — old URLs (tools/redirects.py). Inside the server { } block, before the WordPress location /.',
           '# Lines starting "#APPROVE" wait for the client.']
    for a, s, b, why, appr in TABLE:
        rule = f'location ~ ^{a.rstrip("/")}/?$ {{ return {s}{" " + b if b else ""}; }}'
        out += [f'# {why}', ('#APPROVE ' if appr else '') + rule]
    return '\n'.join(out) + '\n'


def redirection_csv(path):
    """Redirection plugin (WordPress) → Tools → Import → CSV: source, target, regex, code"""
    rows = sorted(TABLE, key=lambda r: r[4])
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['source', 'target', 'regex', 'code'])
        for a, s, b, _, appr in rows:
            if appr:
                continue   # the plugin imports everything it is given: approved rows are added by hand (see README)
            w.writerow([a, b or '', 0, s])
    with open(path.with_name('redirection-import-after-approval.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['source', 'target', 'regex', 'code'])
        for a, s, b, _, appr in rows:
            if appr:
                w.writerow([a, b or '', 0, s])


class NoFollow(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def status(url):
    op = urllib.request.build_opener(NoFollow)
    try:
        r = op.open(urllib.request.Request(url, method='GET', headers={'User-Agent': 'resves-redirect-check'}), timeout=20)
        return r.status, None
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get('Location')


def check(base):
    base = base.rstrip('/')
    bad = 0
    for a, s, b, _, appr in TABLE:
        code, loc = status(base + a)
        ok = code == s
        if s == 301 and ok:
            loc = loc or ''
            target = loc if loc.startswith('http') else base + loc
            ok = target.rstrip('/') == (base + b).rstrip('/')
            if ok:
                fin, _ = status(target)
                ok = fin == 200   # single hop: the target answers 200 itself
        mark = 'ok ' if ok else ('-- ' if appr and code == 200 else 'BAD')
        bad += mark == 'BAD'
        print(f'{mark} {a:44} {code} {loc or ""}' + ('   (waits for client approval)' if appr else ''))
    print(f'{len(TABLE)} checked, {bad} wrong')
    return bad


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'check':
        sys.exit(1 if check(sys.argv[2]) else 0)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'htaccess.txt').write_text(htaccess())
    (OUT / 'nginx.conf').write_text(nginx())
    redirection_csv(OUT / 'redirection-import.csv')
    print('wrote', ', '.join(p.name for p in sorted(OUT.iterdir())))
