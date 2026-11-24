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
        'privacy-policy/index.html', 'politica-de-privacidade/index.html', '404.html'}
REDIRECTS = [('/', '/private-offices/'), ('/pt/', '/pt/escritorios-privados/')] + [
    (p, '/private-offices/') for p in ('/memberships/', '/features/', '/about/', '/homepage-pt/', '/membership/', '/membership-google/',
                                       '/promo-google-direct-discount/', '/promo-google-3-for-2-test/', '/promo-meta-direct-discount/',
                                       '/thank-you-page-google-direct-discount/', '/you-are-scheduled/', '/wordpress-resources-at-siteground/',
                                       '/category/uncategorized/', '/contact/', '/thank-you/quote/', '/thank-you/visit/')] + [
    (p, '/pt/escritorios-privados/') for p in ('/pt/planos/', '/pt/o-espaco/', '/pt/sobre-nos/', '/pt/contacto/', '/pt/obrigado/proposta/', '/pt/obrigado/visita/')] + [
    ('/pt/politica-de-privacidade/', '/politica-de-privacidade/')]


def apply(html):
    # the logo: a mark, not a link
    def unlink(m):
        tag = m.group(0)
        tag = re.sub(r'\s(href|aria-label)="[^"]*"', '', tag)
        return tag.replace('<a ', '<span ', 1)
    html = re.sub(r'<a class="(?:site-logo|fe__logo)"[^>]*>', unlink, html)
    html = re.sub(r'(<span class="(?:site-logo|fe__logo)"[^>]*>.*?)</a>', r'\1</span>', html, flags=re.S)
    # the footer's Explore column
    html = re.sub(r'\s*<nav class="fe__col"[^>]*>.*?</nav>', '', html, count=1, flags=re.S)
    # visit / quote fallbacks stay on the page
    html = re.sub(r'href="/(?:pt/)?#contact"', 'href="#quote"', html)
    html = html.replace('href="/private-offices/#quote"', 'href="#quote"').replace('href="/pt/escritorios-privados/#quote"', 'href="#quote"')
    # any other link to a page that isn't published goes to the landing in its language
    pub = ('/private-offices/', '/pt/escritorios-privados/', '/privacy-policy/', '/politica-de-privacidade/')
    def remap(m):
        u = m.group(1)
        if u.startswith(('/img/', '/assets/', '/fonts/', '/design-system/')) or u.split('#')[0] in pub:
            return m.group(0)
        return 'href="' + ('/pt/escritorios-privados/' if u.startswith('/pt/') else '/private-offices/') + '"'
    html = re.sub(r'href="(/[^"]*)"', remap, html)
    return html
