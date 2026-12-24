"""Stages the offices landing for hosting with its real addresses:
  /  /pt/  (homepage)   /private-offices/ (EN)   /pt/escritorios-privados/ (PT)
Only the files the two pages use are copied. The two hero video slides (preview cut of the old site video, people on screen: consent Q27 pending)
are replaced by two photos, so the hero keeps four slides.

usage: python3 tools/make_pt.py && python3 tools/stage.py <out-dir>
"""
import json, pathlib, re, shutil, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import eyebrow, motion, objects, chrome
STAMP = time.strftime('%Y%m%d%H%M')

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ROOT / 'pages'

def absolutise(html, depth):
    up = '../' * depth
    html = html.replace(f'"{up}../design-system/', '"/design-system/').replace(f'"{up}assets/', '"/assets/')
    html = re.sub(rf'(?<=["\s,]){re.escape(up)}img/', '/img/', html)
    return html

# the two video slides become photo slides, so the hero keeps its four slides
STAND_IN = [
    ('lounge-window-plants', {'en': 'Lounge by the street window in Campo de Ourique, with plants, a grey sofa and yellow cushions',
                              'pt': 'Sala de estar junto à montra, em Campo de Ourique, com plantas, sofá cinzento e almofadas amarelas'}),
    ('meeting-room', {'en': 'Meeting room with a long table and chairs, where workshops and gatherings take place',
                      'pt': 'Sala de reunião com mesa comprida e cadeiras, onde decorrem workshops e encontros'}),
]

def drop_videos(html):
    lang = 'pt' if 'lang="pt-PT"' in html[:200] else 'en'
    vids = list(re.finditer(r'<div class="hs hs--video[^"]*"[^>]*><video[^>]*></video></div>', html))
    for m, (name, alt) in reversed(list(zip(vids, STAND_IN))):
        on = ' is-on' if 'is-on' in m.group(0) else ''
        slide = (f'<div class="hs{on}" data-hs data-duration="4"><img src="/img/{name}-1600.webp" srcset="/img/{name}-800.webp 800w, '
                 f'/img/{name}-1600.webp 1600w" sizes="100vw" width="1600" height="1067" alt="{alt[lang]}" decoding="async"></div>')
        html = html[:m.start()] + slide + html[m.end():]
    return html


def minify_css(css):
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    css = re.sub(r'\s+', ' ', css)
    css = re.sub(r'\s*([{};,>])\s*', r'\1', css)   # not ':' (descendant ' :is' must keep its space)
    return css.replace(';}', '}').strip()

CSS_ORDER = ['design-system/tokens.css', 'design-system/base.css', 'design-system/components.css', 'pages/assets/site.css', 'pages/assets/home.css', 'pages/assets/landing.css']

