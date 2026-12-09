"""One header and one footer on every page (v117, on request) — applied at build by tools/stage.py.

The homepage (EN / PT) is the source: its header (logo · Private offices · Memberships · Features · About &
community · EN|PT pill · Book a visit) and its footer (the compact dark one: call card, four columns, legal bar,
watermark — no film). Every other page gets exactly those, with only what must differ per page:
  · the EN|PT links point to the page's own twin (taken from the page before it is replaced)
  · the current page is marked in the header and footer navigation (aria-current="page")
The small pages (404, privacy, thank-you) had their own bar and one-line footer and load no script: they get the
same header in its settled (stuck, veiled) state and the same footer, plus the icon sprite it uses.
"""
import re

HEADER = re.compile(r'<header class="lp-header"[^>]*>.*?</header>', re.S)
FOOTER = re.compile(r'<footer class="fe[ "][^>]*>.*?</footer>', re.S)
LANG = re.compile(r'<nav class="lang" aria-label="(?:Language|Idioma)">.*?</nav>', re.S)
SPRITE = re.compile(r'<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">.*?</symbol>\s*</svg>', re.S)

canon = {}


def clean_footer(f):
    f = re.sub(r'\s*<div class="fe__bg" aria-hidden="true">.*?</div>', '', f, count=1, flags=re.S)
    f = re.sub(r'\s*<nav class="lang"[^>]*>.*?</nav>', '', f, count=1, flags=re.S)
    # v789 phones: the OSM credit shortens to "© OpenStreetMap" (OSM's own short form) so the links fit one line; full text for screen readers
    f = f.replace('rel="noopener">Map data © OpenStreetMap contributors</a>',
                  'rel="noopener" aria-label="Map data © OpenStreetMap contributors"><span class="fe__xs">Map data </span>© OpenStreetMap<span class="fe__xs"> contributors</span></a>')
    f = f.replace('rel="noopener">Dados do mapa © colaboradores do OpenStreetMap</a>',
                  'rel="noopener" aria-label="Dados do mapa © colaboradores do OpenStreetMap"><span class="fe__xs">Dados do mapa </span>© <span class="fe__xs">colaboradores do </span>OpenStreetMap</a>')   # v142: no language switch in the footer (the header has it)
    if 'fe--clean' not in f:
        f = f.replace('<footer class="fe on-dark"', '<footer class="fe on-dark fe--clean"', 1)
    return f


def mark_current(block, path):
    """aria-current="page" on the link to this page — only in the site navigation (header nav, footer Explore)"""
    def nav(m):
        n = re.sub(r' aria-current="page"', '', m.group(0))
        return re.sub(r'(<a href="%s")' % re.escape(path), r'\1 aria-current="page"', n)
    return re.sub(r'<nav class="(?:lp-nav|fe__col)"[^>]*>.*?</nav>', nav, block, flags=re.S)


def lang_of(dest):
    return 'pt' if dest.startswith('pt/') or dest in ('pt/politica-de-privacidade/index.html',) or '/obrigado/' in '/' + dest else 'en'


BURGER = ('<button class="lp-burger" type="button" aria-expanded="false" aria-controls="lp-menu" data-lp-burger>'
          '<span class="visually-hidden" data-open="{o}" data-close="{c}">{o}</span><i aria-hidden="true"></i><i aria-hidden="true"></i></button>')


def add_burger(html, lang):
    """v163: phones/tablets — a menu button in the header (the nav opens as a drawer); added once on every page"""
    if 'data-lp-burger' in html:
        return html
    o, c = ('Open menu', 'Close menu') if lang == 'en' else ('Abrir menu', 'Fechar menu')
    html = html.replace('<nav class="lp-nav" aria-label=', '<nav class="lp-nav" id="lp-menu" aria-label=', 1)
    return re.sub(r'(<a class="btn btn--primary btn--sm lp-header__cta"[^>]*>.*?</a>)', lambda m: m.group(1) + '\n      ' + BURGER.format(o=o, c=c), html, count=1, flags=re.S)


