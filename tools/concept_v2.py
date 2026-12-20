"""2026-12-19/20: two homepage changes (EN + PT), the last step of tools/stage.py.

1. Offices section (#offices-home), right after the intro: a short introduction, not the offices page again —
   the four office photos, four figures for all of them (offices, people, m², from-price), Explore the offices /
   Request a quote / Team Space. Photos and figures are read from the built offices page, so they can't drift
   (applied in finish(), after all pages are built).
2. Concept section (#about) in one screen instead of a pinned three-scroll scene, nothing hidden: the head and the
   three stories (each with its own photo) on the left, one arch (a fourth photo) on the right, the same size as
   the intro's arch. Styles: `.ho` and `.cs` in landing.css.
"""
import re

PAGES = ('index.html', 'pt/index.html')
OFFICES = {'private-offices/index.html': 'en', 'pt/escritorios-privados/index.html': 'pt'}
_seen = {}   # lang → offices page html (filled while the offices pages are built)

UNWRAP = re.compile(r'<span class="mw(?: mw--acc)?"><span class="mw__i"[^>]*>(.*?)</span></span>', re.S)
ARROW = '<svg class="btn__icon btn__icon--arrow" aria-hidden="true"><use href="#i-arrow"/></svg>'
ART = {'en': 'Two members working at a shared wooden desk beside framed portraits',
       'pt': 'Duas pessoas a trabalhar numa mesa de madeira partilhada, ao lado de retratos emoldurados'}
TXT = {'en': {'page': '/private-offices/'}, 'pt': {'page': '/pt/escritorios-privados/'}}


def _plain(h):
    return re.sub(r'\s+', ' ', UNWRAP.sub(r'\1', h)).strip()