def build_css(out):
    """one minified stylesheet (5 render-blocking requests → 1)"""
    css = '\n'.join(minify_css((ROOT / f).read_text()) for f in CSS_ORDER)
    # 2026-12-20 (user: the 1.8 MB stylesheet): the specificity chains ':root:root:root…' (≈760 KB) become '.r.r.r…' —
    # the same specificity per step (one pseudo-class = one class), every page's <html> carries class "r"
    # (concept_v2.apply), so the cascade is unchanged; a single ':root' (the token blocks) stays as it is
    css = re.sub(r'(?::root){2,}', lambda m: '.r' * (len(m.group(0)) // 5), css)
    (out / 'assets').mkdir(parents=True, exist_ok=True)
    (out / 'assets' / f'app.{STAMP}.css').write_text(css)
    return f'/assets/app.{STAMP}.css'

def perf_head(html, css_href):
    """self-hosted fonts (no Google request, no third-party IP transfer), one stylesheet, deferred scripts"""
    html = re.sub(r'<link rel="preconnect" href="https://fonts\.(googleapis|gstatic)\.com"[^>]*>\n?', '', html)
    fonts = (ROOT / 'pages' / 'fonts' / 'fonts.css').read_text()
    pre = ''.join(f'<link rel="preload" as="font" type="font/woff2" href="/fonts/{n}" crossorigin>\n'
                  for n in ('ptsans-400-latin.woff2', 'ptsans-700-latin.woff2'))
    html = re.sub(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/[^"]*">\n?', pre + '<style>' + minify_css(fonts) + '</style>\n', html)
    links = re.findall(r'<link rel="stylesheet" href="/(?:design-system|assets)/[^"]+">\n?', html)
    if links:
        html = html.replace(links[0], f'<link rel="stylesheet" href="{css_href}">\n', 1)
        for l in links[1:]: html = html.replace(l, '', 1)
    html = re.sub(r'<script src="(/[^"]+)"></script>', r'<script src="\1" defer></script>', html)
    return html

def main(out):
    import subprocess
    if subprocess.run([sys.executable, str(ROOT / 'tools' / 'check_tokens.py')]).returncode:
        sys.exit('stage: fix the token check first')
    out = pathlib.Path(out)
    if out.exists():
        for p in out.iterdir():
            if p.name not in ('.git', 'vercel.json'):
                shutil.rmtree(p) if p.is_dir() else p.unlink()
    out.mkdir(parents=True, exist_ok=True)
    pages = {'index.html': (PAGES / 'home.html', 0),
             'pt/index.html': (PAGES / 'pt' / 'home.html', 1),
             'private-offices/index.html': (PAGES / 'private-offices.html', 0),
             'pt/escritorios-privados/index.html': (PAGES / 'pt' / 'escritorios-privados.html', 1),
             '404.html': (PAGES / '404.html', 0)}
    sys.path.insert(0, str(ROOT / 'tools'))
    import make_pages
    import make_site
    import short_copy
    import quote_dialog
    import po_flow
    import hero_merge
    import heading_marker
    import features
    import btn_label
    import rating_card
    import brand_icons
    import speed
    import content_fix
    for dest, name in make_site.ROUTES.items():
        pages[dest] = (PAGES / name, 0)
    import make_blog   # v593 the blog (noindex, out of the menus until three real posts)
    for dest, name in make_blog.ROUTES.items():
        pages[dest] = (PAGES / name, 0)
    for dest, name in make_pages.ROUTES.items():
        pages[dest] = (PAGES / name, 0)   # these already use absolute paths   # Vercel serves /404.html for every missing URL, with status 404
    import os, landing_only, redirects, integrations   # v304: landing-only publish unless LANDING_ONLY=0
    only = os.environ.get('LANDING_ONLY', '1') != '0'
    if only:   # the home pages still pass through chrome (they give every page its header/footer) but aren't written
        pages = {d: v for d, v in pages.items() if d in landing_only.KEEP or d in ('index.html', 'pt/index.html')}
    used = set()
    css_href = build_css(out)
    for dest, (src, depth) in pages.items():
        html = absolutise(src.read_text(), depth)
        html = content_fix.early(html, dest)             # v577: audited copy + shorter headings/lines (5 main pages)
        html = re.sub(r'\?v=\d+', '?v=' + STAMP, html)   # new stamp each stage: no stale CSS/JS
        html = perf_head(html, css_href)
        html = eyebrow.apply(html)                       # eyebrow v2: the label as a title
        html = motion.apply(html)                        # motion system: data-m entrance roles
        html = objects.apply(html, dest)                 # v98 object system: the workspace objects in their arches
        html = chrome.apply(html, dest)                  # v117: one header and one footer on every page
        if dest in ('contact/index.html', 'pt/contacto/index.html'):   # v325: the header/footer "Book a visit" scroll to the page's own form
            html = re.sub(r'href="[^"]*#contact" data-open-dialog="visit" data-plan="[^"]*"', 'href="#book"', html)
        if only and dest not in landing_only.KEEP:
            continue
        if dest in ('index.html', 'pt/index.html'):   # v649: no Get in touch section on the homepage (on request)
            html = re.sub(r'\s*<!-- =+ 07 · Contact.*?-->', '', html, count=1, flags=re.S)
            html = re.sub(r'\s*<section class="section ct[^"]*" id="contact".*?</section>', '', html, count=1, flags=re.S)
        # v649: the homepage has no Get in touch section any more: every "/#contact" fallback goes to the Contact page
        html = html.replace('href="/pt/#contact"', 'href="/pt/contacto/"').replace('href="/#contact"', 'href="/contact/"')
        html = po_flow.apply(html, dest)                 # v712: offices + Location out of the pinned stage
        html = quote_dialog.apply(html, dest)            # v657: Request a quote opens its own pop-up
        html = quote_dialog.page_form(html, dest)        # v666: the offices quote form like the Contact form
        html = short_copy.apply(html, dest)              # v227: offices page short copy (SHORT = False → client copy)
        html = features.apply(html, dest)                # v260: What's included = 3 × 5 features, line icons on cream circles
        html = heading_marker.apply(html, dest)          # v229: offices section titles: one size, marker reveal
        html = heading_marker.home(html, dest)           # v502: the homepage's section titles the same way
        html = hero_merge.apply(html, dest)              # Dec 2026: hero + introduction in one hero; offices right after it (after features: it looks for the offices after What's included)
        html = btn_label.apply(html)                     # v232: button labels in a span (hover arrow)
        html = rating_card.apply(html)                   # v249: the Google rating card, short, with the G mark
        html = brand_icons.apply(html)                   # v282: contact + footer icons in the client's icon family
        html = speed.apply(html)                         # v283: the intro photo only loads when the intro plays
        if '<!--lost-scene-->' in html:   # v591 the 404's drawing
            import lost_scene; html = html.replace('<!--lost-scene-->', lost_scene.scene_404())
        html = content_fix.late(html, dest)              # v577: head — og:title, meta descriptions, share image, JSON-LD
        # v831: the opening hero clip starts downloading while the page is still being read — its two cuts as <source>s
        # picked by media query (phones the light 640 one), so no script (which waits for the stylesheet) is needed
        def _srcs(m):
            tag, inner = m.group(1), m.group(2)
            sm = re.search(r'data-src-sm="([^"]+)"', tag); full = re.search(r'data-src-mp4="([^"]+)"', tag)
            if not full: return m.group(0)
            srcs = (f'<source src="{sm.group(1)}" type="video/mp4" media="(max-width: 759px)">' if sm else '') + f'<source src="{full.group(1)}" type="video/mp4">'
            tag = tag.replace('<video ', '<video autoplay ', 1)   # plays as soon as it can, without waiting for landing.js
            return tag + srcs + inner + '</video>'
        html = re.sub(r'(?<=<div class="hs hs--video is-on")([^>]*>)', lambda m: m.group(1), html, count=1)
        html = re.sub(r'(<video\b[^>]*data-src-mp4="[^"]+"[^>]*>)(.*?)</video>(?=</div>)', lambda m: _srcs(m) if '<source' not in m.group(2) else m.group(0), html, count=1, flags=re.S) if 'hs hs--video is-on' in html else html
        html = html.replace('class="mj__film" data-mj-film><video aria-hidden="true" muted loop playsinline autoplay preload="metadata"', 'class="mj__film" data-mj-film><video aria-hidden="true" muted loop playsinline autoplay preload="auto"')   # v831 Memberships hero film: fetched at once
        html = integrations.apply(html, dest, STAMP)     # v770 launch switches (content/integrations.json) + track.js
        if only:
            html = landing_only.apply(html, dest)        # v304: no links to pages that aren't published
        if '../' in re.sub(r'<!--.*?-->', '', html, flags=re.S):
            sys.exit(f'{dest}: relative path or video left')
        used |= set(re.findall(r'"/((?:img|assets|design-system|fonts)/[^"?\s]+)', html))
        used |= set(re.findall(r'/(fonts/[\w.-]+\.woff2)', (ROOT / 'pages' / 'fonts' / 'fonts.css').read_text()))
        used |= set(re.findall(r'/(img/[\w./-]+\.(?:webp|png|svg|jpg|mp4))', html))
        (out / dest).parent.mkdir(parents=True, exist_ok=True)
        if hero_merge.PAGES.get(dest):                   # Dec 2026: the visit pop-up's office list, added late, gets the Hub names too
            html = hero_merge.hub_names(html)
        import cta_v2; html = cta_v2.apply(html, dest)   # Dec 2026 §9: one CTA system, short campaign forms, phone bar, no footer banner
        import copy_v3; html = copy_v3.apply(html, dest)   # Dec 2026: final copy — PT "tu", natural EU-PT, shorter EN/PT
        import hero_deck; html = hero_deck.apply(html, dest)   # Dec 2026: hero key-facts box hangs from the hero bottom, outside it
        if os.environ.get('LANDING_ONLY', '1') != '0': html = landing_only.anchors(html, dest)   # preview: late steps add links too (quote bar)
        import head_reveal; html = head_reveal.apply(html)   # Dec 2026: eyebrow → title → description, one wave per section head
        import pt_tu; html = pt_tu.apply(html, dest)   # 2026-12-17: the PT site speaks "tu" everywhere (client)
        import copy_site; html = copy_site.apply(html, dest)   # 2026-12-18: copy concise + the same in EN and PT (client point 10)
        import concept_v2; html = concept_v2.apply(html, dest)   # 2026-12-19/20: homepage offices intro + concept (the homepages are finished in concept_v2.finish, after the offices pages)
        used |= set(re.findall(r'"/((?:img|assets|design-system|fonts)/[^"?\s]+)', html)) | set(re.findall(r'/(img/[\w./-]+\.(?:webp|png|svg|jpg|mp4))', html))   # assets the late steps add
        (out / dest).write_text(html)
    import concept_v2; used |= concept_v2.finish(out)   # the homepages need the built offices pages (chrome.py needs the homepages first)
    import content_audit; content_audit.apply(out, strict=not only)   # 2026-12-22: content audit vs client email + questionnaires (last word on copy)
    import client_answers; client_answers.apply(out, strict=not only)   # 2026-12-24: client answers email (notice, bills, meeting room, team space, office texts)
    import cta_pages; used |= cta_pages.apply(out)   # 2026-12-24: the final call per page (line, text, photo); none on Contact
    import design_unify; design_unify.apply(out)   # 2026-12-24: one coral word per title (design review)
    used |= {'assets/vendor/gsap.min.js', 'assets/vendor/MorphSVGPlugin.min.js'}   # loaded by the <head> intro script
    for rel in sorted(used):
        src = (PAGES / rel) if not rel.startswith('design-system/') else (ROOT / rel)
        if rel == css_href.lstrip('/'):
            continue
        if not src.exists():
            sys.exit(f'missing asset {rel}')
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, out / rel)
    (out / 'vercel.json').write_text(json.dumps({
        'trailingSlash': True,
        # old addresses → new pages (content map "نقشه‌ی ریدایرکت"; 301 = permanent)
        'redirects': [{'source': a, 'destination': b, 'permanent': False} for a, b in landing_only.REDIRECTS] if only else redirects.vercel(),   # v770 one table: tools/redirects.py
        'headers': [{'source': '/(.*)', 'headers': [{'key': 'X-Robots-Tag', 'value': 'noindex, nofollow'}]},
                    {'source': '/', 'headers': [{'key': 'Cache-Control', 'value': 'no-cache'}]},
                    {'source': '/(private-offices|membership|the-space|about|contact|privacy-policy|politica-de-privacidade|thank-you|blog|pt)/(.*)', 'headers': [{'key': 'Cache-Control', 'value': 'no-cache'}]},
                    {'source': '/404.html', 'headers': [{'key': 'Cache-Control', 'value': 'no-cache'}]},   # v748: blog + 404 revalidate too (they were cached by browser heuristics)
                    {'source': '/(assets|design-system|fonts)/(.*)', 'headers': [{'key': 'Cache-Control', 'value': 'public, max-age=31536000, immutable'}]},
                    {'source': '/img/(.*)', 'headers': [{'key': 'Cache-Control', 'value': 'public, max-age=604800, stale-while-revalidate=86400'}]}],
    }, indent=2) + '\n')
    prod = os.environ.get('PROD') == '1'   # v770 PROD=1: the launch build — crawlable, no blanket noindex header
    if prod:
        (out / 'robots.txt').write_text('User-agent: *\nAllow: /\n\nSitemap: https://resvescowork.pt/sitemap.xml\n')
        vj = json.loads((out / 'vercel.json').read_text())
        vj['headers'] = [h for h in vj['headers'] if not any(x['key'] == 'X-Robots-Tag' for x in h['headers'])]
        (out / 'vercel.json').write_text(json.dumps(vj, indent=2) + '\n')
    else:
        (out / 'robots.txt').write_text('User-agent: *\nDisallow: /\n')   # preview
    def alt(en, pt):
        return ''.join(f'<xhtml:link rel="alternate" hreflang="{h}" href="https://resvescowork.pt{u}"/>' for h, u in (('en', en), ('pt-PT', pt), ('x-default', en)))
    pairs = [('/private-offices/', '/pt/escritorios-privados/')] if only else [('/', '/pt/'), ('/private-offices/', '/pt/escritorios-privados/'), ('/membership/', '/pt/planos/'), ('/the-space/', '/pt/o-espaco/'), ('/about/', '/pt/sobre-nos/'), ('/contact/', '/pt/contacto/'), ('/privacy-policy/', '/pt/politica-de-privacidade/')]
    (out / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + ''.join(f'<url><loc>https://resvescowork.pt{u}</loc><lastmod>{time.strftime("%Y-%m-%d")}</lastmod>{alt(en, pt)}</url>\n' for en, pt in pairs for u in (en, pt))
        + '</urlset>\n')
    # v283 speed pass: dead CSS selectors out, CSS + JS minified, the variable router's table (tools/optimize.mjs)
    opt = ROOT / 'tools' / 'optimize.mjs'
    if (ROOT / 'tools' / 'node_modules' / 'esbuild').exists():
        r = subprocess.run(['node', str(opt), str(out)], capture_output=True, text=True)
        if r.returncode:
            sys.exit('optimize failed:\n' + r.stderr)
        print(r.stdout.strip())
    else:
        print('optimize: skipped (run npm install in tools/)')
    print(f'staged {len(pages)} pages + {len(used)} assets in {out}')

if __name__ == '__main__':
    main(sys.argv[1])