def apply(html, dest):
    lang = lang_of(dest)
    # v253 footer line, shortened on request (every page; the client's sentence stays in the sources)
    html = html.replace('<p class="fe__desc">We are centrally located on a quiet street of Campo de Ourique, just a 5-minute walk from the buzzing Rato, the beautiful Estrela Park and various great restaurants.</p>',
                        '<p class="fe__desc">A quiet street in Campo de Ourique, 5 minutes from Rato.</p>')
    html = html.replace('<p class="fe__desc">Encontramo-nos no centro de Lisboa, numa zona calma em Campo de Ourique, apenas a 5 minutos do Largo do Rato, do belíssimo Jardim da Estrela e de diversos locais de interesse.</p>',
                        '<p class="fe__desc">Uma rua calma em Campo de Ourique, a 5 minutos do Rato.</p>')
    if lang == 'pt':   # v225: the Portuguese logo leads to the Portuguese home
        html = html.replace('class="site-logo" href="/"', 'class="site-logo" href="/pt/"').replace('class="fe__logo" href="/"', 'class="fe__logo" href="/pt/"')
    html = add_burger(html, lang)
    if dest in ('index.html', 'pt/index.html'):
        html = FOOTER.sub(lambda m: clean_footer(m.group(0)), html, count=1)
        canon[lang] = {'header': HEADER.search(html).group(0), 'footer': FOOTER.search(html).group(0), 'sprite': SPRITE.search(html).group(0)}
        return html
    c = canon.get(lang)
    if not c:
        return html
    path = '/' + dest[:-len('index.html')] if dest.endswith('index.html') else '/' + dest
    own_lang = LANG.search(html)
    header, footer = c['header'], c['footer']
    if own_lang:
        header = LANG.sub(lambda m: own_lang.group(0), header, count=1)
        fl = re.search(r'<nav class="lang" aria-label="([^"]*)">.*?</nav>', footer[footer.find('fe__legal'):], re.S)
        if fl:
            footer = footer.replace(fl.group(0), re.sub(r'aria-label="[^"]*"', f'aria-label="{fl.group(1)}"', own_lang.group(0), count=1), 1)
    header, footer = mark_current(header, path), mark_current(footer, path)
    if HEADER.search(html):
        html = HEADER.sub(lambda m: header, html, count=1)   # v715: the offices page takes the site's header too (on request; was its own landing header)
        if dest in ('private-offices/index.html', 'pt/escritorios-privados/index.html'):
            html = html.replace('data-open-dialog="visit" data-plan="coworking"', 'data-open-dialog="visit" data-plan="private-office"', 1)
        if dest == 'pt/escritorios-privados/index.html':   # v225: the offices copy is formal (o seu); the shared footer is written in tu (K13/Q35)
            footer = footer.replace('>O teu <', '>O seu <', 1).replace('>Marca uma visita<', '>Marque uma visita<')
        if dest in ('private-offices/index.html', 'pt/escritorios-privados/index.html'):   # v225: Book a visit from the offices page asks about an office
            footer = footer.replace('data-plan="coworking"', 'data-plan="private-office"')
        own = re.search(r'<div class="fe__invite" id="contact">.*?(?=<div class="fe__foot">)', html, re.S)   # v354: an inner page's final CTA carries its visit block
        if own:
            footer = re.sub(r'<div class="fe__invite">.*?(?=<div class="fe__foot">)', lambda m: own.group(0), footer, count=1, flags=re.S)
        html = FOOTER.sub(lambda m: footer, html, count=1)
    else:   # the small pages: settled header, same footer, the sprite they need
        html = re.sub(r'<header class="nf__bar">.*?</header>', lambda m: header.replace('class="lp-header"', 'class="lp-header is-stuck is-veiled lp-header--static"', 1), html, count=1, flags=re.S)
        if dest == '404.html':   # v118: the 404 is one screen — no footer; the Portuguese header waits in a template
            html = re.sub(r'\s*<footer class="nf__foot">.*?</footer>', '', html, count=1, flags=re.S)
            pt = canon.get('pt')
            if pt:
                pth = pt['header'].replace('class="lp-header"', 'class="lp-header is-stuck is-veiled lp-header--static"', 1)
                html = html.replace('</main>', '</main>\n<template data-nf-header="pt">' + pth + '</template>', 1)
        else:
            html = re.sub(r'<footer class="nf__foot">.*?</footer>', lambda m: footer, html, count=1, flags=re.S)
        html = SPRITE.sub('', html)
        # v163: the small pages load no script — a few lines open the header drawer on phones
        # v807: only where landing.js is absent (both together toggled the drawer twice per tap: open → closed)
        html = html.replace('</body>', """<script>(function(){var h=document.querySelector('[data-lp-header]');if(!h||document.querySelector('script[src*="/landing.js"]'))return;var b=h.querySelector('[data-lp-burger]'),n=h.querySelector('#lp-menu'),l=h.querySelector('.lp-header__end > .lang'),e=h.querySelector('.lp-header__end');if(!b||!n)return;var m=matchMedia('(max-width: 1199px)'),t=b.querySelector('.visually-hidden');function p(){}function s(o){h.classList.toggle('is-open',o);document.documentElement.classList.toggle('lp-menu-open',o);b.setAttribute('aria-expanded',String(o));t.textContent=o?t.dataset.close:t.dataset.open}b.addEventListener('click',function(){s(!h.classList.contains('is-open'))});document.addEventListener('keydown',function(k){if(k.key==='Escape')s(false)});m.addEventListener('change',function(){p();if(!m.matches)s(false)});p()})();</script>
</body>""", 1)
        html = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + '\n' + c['sprite'], html, count=1)
    return html
