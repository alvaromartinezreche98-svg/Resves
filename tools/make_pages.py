"""Small pages on the 404 page's shell (bar with logo + EN|PT, one column, short footer):
  /privacy-policy/            /politica-de-privacidade/      client's live text, word for word
                                                                 (content/legal/privacy-{en,pt}.txt, taken from resvescowork.pt)
  /thank-you/visit/           /pt/obrigado/visita/              where the visit form lands without JavaScript
  /thank-you/quote/           /pt/obrigado/proposta/            where the quote form lands without JavaScript
The thank-you lines are the forms' own status messages. Thank-you pages are noindex.
usage: python3 tools/make_pages.py
"""
import html, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ROOT / 'pages'
SITE = 'https://resvescowork.pt'
ARROW = '<svg class="btn__icon btn__icon--arrow" aria-hidden="true"><use href="#i-arrow"/></svg>'

SHELL = (PAGES / '404.html').read_text()
HEAD = SHELL[:SHELL.index('</head>')]
SPRITE = re.search(r'<svg width="0".*?</svg>\n', SHELL, re.S).group(0)
FOOT = re.search(r'<footer class="nf__foot">.*?</footer>', SHELL, re.S).group(0)


def head(lang, title, desc, url, alt_en, alt_pt, index):
    h = HEAD.replace('<html lang="en">', f'<html lang="{lang}">')
    h = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', h)
    h = h.replace('<meta name="robots" content="noindex, follow">', f'<meta name="robots" content="{"index, follow" if index else "noindex, follow"}">')
    extra = f'<meta name="description" content="{desc}">\n'
    if index:
        extra += (f'<link rel="canonical" href="{SITE}{url}">\n<link rel="alternate" hreflang="en" href="{SITE}{alt_en}">\n'
                  f'<link rel="alternate" hreflang="pt-PT" href="{SITE}{alt_pt}">\n<link rel="alternate" hreflang="x-default" href="{SITE}{alt_en}">\n')
    h = h.replace('<link rel="icon"', extra + '<link rel="icon"', 1)
    return h + '</head>\n'


def bar(lang, alt_en, alt_pt):
    en = lang == 'en'
    home = '/' if en else '/pt/'
    cur = ' aria-current="true"'
    return (f'<header class="nf__bar">\n  <a class="nf__logo" href="{home}" aria-label="Resvés Cowork, {"home" if en else "início"}">'
            f'<svg fill="currentColor" aria-hidden="true"><use href="#logo"/></svg></a>\n'
            f'  <nav class="lang" aria-label="{"Language" if en else "Idioma"}"><a href="{alt_en}" lang="en"{cur if en else " hreflang=\"en\""}>EN</a>'
            f'<a href="{alt_pt}" lang="pt-PT"{cur if not en else " hreflang=\"pt-PT\""}>PT</a></nav>\n</header>\n')


def page(lang, body_class, title, desc, url, alt_en, alt_pt, main, index=True):
    return (head(lang, title, desc, url, alt_en, alt_pt, index) + f'<body class="lp nf {body_class}">\n' + SPRITE + bar(lang, alt_en, alt_pt)
            + main + FOOT + '\n<script src="/design-system/components.js?v=1" defer></script>\n<script src="/assets/landing.js?v=1" defer></script>\n</body>\n</html>\n')   # v592: the site's scripts (footer scene, header tone, motion)


def legal_html(txt, lang):
    out, in_list = [], False
    for line in txt.strip().split('\n'):
        tag, text = line.split('\t', 1)
        text = html.escape(text, quote=False)
        text = text.replace('[https://resvescowork.pt]', '[<a href="/">https://resvescowork.pt</a>]')
        text = text.replace('hello@resvescowork.pt', '<a href="mailto:hello@resvescowork.pt">hello@resvescowork.pt</a>')
        if tag == 'li':
            if not in_list: out.append('<ul>'); in_list = True
            out.append(f'  <li>{text}</li>')
            continue
        if in_list: out.append('</ul>'); in_list = False
        if tag == 'h2':
            continue                                           # the page title is the h1 above
        if text.startswith('Resvés Cowork') and '932 034 939' in text:   # the contact block: the live site's line breaks
            phone, mail, place = ('Phone', 'Email', 'Location') if lang == 'en' else ('Telefone', 'Email', 'Localização')
            city = 'Lisbon' if lang == 'en' else 'Lisboa'
            out.append(f'<address class="lg__addr">Resvés Cowork<br>{phone}: <a href="tel:+351932034939">+351 932 034 939</a><br>'
                       f'{mail}: <a href="mailto:hello@resvescowork.pt">hello@resvescowork.pt</a><br>{place}:<br>R. Saraiva de Carvalho 1C<br>{city}, 1250-240<br>Portugal</address>')
            continue
        tag = {'h3': 'h2', 'h4': 'h3'}.get(tag, tag)
        out.append(f'<{tag}>{text}</{tag}>')
    if in_list: out.append('</ul>')
    return '\n'.join('    ' + l for l in out)


