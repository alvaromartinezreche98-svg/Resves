"""v304 Landing-only publish (default for the deploy clone; LANDING_ONLY=0 stages the whole site again).
Only the offices landing (EN /private-offices/ + PT /pt/escritorios-privados/), the two privacy pages the form's consent
links to, and the 404 are published. On those pages nothing links to a page that isn't there:
- the logo (header + footer) is no longer a link (a plain mark, same look)
- the footer's Explore column (home, memberships, features, about) goes
- "Book a visit" falls back to the page's own quote section (#quote) when the dialog can't open
- links to the landing's own sections stay on the page (#quote)
"""
import re

KEEP = {'private-offices/index.html', 'pt/escritorios-privados/index.html',
        'privacy-policy/index.html', 'pt/politica-de-privacidade/index.html', '404.html'}
REDIRECTS = [('/', '/private-offices/'), ('/pt/', '/pt/escritorios-privados/')] + [
    (p, '/private-offices/') for p in ('/membership/', '/the-space/', '/about/', '/homepage-pt/', '/membership/', '/membership-google/',
                                       '/promo-google-direct-discount/', '/promo-google-3-for-2-test/', '/promo-meta-direct-discount/',
                                       '/thank-you-page-google-direct-discount/', '/you-are-scheduled/', '/wordpress-resources-at-siteground/',
                                       '/category/uncategorized/', '/contact/', '/thank-you/quote/', '/thank-you/visit/')] + [
    (p, '/pt/escritorios-privados/') for p in ('/pt/planos/', '/pt/o-espaco/', '/pt/sobre-nos/', '/pt/contacto/', '/pt/obrigado/proposta/', '/pt/obrigado/visita/')] + [
    ('/politica-de-privacidade/', '/pt/politica-de-privacidade/')]


EXPLORE = {'en': [('offices', 'Private offices'), ('included', "What's included"), ('location', 'Location'), ('quote', 'Get a quote')],
           'pt': [('offices', 'Escritórios privados'), ('included', 'Serviços incluídos'), ('location', 'Localização'), ('quote', 'Pede uma proposta')]}


def explore(html, dest):
    """v319: the footer's Explore column stays (the desktop footer keeps its four columns) but points to this landing's
    own sections, like the header — on the landing itself as #anchors, elsewhere through the landing's address."""
    lang = 'pt' if dest.startswith('pt/') or dest.startswith('politica-de-privacidade') else 'en'
    base = '' if dest in ('private-offices/index.html', 'pt/escritorios-privados/index.html') else ('/pt/escritorios-privados/' if lang == 'pt' else '/private-offices/')
    arrow = '<svg class="fe__go" aria-hidden="true" focusable="false"><use href="#i-arrow"/></svg>'
    items = ''.join(f'\n            <li><a href="{base}#{a}"><span>{t}</span>{arrow}</a></li>' for a, t in EXPLORE[lang])
    return re.sub(r'(<nav class="fe__col"[^>]*>\s*<h2 class="fe__h">[^<]*</h2>\s*<ul>).*?(\s*</ul>)', lambda m: m.group(1) + items + m.group(2), html, count=1, flags=re.S)


NAV = {'en': [('offices', 'Offices'), ('included', "What's included"), ('community', 'Reviews'), ('location', 'Location'), ('faq', 'FAQ')],
       'pt': [('offices', 'Escritórios'), ('included', 'Incluído'), ('community', 'Avaliações'), ('location', 'Localização'), ('faq', 'FAQ')]}


def anchors(html, dest):
    """Client-review preview (2026-12-16): the header menu points to this page's own sections, as in the first
    landing; nothing on the page leads to pages that aren't published (contact fallbacks go to the quote form)."""
    if dest not in ('private-offices/index.html', 'pt/escritorios-privados/index.html'):
        return html
    lang = 'pt' if dest.startswith('pt/') else 'en'
    items = ''.join(f'\n        <li><a href="#{a}">{t}</a></li>' for a, t in NAV[lang])
    html = re.sub(r'(<nav class="lp-nav"[^>]*>\s*<ul>).*?(\s*</ul>)', lambda m: m.group(1) + items + m.group(2), html, count=1, flags=re.S)
    html = re.sub(r'href="/(?:contact|pt/contacto)/"', 'href="#quote"', html)
    # client review copy: no entrance / scroll motion (client email §1: no waiting for content), see landing.css html.no-motion
    html = re.sub(r'<html lang="([^"]+)">', r'<html lang="\1" class="no-motion">', html, count=1)
    html = re.sub(r'(<a class="btn btn--primary btn--sm lp-header__cta") href="[^"]*"', r'\1 href="#quote"', html)
    return html


def apply(html, dest=''):
    html = anchors(html, dest)
    # the logo: a mark, not a link
    def unlink(m):
        tag = m.group(0)
        tag = re.sub(r'\s(href|aria-label)="[^"]*"', '', tag)
        return tag.replace('<a ', '<span ', 1)
    html = re.sub(r'<a class="(?:site-logo|fe__logo)"[^>]*>', unlink, html)
    html = re.sub(r'(<span class="(?:site-logo|fe__logo)"[^>]*>.*?)</a>', r'\1</span>', html, flags=re.S)
    # visit / quote fallbacks stay on the page
    html = re.sub(r'href="/(?:pt/)?#contact"', 'href="#quote"', html)
    html = html.replace('href="/private-offices/#quote"', 'href="#quote"').replace('href="/pt/escritorios-privados/#quote"', 'href="#quote"')
    # the footer's Explore column: this landing's own sections (v319; it was removed in v304)
    html = explore(html, dest)
    # any other link to a page that isn't published goes to the landing in its language
    pub = ('/private-offices/', '/pt/escritorios-privados/', '/privacy-policy/', '/pt/politica-de-privacidade/')
    def remap(m):
        u = m.group(1)
        if u.startswith(('/img/', '/assets/', '/fonts/', '/design-system/')) or u.split('#')[0] in pub or u.startswith('#'):
            return m.group(0)
        return 'href="' + ('/pt/escritorios-privados/' if u.startswith('/pt/') else '/private-offices/') + '"'
    html = re.sub(r'href="(/[^"]*)"', remap, html)
    return html
