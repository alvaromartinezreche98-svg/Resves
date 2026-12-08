"""v770 Pre-launch SEO check of a staged build against docs/SEO_ARCHITECTURE.md.

    python3 tools/check_seo.py /home/coder/resves-preview

Per page: title (≤ 60 chars, brand last) · meta description (≈ 120–160) · exactly one H1 · canonical = own clean URL ·
hreflang en / pt-PT / x-default with return links (indexable pages only) · robots per page type (§4) · og:title,
og:description, og:image that exists · JSON-LD parses · images with no alt attribute · sitemap = indexable pages.
Exit code 1 when an ERROR is found; WARN lines are for review.
"""
import json, pathlib, re, sys
from html import unescape

SITE = 'https://resvescowork.pt'
NOINDEX = re.compile(r'^/(404\.html|thank-you/|pt/obrigado/|blog/|pt/blog/)')   # §4: thank-you, 404, blog until 3 real posts


def url_of(rel):
    return '/404.html' if rel == '404.html' else '/' + rel[:-len('index.html')]


def main(root):
    root = pathlib.Path(root)
    pages = {url_of(str(p.relative_to(root))): p.read_text() for p in sorted(root.rglob('*.html'))
             if p.name in ('index.html', '404.html') and not any(x in p.parts for x in ('assets', 'design-system'))}
    errors = warns = 0
    hreflang = {}

    def say(level, u, msg):
        nonlocal errors, warns
        errors += level == 'ERROR'
        warns += level == 'WARN'
        print(f'{level:5} {u:52} {msg}')

    for u, h in pages.items():
        head = h[:h.find('</head>')]
        title = unescape((re.search(r'<title>(.*?)</title>', head, re.S) or [None, ''])[1]).strip()
        desc = unescape((re.search(r'<meta name="description" content="([^"]*)"', head) or [None, ''])[1])
        robots = (re.search(r'<meta name="robots" content="([^"]*)"', head) or [None, ''])[1]
        noindex = 'noindex' in robots
        if not title:
            say('ERROR', u, 'no <title>')
        elif len(title) > 62:
            say('WARN', u, f'title {len(title)} chars: {title}')
        elif 'Resvés' not in title and u != '/404.html':
            say('WARN', u, f'title without the brand: {title}')
        if not desc and not noindex:
            say('ERROR', u, 'no meta description')
        elif desc and not 110 <= len(desc) <= 165 and not noindex:
            say('WARN', u, f'description {len(desc)} chars')
        body = re.sub(r'<template.*?</template>', '', h, flags=re.S)
        def shown(m):   # the 404 keeps its PT copy in a hidden block for /pt/ addresses: not a second H1
            tag = body[body.rfind('<div', 0, m.start()):m.start()]
            return not re.match(r'<div[^>]*\shidden[\s>]', tag)
        h1 = sum(1 for m in re.finditer(r'<h1\b', body) if shown(m))
        if h1 != 1:
            say('ERROR', u, f'{h1} <h1>')
        should_noindex = bool(NOINDEX.match(u))
        if should_noindex != noindex:
            say('ERROR', u, f'robots "{robots or "(none)"}" but SEO rule says {"noindex" if should_noindex else "index"}')
        canon = (re.search(r'<link rel="canonical" href="([^"]*)"', head) or [None, ''])[1]
        if not noindex and canon != SITE + u:
            say('ERROR', u, f'canonical {canon or "(none)"}')
        alts = dict((l, hr) for hr, l in re.findall(r'<link rel="alternate" href="([^"]*)" hreflang="([^"]*)"', head))
        alts.update(dict(re.findall(r'<link rel="alternate" hreflang="([^"]*)" href="([^"]*)"', head)))
        if noindex and alts:
            say('WARN', u, 'hreflang on a noindex page')
        if not noindex:
            if set(alts) != {'en', 'pt-PT', 'x-default'}:
                say('ERROR', u, f'hreflang set {sorted(alts)}')
            hreflang[u] = alts
        for p in ('og:title', 'og:description', 'og:image'):
            if f'property="{p}"' not in head and not noindex:
                say('ERROR', u, f'no {p}')
        og = re.search(r'property="og:image" content="([^"]*)"', head)
        if og and og.group(1).startswith(SITE) and not (root / og.group(1)[len(SITE) + 1:]).exists():
            say('ERROR', u, f'og:image file missing: {og.group(1)}')
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
            try:
                json.loads(block)
            except ValueError as e:
                say('ERROR', u, f'JSON-LD does not parse: {e}')
        noalt = [m for m in re.findall(r'<img\b[^>]*>', body) if not re.search(r'\salt=', m)]
        if noalt:
            say('ERROR', u, f'{len(noalt)} <img> without alt')
    for u, alts in hreflang.items():   # return links: the twin lists this page back
        for lang, href in alts.items():
            twin = href.replace(SITE, '')
            if twin in hreflang and SITE + u not in hreflang[twin].values():
                say('ERROR', u, f'{lang} twin {twin} does not link back')
            elif twin not in pages:
                say('ERROR', u, f'{lang} → {twin} is not a page')
    sm = root / 'sitemap.xml'
    if sm.exists():
        locs = {l.replace(SITE, '') for l in re.findall(r'<loc>([^<]*)</loc>', sm.read_text())}
        for u in sorted(set(hreflang) - locs):
            say('ERROR', u, 'indexable but not in sitemap.xml')
        for u in sorted(locs - set(hreflang)):
            say('ERROR', u, 'in sitemap.xml but not indexable')
    print(f'{len(pages)} pages · {errors} error(s) · {warns} warning(s)')
    return errors


if __name__ == '__main__':
    sys.exit(1 if main(sys.argv[1] if len(sys.argv) > 1 else '/home/coder/resves-preview') else 0)