def _lg_ic(n):
    from features import ICONS
    key = {'1': 'wi-layout', '2': 'wi-support', '3': 'wi-users', '4': 'wi-locker', '5': 'wi-smile', '6': 'wi-globe', '7': 'wi-calendar', '8': 'wi-mail'}[n]
    paths = ''.join(f'<path pathLength="1" style="--pj:{j}" d="{d}"/>' for j, d in enumerate(ICONS[key]))
    return f'<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" focusable="false">{paths}</svg>'


def privacy(lang):
    import lost_scene
    """v589: a proper legal page — a header band (label, title, the opening paragraphs, where it applies), then two
    columns: a sticky contents list with the eight numbered sections (scroll-spy highlights the one you read) and the
    client's text, word for word, as numbered sections; the contact details as a card; back to top."""
    en = lang == 'en'
    txt = (ROOT / 'content' / 'legal' / f'privacy-{"en" if en else "pt"}.txt').read_text()
    title = 'Privacy Policy' if en else 'Política de Privacidade'
    url = '/privacy-policy/' if en else '/pt/politica-de-privacidade/'
    body = legal_html(txt, lang).split('\n')
    intro, secs, cur = [], [], None
    for line in body:
        m = re.match(r'\s*<h2>(\d+)\.\s*(.*?)</h2>', line)
        if m:
            cur = {'n': m.group(1), 't': m.group(2), 'body': []}; secs.append(cur); continue
        (cur['body'] if cur else intro).append(line)
    toc = ''.join(f'\n          <li><a href="#s{x["n"]}" data-lg-toc><span>{int(x["n"]):02d}</span>{x["t"]}</a></li>' for x in secs)
    sections = ''.join(f'''
        <section class="lg__sec" id="s{x["n"]}" aria-labelledby="s{x["n"]}-h">
          <div class="lg__sechead"><span class="lg__ic" aria-hidden="true">{_lg_ic(x["n"])}</span><p class="lg__num" aria-hidden="true">{int(x["n"]):02d}</p></div>
          <h2 id="s{x["n"]}-h">{x["t"]}</h2>
{chr(10).join(x["body"])}
        </section>''' for x in secs)
    lead = ''.join(intro).replace('<p>', '<p class="lg__lead">', 1)
    main = f'''<main class="lg lg--v2" id="main">
  <header class="lg__hero" data-tone="paper">
    <div class="lg__hero-in">
      <div class="lg__art" aria-hidden="true">{lost_scene.scene_privacy()}</div>
      <p class="label">Resvés Cowork · {"Legal" if en else "Legal"}</p>
      <h1 class="lg__title">{title}</h1>
      {lead}
      <ul class="lg__meta">
        <li><b>{"Applies to" if en else "Aplica-se a"}</b><span>resvescowork.pt · {"our coworking services" if en else "os nossos serviços de coworking"}</span></li>
        <li><b>{"Questions" if en else "Questões"}</b><span><a href="mailto:hello@resvescowork.pt">hello@resvescowork.pt</a></span></li>
      </ul>
    </div>
  </header>
  <div class="lg__body" data-tone="linen">
    <nav class="lg__toc" aria-label="{"On this page" if en else "Nesta página"}">
      <div class="lg__tochead"><p class="label">{"On this page" if en else "Nesta página"}</p><p class="lg__count" aria-hidden="true"><b data-lg-count>01</b> / {len(secs):02d}</p></div>
      <ol>{toc}
      </ol>
      <a class="lg__totop" href="#main">{"Back to top" if en else "Voltar ao topo"}<svg class="btn__icon" aria-hidden="true" style="transform:rotate(-90deg)"><use href="#i-arrow"/></svg></a>
    </nav>
    <article class="lg__doc">{sections}
      <p class="lg__back"><a class="link" href="#main">{"Back to top" if en else "Voltar ao topo"}<svg class="btn__icon" aria-hidden="true" style="transform:rotate(-90deg)"><use href="#i-arrow"/></svg></a></p>
    </article>
  </div>
</main>
<script>
/* v589 the contents list follows the section you are reading */
(() => {{
  const links = [...document.querySelectorAll('[data-lg-toc]')]; if (!links.length || !('IntersectionObserver' in window)) return;
  const ol = links[0].closest('ol'), count = document.querySelector('[data-lg-count]');
  const set = (id) => {{
    const k = links.findIndex((a) => a.getAttribute('href') === '#' + id); if (k < 0) return;
    links.forEach((a, i) => {{ a.classList.toggle('is-on', i === k); a.classList.toggle('is-done', i < k); if (i === k) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); }});
    const c = (a) => a.offsetTop + a.offsetHeight / 2;   /* v599 the clay rail runs from the first number to the one you read */
    ol.style.setProperty('--fill', (c(links[k]) - c(links[0])) + 'px');
    if (count) count.textContent = String(k + 1).padStart(2, '0');
  }};
  const io = new IntersectionObserver((es) => es.forEach((e) => {{ if (e.isIntersecting) set(e.target.id); }}), {{ rootMargin: '-25% 0px -65% 0px' }});
  links.forEach((a) => {{ const s = document.getElementById(a.getAttribute('href').slice(1)); if (s) io.observe(s); }});
  set(links[0].getAttribute('href').slice(1));
}})();
</script>
'''
    desc = ('How Resvés Cowork collects, uses and protects your information when you visit the website or use our services.' if en else
            'Como a Resvés Cowork recolhe, utiliza e protege as suas informações quando visita o site ou utiliza os nossos serviços.')
    return page('en' if en else 'pt-PT', 'lg-page', f'{title} | Resvés Cowork', desc, url, '/privacy-policy/', '/pt/politica-de-privacidade/', main)