def _block(html, start):
    depth = 0
    for m in re.finditer(r'<(/?)div\b[^>]*>', html[start:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return start, start + m.end()
    raise ValueError('unbalanced')


def _one(pat, s, what):
    m = re.search(pat, s, re.S)
    if not m:
        raise SystemExit(f'concept_v2: {what} not found')
    return m


FACTS = {'en': {'lead': 'Four furnished offices for teams of 6 to 20, and a whole area for larger teams. 24/7 access and everything the coworking includes.',
                'people': 'people', 'from': 'from', 'month': '/ month + VAT', 'whole': 'Whole area · monthly',
                'ask': 'How big is your team?', 'more': 'See the details', 'prev': 'Previous office', 'next': 'Next office', 'pause': 'Pause the slides', 'play': 'Play the slides', 'tabs': 'The offices',
                'go': 'Explore the offices', 'slides': 'Private offices'},
         'pt': {'lead': 'Quatro escritórios mobilados para equipas de 6 a 20 pessoas e uma área inteira para equipas maiores. Acesso 24/7 e tudo o que o cowork inclui.',
                'people': 'pessoas', 'from': 'desde', 'month': '/ mês + IVA', 'whole': 'Área inteira · mensal',
                'ask': 'Qual é o tamanho da tua equipa?', 'more': 'Ver os detalhes', 'prev': 'Escritório anterior', 'next': 'Escritório seguinte', 'pause': 'Pausar os slides', 'play': 'Retomar os slides', 'tabs': 'Os escritórios',
                'go': 'Ver os escritórios', 'slides': 'Escritórios privados'}}


def offices(src, lang):
    """the offices on the homepage as a slider steered by the team size: "How big is your team?" 6 · 8 · 12 · 20 · 24
    → the office for it (photo + a small card: kind, name, people · m², one line, link to the details). Then the
    counter + arrows and the from-price + the two calls. Data read from the built offices page."""
    t, f = TXT[lang], FACTS[lang]
    cards = re.findall(r'<article(?: id="[^"]*")? class="ofx__card.*?</article>', src, re.S)
    if len(cards) < 4:
        raise SystemExit('concept_v2: office cards not found')
    slides, prices = [], []
    for c in cards:
        img = _one(r'<img [^>]*>', c, 'office photo').group(0)
        name = _plain(re.sub(r'<[^>]+>', '', _one(r'<h3 class="ofx__nm"[^>]*>(.*?)</h3>', c, 'office name').group(1)))
        area, ppl = re.findall(r'<b>(\d+)</b>', _one(r'<p class="ofx__spec">.*?</p>', c, 'office spec').group(0))[:2]
        prices.append(_one(r'<p class="ofx__price"><b>([^<]*)</b>', c, 'office price').group(1))
        slides.append(dict(name=name, ppl=ppl, area=area, kick=_plain(re.sub(r'<[^>]+>', '', _one(r'<p class="ofx__kick[^"]*">(.*?)</p>', c, 'kicker').group(1))),
                           desc=_one(r'<p class="ofx__desc">(.*?)</p>', c, 'desc').group(1),
                           pic=_one(r'src="/img/([\w-]+)-1600\.webp"', img, 'office src').group(1), alt=_one(r'alt="([^"]*)"', img, 'office alt').group(1), anchor='#' + _hub_id(name)))
    team = _plain(_one(r'<h3 class="ofx__team-title"[^>]*>(.*?)</h3>', src, 'team title').group(1))
    stats = re.findall(r'<li><p><b>([^<]*)</b> <span>([^<]*)</span></p>', _one(r'<ul class="ofx__stats">.*?</ul>', src, 'team stats').group(0))
    ttext = _one(r'<p class="ofx__team-text">(.*?)</p>', src, 'team text').group(1).split('. ')[0].rstrip('.') + '.'
    timg = _one(r'class="ofx__slide"[^>]*><img src="/img/([\w-]+)-1600\.webp"[^>]*alt="([^"]*)"', src, 'team photo')
    slides.append(dict(name=team, ppl=stats[1][0], area=stats[0][0], kick=f['whole'], desc=ttext, pic=timg.group(1), alt=timg.group(2), anchor='#team-space'))
    n = len(slides)
    for d in slides:
        d['plain'] = re.sub(r'<[^>]+>', '', d['name'])   # for attributes and hidden labels (the Team Space name carries its accent span)
    cheapest = min(prices, key=lambda p: int(re.sub(r'\D', '', p)))
    label = _plain(_one(r'<p class="label ofx__label"[^>]*>(.*?)</p>', src, 'offices label').group(1))
    label = re.sub(r'(\d+)(\s+(?:to|a)\s+)\d+', lambda m: f'{m.group(1)}{m.group(2)}{max(int(d["ppl"]) for d in slides)}', label, count=1)   # the range covers the Team Space too (24)
    title = _one(r'<h2 id="offices-title"[^>]*>(.*?)</h2>', src, 'offices title').group(1)
    quote = _plain(_one(r'<a class="btn btn--outline ofx__quote"[^>]*>(.*?)</a>', src, 'quote label').group(1))
    # 2026-12-20 (user): no team-size numbers; the nav is the offices themselves — one segment per office, its name over a
    # thin line that fills while the slide is on (autoplay), a click goes straight to it
    tabs = ''.join(f'<li><button type="button" class="ho__dot" data-ho-go="{k}" aria-controls="ho-s{k}" aria-label="{d["plain"]}"{" aria-current=\"true\"" if k == 0 else ""}><i></i></button></li>' for k, d in enumerate(slides))
    lis = ''
    for k, d in enumerate(slides):
        lis += (f'<li class="ho__slide" id="ho-s{k}" role="group" aria-roledescription="slide" aria-label="{k + 1} / {n}: {d["plain"]}" data-ho-slide>'
                f'<figure class="ho__pic"><img src="/img/{d["pic"]}-1600.webp" srcset="/img/{d["pic"]}-800.webp 800w, /img/{d["pic"]}-1600.webp 1600w" '
                f'sizes="(min-width: 900px) 70vw, 86vw" width="1600" height="1067" alt="{d["alt"]}" loading="lazy" decoding="async"></figure>'
                f'<div class="ho__card"><p class="ho__kick">{d["kick"]}</p><h3 class="ho__nm">{d["name"]}</h3>'
                f'<ul class="ho__chips"><li>{d["ppl"]} {f["people"]}</li><li>{d["area"]} m²</li></ul>'
                f'<p class="ho__desc">{d["desc"]}</p>'
                f'<a class="link ho__more" href="{t["page"]}{d["anchor"]}"><span class="btn__t">{f["more"]}</span>{ARROW}</a></div></li>')
    chev = lambda dr: f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="{"M15 5l-7 7 7 7" if dr < 0 else "M9 5l7 7-7 7"}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    return f"""<section class="section ho" id="offices-home" data-tone="paper" aria-labelledby="ho-title">
    <div class="container">
      <header class="ho__head">
        <p class="label eyebrow" data-hr="0"><span class="eyebrow__title">{label}</span></p>
        <h2 id="ho-title" class="ho__title hm" data-hm data-hr="1">{title}</h2>
        <p class="ho__lead" data-hr="2">{f["lead"]}</p>
      </header>
      <div class="ho__slider" data-ho role="region" aria-roledescription="carousel" aria-label="{f["slides"]}">
        <ul class="ho__track" data-ho-track tabindex="0">{lis}</ul>
      </div>
      <div class="ho__bar">
        <div class="ho__pager">
          <button type="button" class="ho__arrow" data-ho-prev aria-label="{f["prev"]}">{chev(-1)}</button>
          <ul class="ho__dots" aria-label="{f["tabs"]}">{tabs}</ul>
          <button type="button" class="ho__arrow" data-ho-next aria-label="{f["next"]}">{chev(1)}</button>
        </div>
        <p class="ho__price"><small>{f["from"]}</small> <b>{cheapest}</b> <span>{f["month"]}</span></p>
        <div class="ho__acts">
          <a class="btn btn--primary" href="{t["page"]}"><span class="btn__t">{f["go"]}</span>{ARROW}</a>
          <a class="btn btn--outline" href="{t["page"]}#quote" data-open-dialog="quote-dlg"><span class="btn__t">{quote}</span></a>
        </div>
      </div>
    </div>
  </section>"""


def concept(sec, lang):
    eyebrow = _one(r'<p class="label eyebrow".*?</p>', sec, 'eyebrow').group(0)
    title = _one(r'<h2 id="about-title"[^>]*>(.*?)</h2>', sec, 'title').group(1)
    lead = _one(r'<p class="abs__lead"[^>]*>(.*?)</p>', sec, 'lead').group(1)
    rows = []
    for n, a in enumerate(re.findall(r'<article class="abs__panel abs__panel--story".*?</article>', sec, re.S), 1):
        img = _one(r'<img [^>]*>', a, 'story photo').group(0)
        src = _one(r'src="/img/([\w-]+)-1600\.webp"', img, 'story src').group(1)
        alt = _one(r'alt="([^"]*)"', img, 'story alt').group(1)
        h = _plain(_one(r'<h3[^>]*>(.*?)</h3>', a, 'story title').group(1))
        text = _one(r'<p class="abs__text">(.*?)</p>', a, 'story text').group(1)
        link = re.search(r'<a class="link".*?</a>', a, re.S)
        rows.append(
            f'<li class="cs__row"><figure class="cs__thumb"><img src="/img/{src}-800.webp" width="800" height="533" alt="{alt}" loading="lazy" decoding="async"></figure>'
            f'<div class="cs__rt"><h3 class="cs__h"><span class="cs__ht">{h}</span></h3>'
            f'<p class="cs__text">{text}</p>{link.group(0) if link else ""}</div></li>')
    return f'''<section class="section cs" id="about" data-tone="linen" aria-labelledby="about-title">
    <div class="container cs__grid">
      <div class="cs__copy">
        <div class="cs__head">
          {eyebrow}
          <h2 id="about-title" class="cs__title hm" data-hm data-hr="1">{title}</h2>
        </div>
        <ol class="cs__list">{"".join(rows)}</ol>
      </div>
      <figure class="cs__arch" data-cs-rise><img src="/img/members-at-desk-art-1600.webp" srcset="/img/members-at-desk-art-800.webp 800w, /img/members-at-desk-art-1600.webp 1600w" sizes="(min-width: 900px) 34vw, 92vw" width="1600" height="1067" alt="{ART[lang]}" loading="lazy" decoding="async"></figure>
    </div>
  </section>'''


def _section(html, sid):
    """(start, end) of <section ... id="sid"> with nesting, starting at the comment line right before it if any"""
    i = html.find(f'id="{sid}"')
    if i < 0:
        raise SystemExit(f'concept_v2: section {sid} not found')
    a = html.rfind('<section', 0, i)
    depth = 0
    for m in re.finditer(r'<(/?)section\b', html[a:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            b = a + m.end() + html[a + m.end():].find('>') + 1
            break
    c = html.rfind('<!--', 0, a)
    if c >= 0 and not html[c:a].split('-->', 1)[-1].strip():
        a = c
    return a, b


def community_first(html):
    """2026-12-20 (user): only the Community film ("Work independently. Not alone.", #connection) moves before Features;
    the members' reviews (#community) stay in their place, before the partners"""
    blocks = []
    for sid in ('connection',):
        a, b = _section(html, sid)
        blocks.append(html[a:b])
        html = html[:a].rstrip() + '\n  ' + html[b:].lstrip()
    f, _ = _section(html, 'features')
    return html[:f] + '\n\n  '.join(blocks) + '\n\n  ' + html[f:]


PLAN_ICONS = ['internet', 'table-chair', 'locker', 'community']   # hot desk · dedicated desk · private office · team spaces


def plan_icons(html):
    """2026-12-20: the intro's four plan rows get the site's drawn icons; the private office row is the key one"""
    k = [0]
    def one(m):
        i = k[0]; k[0] += 1
        if i >= len(PLAN_ICONS):
            return m.group(0)
        key = ' un__plan--key' if PLAN_ICONS[i] == 'locker' else ''
        return (f'<a class="un__plan{key}"{m.group(1)}><span class="un__ic" aria-hidden="true"><img src="/img/icons/{PLAN_ICONS[i]}.webp" '
                f'width="28" height="28" alt="" loading="lazy" decoding="async"></span>')
    return re.sub(r'<a class="un__plan"([^>]*)>', one, html)


INTRO_CTA = {'en': ('/membership/', 'Compare all plans'), 'pt': ('/pt/planos/', 'Comparar todos os planos')}


def intro_tidy(html, lang):
    """2026-12-20 (user): the intro lists all four ways to work, so its button goes to all the plans (not only the
    offices); the VAT line goes (the plans and the offices say it already)"""
    html = re.sub(r'\s*<p class="un__vat">[^<]*</p>', '', html, count=1)
    href, label = INTRO_CTA[lang]
    m = _one(r'<div class="actions" data-page-cta>\s*<a class="btn btn--primary" href="[^"]*"><span class="btn__t">[^<]*</span>', html, 'intro button')
    new = re.sub(r'href="[^"]*"><span class="btn__t">[^<]*</span>', f'href="{href}"><span class="btn__t">{label}</span>', m.group(0))
    return html[:m.start()] + new + html[m.end():]


def _hub_id(name):
    return re.sub(r'[^a-z0-9]+', '-', re.sub(r'<[^>]+>', '', name).lower()).strip('-')


def card_ids(html):
    """2026-12-20: every office card on the offices page gets its own anchor (#hub-6 …): the homepage links to it"""
    def one(m):
        art = m.group(0)
        if ' id="' in art[:art.find('>')]:
            return art
        nm = re.search(r'<h3 class="ofx__nm"[^>]*>(.*?)</h3>', art, re.S)
        return art.replace('<article class="ofx__card', f'<article id="{_hub_id(nm.group(1))}" class="ofx__card', 1) if nm else art
    return re.sub(r'<article class="ofx__card.*?</article>', one, html, flags=re.S)


QUICK = {'en': ('Request a proposal', 'Request a quote', 'Community', 'Reviews · Google', '/private-offices/'),
         'pt': ('Pede uma proposta', 'Pede uma proposta', 'Comunidade', 'Avaliações · Google', '/pt/escritorios-privados/')}


def quick_fixes(html, lang):
    """2026-12-20 (user approved items 1, 6, 7 of the homepage review)"""
    old, new, rev_old, rev_new, page = QUICK[lang]
    # 1 · the closing invitation: Book a visit is the main call (email §9), Request a quote the second
    i = html.find('<div class="fe__invite"'); j = html.find('<div class="fe__foot"', i)
    if i > 0 and j > i:
        seg = html[i:j]
        q = re.search(r'<a class="btn btn--primary"( href="[^"]*#quote"[^>]*)>(.*?)</a>', seg, re.S)
        v = re.search(r'<a class="btn btn--on-dark"( href="[^"]*" data-open-dialog="visit"[^>]*)>(.*?)</a>', seg, re.S)
        if q and v and q.start() < v.start():
            a2 = f'<a class="btn btn--primary"{v.group(1)}>{v.group(2)}</a>'
            b2 = f'<a class="btn btn--on-dark"{q.group(1)}>{q.group(2)}</a>'
            seg = seg[:q.start()] + a2 + seg[q.end():v.start()] + b2 + seg[v.end():]
            html = html[:i] + seg + html[j:]
    # 6 · Memberships, private offices card: the same words and action as everywhere ("Request a quote", the quote pop-up)
    k = html.find('id="memberships"')
    if k > 0:
        e = html.find('</section>', k)
        seg = re.sub(rf'<a class="btn btn--primary" href="{re.escape(page)}"><span class="btn__t">{re.escape(old)}</span>',
                     f'<a class="btn btn--primary" href="{page}#quote" data-open-dialog="quote-dlg"><span class="btn__t">{new}</span>', html[k:e], count=1)
        html = html[:k] + seg + html[e:]
    # 7 · the reviews' label (the film above is "Community" already)
    k = html.find('id="community"')
    if k > 0:
        html = html[:k] + html[k:k + 3000].replace(f'<span class="eyebrow__title">{rev_old}</span>', f'<span class="eyebrow__title">{rev_new}</span>', 1) + html[k + 3000:]
    return html


_OS = {}
OS_LEAD = {'en': 'Not ready for a membership? Use our address or host a workshop.',   # the Plans page's line, without the meeting room
           'pt': 'Ainda sem plano? Usa a nossa morada ou organiza um workshop.'}


ALSO = {'en': ('Also', '/membership/', 'virtual-office', 'events'),
        'pt': ('Também', '/pt/planos/', 'escritorio-virtual', 'eventos')}


def shorter(html, lang):
    """2026-12-20 (user approved, homepage review "fewer sections"):
    1 · (Memberships stays: removed and restored the same day, user)
    2 · Other solutions (virtual office, workshops & events) becomes one line of two links under the intro's price list.
    3 · The client logos join the reviews (one "trust" section): the logo rows under the review cards, a small label."""
    also, page, vo_id, ev_id = ALSO[lang]
    # 2 · read the two other solutions before the section goes
    a, b = _section(html, 'other-solutions')
    seg = html[a:b]
    label = _plain(re.sub(r'<[^>]+>', '', _one(r'<span class="eyebrow__title">(.*?)</span>', seg, 'other solutions label').group(1)))
    _OS[lang] = {'label': label, 'title': _one(r'<h2[^>]*>(.*?)</h2>', seg, 'other solutions title').group(1)}
    cards = ''
    for row in re.findall(r'<li class="osl__row".*?</li>', seg, re.S):
        nm = _one(r'<h3 class="osl__name">(.*?)</h3>', row, 'name').group(1)
        price = _one(r'<p class="osl__price">(.*?)</p>', row, 'price').group(1)
        text = _one(r'<p class="osl__text">(.*?)</p>', row, 'text').group(1)
        note = _one(r'<p class="osl__note">(.*?)</p>', row, 'note').group(1)
        go = _one(r'<a class="btn btn--outline osl__go" href="([^"]*)"><span class="btn__t">([^<]*)</span>', row, 'call')
        cards += (f'<article class="mb__oc"><div class="mb__oc-top"><h3 class="mb__oc-name">{nm}</h3><p class="mb__oc-price">{price}</p></div>'
                  f'<p class="mb__oc-text">{text}</p><p class="mb__oc-note">{note}</p>'
                  f'<a class="btn btn--outline mb__oc-go" href="{go.group(1)}"><span class="btn__t">{go.group(2)}</span>{ARROW}</a></article>')
    html = html[:a].rstrip() + '\n  ' + html[b:].lstrip()
    block = f'<div class="mb__xtra"><p class="mb__xtra-l">{label}</p><div class="mb__xtra-grid">{cards}</div></div>'
    g = html.find('class="mb__grid"', html.find('id="memberships"'))   # under the plan cards: the pricing section, two cards side by side
    if g > 0:
        ga, gb = _block(html, html.rfind('<div', 0, g))
        html = html[:gb] + '\n      ' + block + html[gb:]
    html = html.replace('<div data-m="stagger" class="mb__grid">', '<div class="mb__grid">', 1)   # the plan cards are in place, no staggered entrance (email §1)
    # 1 · Memberships: removed, then restored as it was the same day (user: an important section) — nothing to do here
    # 3 · logos into the reviews
    a, b = _section(html, 'partners')
    part = html[a:b]
    label = _plain(re.sub(r'<[^>]+>', '', _one(r'<span class="eyebrow__title">(.*?)</span>', part, 'partners label').group(1)))
    rows = re.findall(r'<div class="lgs__mq.*?</ul>\s*</div>\s*</div>', part, re.S)
    if len(rows) < 1:
        raise SystemExit('concept_v2: logo rows not found')
    html = html[:a].rstrip() + '\n  ' + html[b:].lstrip()
    block = f'<div class="tm__logos"><div class="tm__logos-rows" role="group" aria-label="{label}">{"".join(rows)}</div></div>\n  '
    c, d = _section(html, 'community')
    end = html.rfind('</section>', c, d)
    return html[:end] + block + html[end:]


ABOUT = {'en': 'about/index.html', 'pt': 'pt/sobre-nos/index.html'}


def about_intro(html, lang, out):
    """2026-12-20 (user): section 2 says who Resvés is — not the prices. Eyebrow "Who we are", the title and the line
    for whom, the purpose and Book a visit / More
    about us. Copy and numbers read from the built About page; the prices live in Memberships. The concept section's
    label becomes "The space" (as on the About page), so "about" is said once."""
    ab = (out / ABOUT[lang]).read_text()
    who = _plain(re.sub(r'<[^>]+>', '', _one(r'>(Who we are|Quem somos)<', ab, 'who we are').group(1)))
    purpose = _plain(re.sub(r'<[^>]+>', ' ', _one(r'(?:Our purpose|O nosso objetivo)</[^>]+>.*?<p[^>]*>(.*?)</p>', ab, 'purpose').group(1)))
    space = _plain(re.sub(r'<[^>]+>', '', _one(r'>(The space|O espaço)<', ab, 'the space label').group(1)))
    stats = []
    for li in re.findall(r'<li class="ax__stat".*?</li>', _one(r'<ul class="ax__stats".*?</ul>', ab, 'numbers').group(0), re.S):
        li = re.sub(r'<svg.*?</svg>', '', li, flags=re.S)
        parts = [_plain(t) for t in re.split(r'<[^>]+>', li) if _plain(t)]
        if len(parts) >= 2:
            stats.append((parts[0], ' '.join(parts[1:])))
    stats_aria = _one(r'<ul class="ax__stats" aria-label="([^"]*)"', ab, 'numbers label').group(1)
    visit = _one(r'<a class="btn btn--primary" href="[^"]*" data-open-dialog="visit"[^>]*>.*?</a>', html, 'visit button').group(0)
    more = _one(r'<a class="btn[^"]*" href="(/(?:pt/sobre-nos|about)/)"[^>]*><span class="btn__t">([^<]*)</span>', html, 'more about us')
    # the intro: eyebrow, purpose, numbers, two calls; the price list and its line go
    html = re.sub(r'(<div class="un__copy">\s*)', lambda m: m.group(1) + f'<p class="label eyebrow un__eyebrow un__label sf-reveal"><span class="eyebrow__title">{who}</span></p>\n          ', html, count=1)
    html = re.sub(r'\s*<ul class="un__plans".*?</ul>', '', html, count=1, flags=re.S)
    html = re.sub(r'(<p class="un__text"[^>]*>).*?(</p>)', lambda m: m.group(1) + purpose + m.group(2), html, count=1, flags=re.S)
    nums = ''.join(f'<li><b>{n}</b><span>{l}</span></li>' for n, l in stats)
    # (no numbers here: the hero's facts box shows them already — 4.9, 2019, 84 seats; user, 2026-12-20)
    tags = re.findall(r'<p[^>]*class="apn__tag"[^>]*>(.*?)</p>', ab, re.S)   # the About page's three "What we offer" panels: light · work · people
    offer = next((t for t in tags if re.search(r'Rent a desk|Aluga uma', t)), None)
    if not offer:
        raise SystemExit('concept_v2: the "work" line was not found on the About page')
    nm = _one(r'<p[^>]*class="apn__note"[^>]*>(.*?)</p>', ab, 'values note')
    note = nm.group(1)
    ul = ab.rfind('<ul', 0, nm.start())   # the values: the list right before the welcome line
    vals = re.findall(r'<li>([^<]*)</li>', ab[ul:nm.start()])
    if len(vals) < 4:
        raise SystemExit('concept_v2: values not found')
    vlabel = 'Our values' if lang == 'en' else 'Os nossos valores'
    more_html = (f'\n          <p class="un__offer">{offer}</p>'
                 f'\n          <div class="un__values"><ul class="un__vals" aria-label="{vlabel}">{"".join(f"<li>{v}</li>" for v in vals)}</ul>'
                 f'<p class="un__vals-note">{note}</p></div>')
    html = re.sub(r'(<p class="un__text"[^>]*>.*?</p>)', lambda m: m.group(1) + more_html, html, count=1, flags=re.S)
    m = _one(r'<div class="actions" data-page-cta>.*?</div>', html, 'intro actions')
    acts = (f'<div class="actions" data-page-cta>{visit}'
            f'<a class="btn btn--outline" href="{more.group(1)}"><span class="btn__t">{more.group(2)}</span>{ARROW}</a></div>')
    html = html[:m.start()] + acts + html[m.end():]
    # 2026-12-20 (user): three columns again, the video arch in the middle — top left: label, title, for whom, purpose;
    # bottom right (the .un__side that the hero reveal fades in): what we offer, the values, the calls
    k = html.find('<div class="un__copy">'); ca, cb = _block(html, k); cp = html[ca:cb]
    eb = _one(r'<p class="label eyebrow un__eyebrow[^"]*">.*?</p>', cp, 'intro label').group(0)
    h2 = _one(r'<h2 id="intro-title".*?</h2>', cp, 'intro title').group(0)
    ld = _one(r'<p class="un__lead"[^>]*>.*?</p>', cp, 'intro lead').group(0)
    tx = _one(r'<p class="un__text"[^>]*>.*?</p>', cp, 'intro text').group(0)
    sd = cp[cp.find('<div class="un__side'):]
    sd = sd.replace(ld, '', 1).replace(tx, '', 1)
    # phones: the purpose line sits under the arch as before (the top-left copy is hidden there; one of the two is always display:none)
    sd = sd.replace('<div class="un__side sf-reveal">', '<div class="un__side sf-reveal">' + tx.replace('class="un__text"', 'class="un__text un__mob"', 1).replace(' data-words', ''), 1)
    def fade(el): return el.replace('class="', 'class="un__fade ', 1)
    cp = f'<div class="un__copy"><div class="un__tl">{eb}\n          {h2}\n          {fade(ld)}\n          {fade(tx)}</div>\n        {sd[:-len("</div>")]}</div>'
    html = html[:ca] + cp + html[cb:]
    # the concept section: "The space" (the About page's own label for it)
    html = re.sub(r'(id="about".*?<span class="eyebrow__title">)[^<]*(</span>)', lambda m: m.group(1) + space + m.group(2), html, count=1, flags=re.S)
    return html


def cs_icons(html):
    """2026-12-20 (user): on phones The space cards show an icon instead of the photo (shorter section). The icons are the
    Features section's own line icons: art · coffee (the kitchen, booths, terrace) · conversation (the people)."""
    pick = ['art-culture', 'coffee', 'meeting-room']
    svgs = []
    for k in pick:
        m = re.search(r'<li class="fr fr--' + k + r'"[^>]*><span class="fr__icon" aria-hidden="true">(<svg.*?</svg>)</span>', html, re.S)
        svgs.append(m.group(1) if m else '')
    rows = list(re.finditer(r'<li class="cs__row">', html))
    for m, svg in zip(reversed(rows), reversed(svgs[:len(rows)])):
        if svg:
            html = html[:m.end()] + f'<span class="cs__ic" aria-hidden="true">{svg}</span>' + html[m.end():]
    return html


def features_after_offices(html):
    """2026-12-20 (user): Features ("Everything included.") comes right under the private offices, before Other solutions"""
    a, b = _section(html, 'features')
    block = html[a:b]
    html = html[:a].rstrip() + '\n  ' + html[b:].lstrip()
    c, d = _section(html, 'offices-home')
    return html[:d] + '\n\n  ' + block + html[d:]


def offices_after_plans(html):
    """2026-12-20 (user): the offices section comes right under Memberships (the plans first, then the offices up close)"""
    a, b = _section(html, 'offices-home')
    block = html[a:b]
    html = html[:a].rstrip() + '\n  ' + html[b:].lstrip()
    c, d = _section(html, 'memberships')
    return html[:d] + '\n\n  ' + block + html[d:]


UX = {   # 2026-12-20 · UX-writing review, items 1–9 (user: "improve all, with your own judgement")
    'en': dict(
        kicker='Independent &amp; locally-owned',
        sub=[['Desks', 'and', 'private', 'offices', 'in', 'Campo', 'de', 'Ourique.'], ['Everything', 'included,', 'from', 'coffee', 'to', 'the', 'meeting', 'room.']],
        plans='Plans &amp; prices', film_cta='Meet the community', about='/about/#community',
        film_title=('independently.', 'independently,', 'Not', 'not'),
        feat_title='Everything <span class="tw-hl">included.</span>', feat_lead='Just bring your laptop.',
        story1='Simple design, natural light and quirky art: a calm place to focus.',
        story3='Members tell us the energy here feels special.',
        names={'Hot Desk': 'Hot desk', 'Dedicated Desk': 'Dedicated desk', 'Team Spaces': 'Short-term team spaces', 'Private Offices': 'Private offices',
               'Virtual Office': 'Virtual office', 'Workshops &amp; Events': 'Workshops &amp; events'},
        xtra='Beyond the desk', calls=['Ask about team spaces', 'Ask about the virtual office', 'Plan your event'],
        see='See the four offices',
        who_title=(['More', 'than'], ['a', 'place', 'to', 'work.']), space_title=None),
    'pt': dict(
        kicker='Independente e local',
        sub=[['Secretárias', 'e', 'escritórios', 'privados', 'em', 'Campo', 'de', 'Ourique.'], ['Tudo', 'incluído,', 'do', 'café', 'à', 'sala', 'de', 'reuniões.']],
        plans='Planos e preços', film_cta='Conhece a comunidade', about='/pt/sobre-nos/#community',
        film_title=('independente.', 'independente,', 'Não', 'não'),
        feat_title='Tudo <span class="tw-hl">incluído.</span>', feat_lead='Só tens de trazer o portátil.',
        story1='Design simples, luz natural e arte original: um lugar calmo para te concentrares.',
        story3='Os membros dizem-nos que a energia aqui é especial.',
        names={'Hot Desk': 'Hot desk', 'Secretária Dedicada': 'Secretária dedicada', 'Espaços de Equipa': 'Espaços de equipa temporários', 'Escritórios Privados': 'Escritórios privados',
               'Escritório Virtual': 'Escritório virtual', 'Workshops &amp; Eventos': 'Workshops e eventos'},
        xtra='Para além da secretária', calls=['Pergunta por espaços de equipa', 'Pergunta pelo escritório virtual', 'Planeia o teu evento'],
        see='Ver os quatro escritórios',
        who_title=(['Mais', 'do', 'que'], ['um', 'sítio', 'para', 'trabalhar.']),
        space_title='Luz natural, <small class="heading-aside">detalhes</small> pensados <small class="heading-aside">e uma</small> <span class="tw-hl">comunidade.</span>'),
}


def ux_copy(html, lang, out):
    u = UX[lang]
    ab = (out / ABOUT[lang]).read_text()
    # 3 + 5 · hero: the label says what sets Resvés apart (not "Coworking" a second time); the line under the title says
    #          where and what's included — Rato stays in the facts box only. The title (SEO keyword) is unchanged.
    html = re.sub(r'(<p class="uh__kicker eyebrow"[^>]*><span class="eyebrow__title">)[^<]*(</span>)', lambda m: m.group(1) + u['kicker'] + m.group(2), html, count=1)
    k = 0; lines = []
    for n, words in enumerate(u['sub'], 1):
        spans = ' '.join(f'<span class="sw" style="--wi:{k + i}">{w}</span>' for i, w in enumerate(words)); k += len(words)
        lines.append(f'<span class="uh__sl uh__sl--{n}">{spans}</span>')
    html = re.sub(r'(<p class="uh__sub"[^>]*>).*?(</p>)', lambda m: m.group(1) + ' '.join(lines) + m.group(2), html, count=1, flags=re.S)
    # 3 · "Who we are" says what that section is about (values, people) — not the hero's "locally-owned coworking in Lisbon" again
    t1, t2 = u['who_title']
    w1 = ' '.join(f'<span class="w" style="--w:{i}">{w}</span>' for i, w in enumerate(t1))
    w2 = ' '.join(f'<span class="w" style="--w:{len(t1) + i}">{w}</span>' for i, w in enumerate(t2))
    html = re.sub(r'(<h2 id="intro-title"[^>]*>).*?(</h2>)', lambda m: m.group(1) + f'<span class="un__t1">{w1}</span> <span class="un__t2"><span class="tw-hl">{w2}</span></span>' + m.group(2), html, count=1, flags=re.S)
    if u['space_title']:   # PT: "pequenos detalhes" was in the title and in the second story's title
        html = re.sub(r'(<h2 id="about-title"[^>]*>).*?(</h2>)', lambda m: m.group(1) + u['space_title'] + m.group(2), html, count=1, flags=re.S)
    # 4 · the hero's second call is an action, not a noun
    html = re.sub(r'(<a class="btn btn--on-dark" href="#memberships"><span class="btn__t">)[^<]*(</span>)', lambda m: m.group(1) + u['plans'] + m.group(2), html, count=1)
    # 1 + 4 + 6 · the film: the brand line written as everywhere else; its own line (the About page's "people" sentence,
    #             not the purpose already in "Who we are"); its call goes to the community, not "More about us" twice
    c, d = _section(html, 'connection'); seg = html[c:d]
    a1, b1, a2, b2 = u['film_title']
    seg = seg.replace(f'>{a1}<', f'>{b1}<', 1).replace(f'>{a2}<', f'>{b2}<', 1)
    people = next(t for t in re.findall(r'<p[^>]*class="apn__tag"[^>]*>(.*?)</p>', ab, re.S) if re.search(r'clean, warm|limpo e acolhedor', t))
    seg = re.sub(r'(<p class="cv__text"[^>]*>).*?(</p>)', lambda m: m.group(1) + people + m.group(2), seg, count=1, flags=re.S)
    seg = re.sub(r'<a class="btn btn--primary" href="[^"]*"><span class="btn__t">[^<]*</span>', f'<a class="btn btn--primary" href="{u["about"]}"><span class="btn__t">{u["film_cta"]}</span>', seg, count=1)
    html = html[:c] + seg + html[d:]
    # 7 · features: the all-inclusive message (email §6)
    html = re.sub(r'(<h2 id="ftr-title"[^>]*>).*?(</h2>)', lambda m: m.group(1) + u['feat_title'] + m.group(2) + f' <p class="ftr__lead" data-hr="2">{u["feat_lead"]}</p>', html, count=1, flags=re.S)
    # 8 · the space: no "small details" twice, no "people" twice; 4 · no second link to the features (they follow)
    c, d = _section(html, 'about'); seg = html[c:d]
    texts = list(re.finditer(r'(<p class="cs__text">)(.*?)(</p>)', seg, re.S))
    if len(texts) == 3:
        for m, new in ((texts[2], u['story3']), (texts[0], u['story1'])):
            seg = seg[:m.start(2)] + new + seg[m.end(2):]
    seg = re.sub(r'<a class="link" href="[^"]*"><span class="btn__t">[^<]*</span><svg[^>]*><use href="#i-arrow"/></svg></a>', '', seg, count=1)
    html = html[:c] + seg + html[d:]
    # 2 + 6 + 4 + 9 · memberships: names in sentence case; "Team Spaces" says it is short-term (the Premium Team Space is a
    #                 whole area, monthly); the label says what the two extra cards are; specific calls; a way to the offices
    c, d = _section(html, 'memberships'); seg = html[c:d]
    for old, new in u['names'].items():
        seg = re.sub(rf'(<h3 class="mb__(?:name|oc-name)">){re.escape(old)}(</h3>)', lambda m: m.group(1) + new + m.group(2), seg, count=1)
    seg = re.sub(r'(<p class="mb__xtra-l">)[^<]*(</p>)', lambda m: m.group(1) + u['xtra'] + m.group(2), seg, count=1)
    calls = iter(u['calls'])
    def call(m):
        nxt = next(calls, None)
        return m.group(1) + (nxt if nxt else m.group(2)) + m.group(3)
    seg = re.sub(r'(<a class="btn btn--outline(?: mb__oc-go)?" href="/(?:pt/contacto|contact)/"><span class="btn__t">)([^<]*)(</span>)', call, seg)   # only the plain contact links (not Book a visit)
    cards = list(re.finditer(r'<article class="mb__card[^"]*">.*?</article>', seg, re.S))
    if cards:
        last = cards[-1]
        card = re.sub(r'(<div class="mb__foot">)', f'<a class="link mb__see" href="#offices-home"><span class="btn__t">{u["see"]}</span><svg class="btn__icon btn__icon--arrow" aria-hidden="true"><use href="#i-arrow"/></svg></a>\\1', last.group(0), count=1)
        seg = seg[:last.start()] + card + seg[last.end():]
    html = html[:c] + seg + html[d:]
    return html


def film_after_offices(html):
    """2026-12-20 (user): the Community film comes right after the private offices (then the reviews)"""
    a, b = _section(html, 'connection')
    block = html[a:b]
    html = html[:a].rstrip() + '\n  ' + html[b:].lstrip()
    c, d = _section(html, 'offices-home')
    return html[:d] + '\n\n  ' + block + html[d:]


# 2026-12-20 · pt-PT copy review (whole PT site): tone (tu everywhere), calques, grammar, one name per thing.
# Facts are NOT changed here (number of offices, meeting-room hours, distances): those wait for the client.
PT_FIX = [
    # privacy policy: tu, like every other page; sentence case headings; "o Resvés"
    ('politica', 'Quando se regista, reserva um espaço ou entra em contacto connosco', 'Quando te registas, reservas um espaço ou entras em contacto connosco'),
    ('politica', 'concorda com as práticas', 'concordas com as práticas'),
    ('politica', 'Quando visita o nosso site', 'Quando visitas o nosso site'),
    ('politica', 'entre em contacto connosco', 'entra em contacto connosco'),
    ('politica', 'Recomendamos que reveja', 'Recomendamos que revejas'),
    ('politica', 'Por favor, reveja esta política periodicamente para se manter informado.', 'Revê esta política de vez em quando para estares a par das alterações.'),
    ('politica', 'Na Resvés Cowork', 'No Resvés Cowork'),
    ('politica', 'medidas de segurança padrão na indústria', 'medidas de segurança habituais no setor'),
    ('politica', 'pedidos de suporte ao cliente', 'pedidos de apoio'),
    ('politica', 'Desativação: Cancelar a subscrição de comunicações de marketing a qualquer momento.', 'Oposição: deixar de receber comunicações de marketing a qualquer momento.'),
    ('politica', '<li>O teu nome</li>', '<li>Nome</li>'),
    ('politica', 'Localização:<br>R. Saraiva de Carvalho 1C<br>Lisboa, 1250-240', 'Localização: R. Saraiva de Carvalho 1C<br>1250-240 Lisboa'),
    ('politica', 'Informações que Recolhemos', 'Informações que recolhemos'),
    ('politica', 'Como Utilizamos as Tuas Informações', 'Como utilizamos as tuas informações'),
    ('politica', 'Partilha das Tuas Informações', 'Partilha das tuas informações'),
    ('politica', 'Segurança dos Dados', 'Segurança dos dados'),
    ('politica', 'Os Teus Direitos', 'Os teus direitos'),
    ('politica', 'Links de Terceiros', 'Links de terceiros'),
    ('politica', 'Atualizações a Esta Política de Privacidade', 'Alterações a esta política de privacidade'),
    ('politica', 'a. Informações Pessoais', 'a. Informações pessoais'),
    ('politica', 'b. Informações de Utilização', 'b. Informações de utilização'),
    # calques and unnatural phrasing
    ('', 'É tudo sobre as pessoas', 'O que conta são as pessoas'),
    ('blog', 'Coworking é tudo sobre flexibilidade.', 'Coworking é flexibilidade acima de tudo.'),
    ('o-espaco', 'Passa o rato ou toca', 'Passa o cursor ou toca'),
    ('', 'Todas as características', 'Todas as comodidades'),
    ('o-espaco', 'Staff <span class="fz__acc">simpático</span>', 'Equipa <span class="fz__acc">simpática</span>'),
    ('planos', 'mesas premium, mais a sala de reuniões', 'mesas premium, e ainda a sala de reuniões'),
    ('blog', 'Os passes servem semanas flexíveis', 'Os passes são para quem tem semanas flexíveis'),
    ('blog', 'Um guia rápido aos planos', 'Um guia rápido sobre os planos'),
    ('', 'tudo o que o cowork inclui', 'tudo o que o coworking inclui'),
    # grammar
    ('escritorios', 'os preços acrescem de IVA', 'aos preços acresce IVA'),
    ('', 'Um bairro aonde', 'Um bairro onde'),
    ('', 'atividades que aproximam as pessoas e, simplesmente, fazer o bem.', 'atividades que aproximam as pessoas e a vontade de fazer o bem.'),
    ('', 'pequenos detalhes que ajudam a concentrar.', 'pequenos detalhes que te ajudam a concentrar-te.'),
    ('escritorios', 'e o primeiro pagamento feito', 'e o primeiro pagamento estiver feito'),
    ('planos', '<span class="pk__vat">Preços sem IVA</span>', '<span class="pk__vat">Preços sem IVA.</span>'),
    ('', 'Aceita para poderes enviar.', 'Tens de aceitar para enviar.'),
    ('', 'Aceita para enviar.', 'Tens de aceitar para enviar.'),
    ('', 'vais ser muito bem-vindo!', 'vais sentir-te em casa!'),
    ('o-espaco', 'Hot desk 9h00–18h00.', 'Hot desk: seg–sex, 9h00–18h00.'),
    ('', 'Restantes: <span class="fr__nw">', 'Não membros: <span class="fr__nw">'),
    # one name per thing
    ('', 'cabines telefónicas', 'phone booths'),
    ('', 'secretária própria', 'secretária dedicada'),
    ('', 'Secretária própria', 'Secretária dedicada'),
    ('', 'Sala de reunião ou evento', 'Sala de reuniões ou evento'),
    ('', 'Café &amp; chá', 'Café e chá'),
    ('', 'Café &amp; <span class="fz__acc">chá', 'Café e <span class="fz__acc">chá'),
    ('sobre', 'É tudo sobre as <span class="ahs__acc">pessoas.</span>', 'O que conta são as <span class="ahs__acc">pessoas.</span>'),
    ('planos', '>Secretária Dedicada<', '>Secretária dedicada<'),
    ('planos', '>Espaços de Equipa<', '>Espaços de equipa<'),
    ('planos', '>Escritórios Privados<', '>Escritórios privados<'),
    ('planos', '>Sala de Reuniões<', '>Sala de reuniões<'),
    ('planos', '>Escritório Virtual<', '>Escritório virtual<'),
    ('planos', '>Workshops &amp; Eventos<', '>Workshops e eventos<'),
    ('planos', '>Hot Desk<', '>Hot desk<'),
]
EN_FIX = [   # the same consistency on the English side
    ('the-space', 'Hot desks 9:00–18:00.', 'Hot desks: Mon–Fri, 9:00–18:00.'),
    ('membership', '>Hot Desk<', '>Hot desk<'), ('membership', '>Dedicated Desk<', '>Dedicated desk<'),
    ('membership', '>Team Spaces<', '>Team spaces<'), ('membership', '>Private Offices<', '>Private offices<'),
    ('membership', '>Meeting Room<', '>Meeting room<'), ('membership', '>Virtual Office<', '>Virtual office<'),
    ('membership', '>Workshops &amp; Events<', '>Workshops &amp; events<'),
]
PT_HITS = {}


def pt_fix(html, dest):
    """the pt-PT review fixes on every Portuguese page (counted, so a fix that no longer matches shows up)"""
    fixes = PT_FIX if dest.startswith('pt/') else EN_FIX
    for scope, old, new in fixes:
        if scope and scope not in dest:
            continue
        n = html.count(old)
        if n:
            html = html.replace(old, new)
        PT_HITS[old] = PT_HITS.get(old, 0) + n
    # About page title: "&" → "e" (pt-PT only — 2026-12-20 fix: it ran on the EN page too), the visible words and the accessible name
    if not dest.startswith('pt/'):
        return html
    html = re.sub(r'(<h2 id="ai-title"[^>]*aria-label="[^"]*?) &amp; ', r'\1 e ', html, count=1)
    html = re.sub(r'(<h2 id="ai-title".*?<span class="mw__i"[^>]*>)&amp;(</span>)', r'\1e\2', html, count=1, flags=re.S)
    html = re.sub(r'(<h2 id="ai-title"[^>]*aria-label="[^"]*?) & ', r'\1 e ', html, count=1)
    return html


def plans_rail(html, lang):
    """2026-12-20 (user): Memberships as one horizontal rail — the four plans and the two "beyond the desk" cards in a
    row; on desktop the section holds while the rail slides (at most ~1.1 screens of scroll), on phones it swipes.
    Script: the "plans rail" block at the end of landing.js. Styles: "PLANS RAIL" in landing.css."""
    c, d = _section(html, 'memberships'); seg = html[c:d]
    head = _one(r'<header class="mb__head.*?</header>', seg, 'memberships head').group(0)
    g = seg.find('class="mb__grid"'); ga, gb = _block(seg, seg.rfind('<div', 0, g))
    cards = re.findall(r'<article class="mb__card.*?</article>', seg[ga:gb], re.S)
    x = seg.find('<div class="mb__xtra"'); xa, xb = _block(seg, x)
    label = _one(r'<p class="mb__xtra-l">(.*?)</p>', seg[xa:xb], 'xtra label').group(1)
    extra = re.findall(r'<article class="mb__oc">.*?</article>', seg[xa:xb], re.S)
    allc = cards   # 2026-12-20 (user): the two services are not plans — their own section after the offices
    n = len(allc)
    # 2026-12-20 (user): each plan card enters as one piece (data-m="text" on the card: the site's rise; the rows inside
    # no longer come in one by one, which left a half-empty card while scrolling)
    allc = [c.replace('<article class="mb__card', f'<article data-m="text" data-m-k="{k}" class="mb__card', 1) for k, c in enumerate(allc)]
    lis = ''.join(f'<li class="mb__slot" data-mb-slot>{a}</li>' for a in allc)
    rail = (f'<div class="mb__pin" data-mb-pin><div class="mb__stick"><div class="container mb__inner">{head}'
            f'<div class="mb__vp"><ol class="mb__rail" data-mb-rail tabindex="0" aria-label="{_plain(re.sub(r"<[^>]+>", "", _one(r"<h2[^>]*>(.*?)</h2>", head, "mb title").group(1)))}">{lis}</ol></div>'
            f'<div class="mb__bar mb__nav" aria-hidden="true"><b data-mb-now>01</b><span>/ {n:02d}</span><i class="mb__prog"><i data-mb-fill></i></i></div>'
            f'</div></div></div>')
    # the section's container (header, grid, extra cards) becomes the pinned rail; the held part (.mb__stick) is the
    # section's grandchild, where the page-gap script looks for held scenes
    ca, cb = _block(seg, seg.find('<div class="container"'))
    seg = seg[:ca] + rail + seg[cb:]
    html = html[:c] + seg + html[d:]
    os_ = _OS.get(lang, {})
    sec = (f'<section class="section os2" id="other-solutions" data-tone="paper" aria-labelledby="os2-title">\n    <div class="container">'
           f'<header class="os2__head"><p class="label eyebrow" data-hr="0"><span class="eyebrow__title">{os_.get("label", label)}</span></p>'
           f'<h2 id="os2-title" class="os__title hm" data-hm data-hr="1">{os_.get("title", label)}</h2>'
           f'<p class="os__lead" data-hr="2">{OS_LEAD[lang]}</p></header>'
           f'<div class="os2__grid">{os_cards(extra, lang)}</div></div>\n  </section>')
    a, b = _section(html, 'offices-home')
    return html[:b] + '\n\n  ' + sec + html[b:]


OS3 = {   # 2026-12-20 (user): more content, as on resvescowork.pt (facts from there and from our own cards only)
    'en': [dict(kick='For your company', img='reception-team', srcset='/img/reception-team-800.webp 800w, /img/reception-team-1600.webp 1600w', alt='The wooden reception desk with the team, yellow ducts and a neon sign',
                inc=('Your company registered at our address', 'Mail and parcels received for you', 'One payment, valid for 12 months'), note='Prices do not include VAT.'),
           dict(kick='For your event', img='life-workshop', srcset='/img/life-workshop-400.webp 400w, /img/life-workshop-800.webp 800w', alt='A workshop at Resvés, members on yellow chairs facing a screen',
                inc=('Whiteboard and projector', 'Coffee, water and wifi', 'Up to 20 people'), note='')],
    'pt': [dict(kick='Para a tua empresa', img='reception-team', srcset='/img/reception-team-800.webp 800w, /img/reception-team-1600.webp 1600w', alt='A receção em madeira com a equipa, condutas amarelas e um letreiro néon',
                inc=('A tua empresa registada na nossa morada', 'Receção de correio e encomendas', 'Pagamento único, válido por 12 meses'), note='Os preços não incluem IVA.'),
           dict(kick='Para o teu evento', img='life-workshop', srcset='/img/life-workshop-400.webp 400w, /img/life-workshop-800.webp 800w', alt='Um workshop no Resvés, membros em cadeiras amarelas virados para um ecrã',
                inc=('Quadro branco e projetor', 'Café, água e wifi', 'Até 20 pessoas'), note='')],
}
TICK = '<svg class="os3__tick" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M3.5 8.5l3 3 6-7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def os_cards(extra, lang):
    """the two "Other solutions" as wide cards: photo set in the card, kicker, name + price, one line, what is included,
    the note and the call"""
    out = []
    for k, a in enumerate(extra):
        d = OS3[lang][k]
        nm = _one(r'<h3 class="mb__oc-name">(.*?)</h3>', a, 'oc name').group(1)
        price = _one(r'<p class="mb__oc-price">(.*?)</p>', a, 'oc price').group(1)
        text = _one(r'<p class="mb__oc-text">(.*?)</p>', a, 'oc text').group(1)
        btn = _one(r'<a class="btn btn--outline mb__oc-go".*?</a>', a, 'oc call').group(0).replace('btn btn--outline mb__oc-go', 'btn btn--primary os3__go')
        inc = ''.join(f'<li>{TICK}{x}</li>' for x in d['inc'])
        note = f'<p class="os3__note">{d["note"]}</p>' if d['note'] else ''
        out.append(f'<article class="os3__card os3__card--{k + 1}">'
                   f'<figure class="os3__pic"><img src="/img/{d["img"]}-800.webp" srcset="{d["srcset"]}" sizes="(min-width: 1100px) 22vw, (min-width: 700px) 40vw, 92vw" width="800" height="533" alt="{d["alt"]}" loading="lazy" decoding="async"></figure>'
                   f'<div class="os3__body"><p class="os3__kick">{d["kick"]}</p>'
                   f'<div class="os3__top"><h3 class="os3__name">{nm}</h3><p class="os3__price">{price}</p></div>'
                   f'<p class="os3__text">{text}</p><ul class="os3__inc">{inc}</ul>'
                   f'<div class="os3__foot">{btn}{note}</div></div></article>')
    return ''.join(out)


BOOT = ('<script id="rs-boot">/* 2026-12-20: the hero copy + the heads already on screen start with the first paint, not after '
        'the deferred scripts (~1 s later); landing.js then finds them playing and leaves them be */(function(){var R=document.documentElement;'
        'if(R.classList.contains("is-preloading")||!window.matchMedia||matchMedia("(prefers-reduced-motion: reduce)").matches)return;'
        'requestAnimationFrame(function(){void document.body.offsetWidth;var h=document.querySelector("[data-sf-hero]");'
        'if(h&&!h.classList.contains("is-ready")){h.classList.add("is-ready");window.__heroReadyAt=performance.now();}'
        'if(!R.classList.contains("m-js"))return;var g=[],p=99,D=[[0],[0,60],[0,60,120]];[].forEach.call(document.querySelectorAll("[data-hr]"),function(e){var k=+e.dataset.hr;if(k<=p)g.push([]);g[g.length-1].push(e);p=k;});'
        'g.forEach(function(x){var l=x.filter(function(e){return /^H[12]$/.test(e.tagName)})[0]||x[0],r=l.getBoundingClientRect();'
        'if(l.offsetParent!==null&&r.top<innerHeight&&r.bottom>0)x.forEach(function(e,i){e.style.setProperty("--hr-d",D[Math.min(x.length,3)-1][Math.min(i,2)]+"ms");e.classList.add("hr-in");});});'
        '});})();</script>')


ABOUT_PAGES = {'about/index.html': 'en', 'pt/sobre-nos/index.html': 'pt'}
AW = {
    'en': dict(lab='Who we are', t1='Independent,', t2='locally owned.',
               lead='A coworking space in Campo de Ourique for those who value collaboration, authenticity and creativity.',
               sub='Our purpose', vals_l='What we value', vals=('Collaboration', 'Authenticity', 'Creativity'),
               visit='Book a visit', visit_href='/contact/', more='See the space', more_href='/the-space/'),
    'pt': dict(lab='Quem somos', t1='Independente,', t2='de gestão local.',
               lead='Um espaço de coworking em Campo de Ourique, para quem valoriza a colaboração, a autenticidade e a criatividade.',
               sub='O nosso objetivo', vals_l='O que valorizamos', vals=('Colaboração', 'Autenticidade', 'Criatividade'),
               visit='Marca uma visita', visit_href='/pt/contacto/', more='Ver o espaço', more_href='/pt/o-espaco/'),
}


def about_intro3(html, lang):
    """2026-12-20 (user) · About · Who we are, in the homepage's three columns: top left the claim, the arch in the middle
    (the hero photo flies into it), bottom right the purpose, the values and the calls. One accent colour, no rainbow."""
    i = html.find('<section class="section aw"')
    if i < 0:
        return html
    j = html.find('</section>', i)
    sec = html[i:j]
    pic = re.search(r'<figure data-m="image" class="aw__pic">.*?</figure>', sec, re.S)
    purpose = re.search(r'<p class="aw__text" data-acf="intro_text">(.*?)</p>', sec, re.S)
    if not pic or not purpose:
        return html
    d = AW[lang]
    arrow = '<svg class="btn__icon btn__icon--arrow" aria-hidden="true"><use href="#i-arrow"/></svg>'
    vals = ''.join(f'<li><i aria-hidden="true">{k + 1:02d}</i>{v}</li>' for k, v in enumerate(d['vals']))
    body = (
        '<div class="container aw__wrap aw3">\n'
        '      <div class="aw3__tl aw3__reveal">'
        f'<p class="label eyebrow aw3__lab"><span class="eyebrow__title">{d["lab"]}</span></p>'
        f'<h2 id="aw-title" class="aw3__title hm" data-acf="intro_claim"><span class="aw3__t1">{d["t1"]}</span> <span class="aw3__t2"><span class="tw-hl">{d["t2"]}</span></span></h2>'
        f'<p class="aw3__lead">{d["lead"]}</p></div>\n'
        f'      {pic.group(0).replace(" data-m=\"image\"", "")}\n'
        '      <div class="aw3__br aw3__reveal">'
        f'<p class="aw3__sub">{d["sub"]}</p><p class="aw3__text" data-acf="intro_text">{purpose.group(1)}</p>'
        f'<ul class="aw3__vals" aria-label="{d["vals_l"]}">{vals}</ul>'
        f'<div class="aw3__acts"><a class="btn btn--primary" href="{d["visit_href"]}" data-open-dialog="visit" data-plan="coworking"><span class="btn__t">{d["visit"]}</span>{arrow}</a>'
        f'<a class="link aw3__more" href="{d["more_href"]}">{d["more"]}</a></div></div>\n'
        '    </div>\n  ')
    k = sec.find('<div class="container aw__wrap">')
    return html[:i] + sec[:k] + body + html[j:]


def html_r(html):
    """<html> carries class "r": the stylesheet's specificity chains are written '.r.r…' (stage.build_css)"""
    m = re.search(r'<html\b[^>]*>', html)
    if not m or re.search(r'class="[^"]*\br\b', m.group(0)):
        return html
    tag = m.group(0)
    new = re.sub(r'class="', 'class="r ', tag, 1) if 'class="' in tag else tag[:-1] + ' class="r">'
    return html[:m.start()] + new + html[m.end():]


def apply(html, dest):
    """the offices pages are remembered; the homepages are left as they are here and finished in finish()"""
    html = pt_fix(html, dest)
    html = html_r(html)
    if 'id="rs-boot"' not in html and '</body>' in html:
        html = html.replace('</body>', BOOT + '\n</body>', 1)
    if dest in ABOUT_PAGES:
        html = about_intro3(html, ABOUT_PAGES[dest])
    if dest in OFFICES:
        html = card_ids(html)
        _seen[OFFICES[dest]] = html
    return html


def footers_like_home(out):
    """2026-12-20 (user): every page gets the homepage's footer (EN pages the EN one, PT pages the PT one). Per page:
    an existing id="contact" on the invite stays (the page's own #contact links), and the page's own link in Explore
    carries aria-current. Pages without a footer (404) are left alone."""
    used = set()
    ref = {}
    for lang, dest in (('en', 'index.html'), ('pt', 'pt/index.html')):
        h = (out / dest).read_text(); i = h.find('<footer'); j = h.find('</footer>', i)
        ref[lang] = re.sub(r' aria-current="page"', '', h[i:j])
    for f in sorted(out.rglob('*.html')):
        rel = f.relative_to(out).as_posix()
        if rel in ('index.html', 'pt/index.html'):
            continue
        h = f.read_text(); i = h.find('<footer'); j = h.find('</footer>', i)
        if i < 0 or j < 0:
            continue
        lang = 'pt' if rel.startswith('pt/') else 'en'
        new = ref[lang]
        if 'class="fe__invite" id="contact"' in h[i:j]:
            new = new.replace('<div class="fe__invite">', '<div class="fe__invite" id="contact">', 1)
        url = '/' + rel[:-len('index.html')] if rel.endswith('index.html') else '/' + rel
        new = new.replace(f'<a href="{url}">', f'<a href="{url}" aria-current="page">', 1)
        if h[i:j] != new:
            h = h[:i] + new + h[j:]
            f.write_text(h)
        used |= set(re.findall(r'"/((?:img|assets)/[^"?\s]+)', new)) | set(re.findall(r'/(img/[\w./-]+\.webp)', new))
    return used


# 2026-12-20 (user): one icon family site-wide — plain line icons on a 48 grid, currentColor, round caps (the homepage
# Features set). The client's raster icons (img/icons/*.webp) become line drawings of the same thing, and the coloured
# blocks behind icons (icon-tint / bi-acc / ax__blk) go. Stroke weight is evened out at runtime (landing.js, [data-icn]).
_LINE_EXTRA = {   # drawings for the raster names the homepage Features set does not have (tools/make_icons.py, without the blocks)
    'table-chair': '<rect x="15" y="8" width="18" height="12" rx="2"/><path d="M24 20v4M6 24h36M10 24v16M38 24v16M28 24v7h10"/><path d="M31 28h4"/>',
    'internet': '<path d="M11.3 23.3a18 18 0 0 1 25.4 0M15.5 27.5a12 12 0 0 1 17 0M19.8 31.8a6 6 0 0 1 8.4 0"/><circle cx="24" cy="36" r="2" fill="currentColor"/>',
    'cleaning': '<rect x="16" y="9" width="12" height="7" rx="1.5"/><path d="M28 12.5h5l-2 4M20 16v4M25 16v4M15 22.5a2.5 2.5 0 0 1 2.5-2.5h9a2.5 2.5 0 0 1 2.5 2.5V40a2 2 0 0 1-2 2H17a2 2 0 0 1-2-2z"/>',
    'community': '<circle cx="17" cy="16" r="5.5"/><path d="M6 38a11 11 0 0 1 22 0"/><circle cx="33" cy="18" r="4.5"/><path d="M28.5 28.6A9 9 0 0 1 42 36.5"/>',
    'print': '<path d="M14 17V7h20v10"/><rect x="7" y="17" width="34" height="15" rx="3"/><path d="M14 27h20v14H14zM18 32h12M18 36h8"/>',
    'staff': '<circle cx="24" cy="18" r="7"/><path d="M14 20v-2a10 10 0 0 1 20 0v2"/><rect x="11.5" y="17" width="4" height="7" rx="2"/><rect x="32.5" y="17" width="4" height="7" rx="2"/><path d="M34.5 24v1a4 4 0 0 1-4 4H27M10 42a14 14 0 0 1 28 0"/>',
    'locker': '<rect x="12" y="6" width="24" height="36" rx="2"/><path d="M24 6v36M19 20v4M29 20v4"/>',
    'pet': '<circle cx="14" cy="20" r="3.5"/><circle cx="34" cy="20" r="3.5"/><circle cx="20" cy="12" r="3.5"/><circle cx="28" cy="12" r="3.5"/><path d="M24 24c-5 0-10 7-10 12a4 4 0 0 0 6 3l4-2 4 2a4 4 0 0 0 6-3c0-5-5-12-10-12z"/>',
    'wellbeing': '<path d="M24 40V22M24 30c-8 0-13-6-13-14 8 0 13 6 13 14zM24 26c0-7 4-12 12-12 0 7-4 12-12 12z"/><path d="M15 40h18"/>',
}
_ATTR = 'fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"'


def _line_set(out):
    h = (out / 'index.html').read_text()
    lib = dict(_LINE_EXTRA)
    for m in re.finditer(r'<li class="fr fr--([\w-]+)"[^>]*><span class="fr__icon" aria-hidden="true"><svg[^>]*>(.*?)</svg>', h, re.S):
        lib[m.group(1)] = re.sub(r' (?:pathLength="1"|style="--pj:\d+")', '', m.group(2))
    return lib


def icons_unify(html, lib):
    def img(m):
        name, cls, w, hh = m.group('n'), (m.group('c') or '').replace(' is-raster', ''), m.group('w'), m.group('h')
        if name not in lib: return m.group(0)
        c = f' class="{cls} is-line"' if cls else ' class="is-line"'
        return f'<svg{c} data-icn viewBox="0 0 48 48" width="{w}" height="{hh}" {_ATTR} aria-hidden="true" focusable="false">{lib[name]}</svg>'
    html = re.sub(r'<img(?: class="(?P<c>[^"]*)")? src="/img/icons/(?P<n>[\w-]+)\.webp" width="(?P<w>\d+)" height="(?P<h>\d+)"[^>]*>', img, html)
    def sym(m):
        name = m.group(2)
        if name not in lib: return m.group(0)
        return f'<symbol id="{m.group(1)}" viewBox="0 0 48 48" {_ATTR}>{lib[name]}</symbol>'
    html = re.sub(r'<symbol id="([\w-]+)" viewBox="0 0 192 192"><image (?:data-)?href="/?img/icons/([\w-]+)\.webp" width="192" height="192"/></symbol>', sym, html)
    html = re.sub(r'<(?:path|polygon|rect)\b[^>]*(?:fill:\s*var\(--icon-tint|fill:\s*var\(--bi-acc|class="ax__blk")[^>]*/>', '', html)
    return html


def icons_all(out):
    lib = _line_set(out)
    for f in sorted(out.rglob('*.html')):
        if re.search(r'-v[12]/', f.as_posix()):
            continue
        h = f.read_text(); n = icons_unify(h, lib)
        if n != h: f.write_text(n)


def finish(out):
    """after every page is written: the homepages get the offices intro + the new concept; returns the assets they use"""
    used = set()
    for dest in PAGES:
        f = out / dest
        if not f.exists():
            continue
        html = f.read_text()
        lang = 'pt' if dest.startswith('pt/') else 'en'
        if lang not in _seen:
            raise SystemExit('concept_v2: the offices page was not built')
        m = _one(r'<section class="section abs" id="about".*?</section>', html, 'concept section')
        html = html[:m.start()] + concept(m.group(0), lang) + '\n  ' + offices(_seen[lang], lang) + html[m.end():]   # 2026-12-20 (user): who we are → the space → the offices
        html = community_first(html)
        html = plan_icons(html)
        html = intro_tidy(html, lang)
        html = quick_fixes(html, lang)
        html = shorter(html, lang)
        html = about_intro(html, lang, out)
        html = offices_after_plans(html)
        html = film_after_offices(html)
        html = ux_copy(html, lang, out)
        html = plans_rail(html, lang)
        html = features_after_offices(html)
        html = cs_icons(html)
        html = pt_fix(html, dest)
        f.write_text(html)
        used |= set(re.findall(r'"/((?:img|assets)/[^"?\s]+)', html)) | set(re.findall(r'/(img/[\w./-]+\.webp)', html))
    used |= footers_like_home(out)
    icons_all(out)
    import os as _os
    if _os.environ.get('PT_FIX_REPORT'):
        print('pt_fix:', {k[:50]: v for k, v in PT_HITS.items()})
    return used