THANKS = {
    ('en', 'visit'): ('/thank-you/visit/', 'Thank you', 'We will confirm your visit by email.', 'Thank you. We will confirm your visit by email.'),
    ('en', 'quote'): ('/thank-you/quote/', 'Thank you', 'We\'ll get back to you with the best available options and a tailored quote.', 'Thank you. We\'ll get back to you with the best available options and a tailored quote.'),
    ('pt', 'visit'): ('/pt/obrigado/visita/', 'Obrigado', 'Vamos confirmar a sua visita por email.', 'Obrigado. Vamos confirmar a sua visita por email.'),
    ('pt', 'quote'): ('/pt/obrigado/proposta/', 'Obrigado', 'Entraremos em contacto consigo para apresentar as melhores opções disponíveis e uma proposta ajustada às suas necessidades.',
                      'Obrigado. Entraremos em contacto consigo para apresentar as melhores opções disponíveis e uma proposta ajustada às suas necessidades.'),
}


def thanks(lang, kind):
    url, h, line, desc = THANKS[(lang, kind)]
    en = lang == 'en'
    alt_en, alt_pt = THANKS[('en', kind)][0], THANKS[('pt', kind)][0]
    home, offices = ('/', '/private-offices/') if en else ('/pt/', '/pt/escritorios-privados/')
    main = (f'<main class="nf__main" id="main">\n  <figure class="nf__arch" aria-hidden="true"><img src="/img/kitchen-coffee-corner-800.webp" '
            f'srcset="/img/kitchen-coffee-corner-800.webp 800w, /img/kitchen-coffee-corner-1600.webp 1600w" sizes="(min-width: 900px) 26vw, 60vw" width="800" height="533" alt="" fetchpriority="high"></figure>\n'
            f'  <div class="nf__copy" data-tone="paper">\n    <p class="label">Resvés Cowork</p>\n    <h1 class="nf__title"><span class="tw-hl">{h}.</span></h1>\n    <p class="nf__text">{line}</p>\n'
            f'    <div class="nf__actions">\n      <a class="btn btn--primary" href="{home}">{"Back to the homepage" if en else "Voltar ao início"}{ARROW}</a>\n'
            f'      <a class="btn btn--outline" href="https://wa.me/351932034939" rel="noopener">{"Ask on WhatsApp" if en else "Fale connosco no WhatsApp"}<svg class="btn__icon" aria-hidden="true"><use href="#i-wa"/></svg></a>\n'
            f'    </div>\n  </div>\n</main>\n')
    return page('en' if en else 'pt-PT', 'ty-page', f'{h} | Resvés Cowork', desc, url, alt_en, alt_pt, main, index=False)


OUT = {
    'privacy-policy.html': privacy('en'), 'pt/politica-de-privacidade.html': privacy('pt'),
    'thank-you-visit.html': thanks('en', 'visit'), 'thank-you-quote.html': thanks('en', 'quote'),
    'pt/obrigado-visita.html': thanks('pt', 'visit'), 'pt/obrigado-proposta.html': thanks('pt', 'quote'),
}
# where stage.py publishes each one
ROUTES = {
    'privacy-policy/index.html': 'privacy-policy.html', 'pt/politica-de-privacidade/index.html': 'pt/politica-de-privacidade.html',
    'thank-you/visit/index.html': 'thank-you-visit.html', 'thank-you/quote/index.html': 'thank-you-quote.html',
    'pt/obrigado/visita/index.html': 'pt/obrigado-visita.html', 'pt/obrigado/proposta/index.html': 'pt/obrigado-proposta.html',
}

if __name__ == '__main__':
    for name, s in OUT.items():
        (PAGES / name).write_text(s); print('wrote pages/' + name)
