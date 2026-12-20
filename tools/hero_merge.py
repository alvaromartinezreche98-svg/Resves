"""Dec 2026 (client feedback §2/§3): on the offices landing the hero and section 02 (the introduction) become one hero.

- The introduction's copy (the paragraph) and its two calls move into the hero's bottom band; the hero keeps its own
  style (the office film behind, the stair title, the frosted band). The duplicate price and the statement go.
- The hero no longer pins or folds into the introduction's frame: data-hero-static (as on the homepage). An empty
  .sf-next stays so landing.js keeps its anchor.
- The offices (pricing + Premium Team Space) come straight after the hero, before What's included (tools/po_flow.py
  had put them after it).

Runs in tools/stage.py after short_copy (it reads the short copy). EN and PT alike: the strings come from the page.
"""
import re

PAGES = {'private-offices/index.html': 'en', 'pt/escritorios-privados/index.html': 'pt'}

# Dec 2026 (user, from a reference layout): the hero copy in one structure — a location pill, the H1, one paragraph,
# a status row, then a frosted band with the price, three facts with icons and the two calls. Copy: only what the
# client's documents back (availability = "Free from January 2027"; facts from the offices copy / answers A/B).
TXT = {
 'en': dict(pill='Campo de Ourique, Lisbon · 5 min from Rato', h1a='Private offices', h1b='in the heart of', h1c='Lisbon',
            text='Your team’s own office, ready from day one, with a community around you. We take care of the rest.',
            status=['Free from January 2027', 'Offices for teams of up to 20 · team space for 24', '24/7 access'],
            from_='Starting from', per='per office / month + VAT',
            avail='Available from January 2027',
            facts=[('users', 'Teams of 6 to 24', 'Offices for 6–20 · team space for 24'),
                   ('desk', 'Move-in ready', 'Furnished, with high-speed internet'),
                   ('support', 'Services included', '24/7 access · meeting room · phone booths')]),
 'pt': dict(pill='Campo de Ourique, Lisboa · a 5 min do Rato', h1a='Escritórios privados', h1b='no coração de', h1c='Lisboa',
            text='O escritório da tua equipa, pronto desde o primeiro dia e com uma comunidade à volta. Do resto tratamos nós.',
            status=['Livre a partir de janeiro de 2027', 'Escritórios para equipas até 20 · espaço de equipa para 24', 'Acesso 24/7'],
            from_='Desde', per='por escritório / mês + IVA',
            avail='Disponível a partir de janeiro de 2027',
            facts=[('users', 'Equipas de 6 a 24', 'Escritórios para 6–20 · espaço de equipa para 24'),
                   ('desk', 'Pronto a usar', 'Mobilado, com internet rápida'),
                   ('support', 'Serviços incluídos', 'Acesso 24/7 · sala de reuniões · cabines')]),
}


def line(key):
    """the Resvés icon language (tools/make_icons.py, after the client's own resvescowork.pt icons): a black line
    drawing over a slanted colour block, 48 grid, one non-scaling stroke (--icon-stroke)"""
    import make_icons
    return ('<svg class="rv-ic" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" '
            f'aria-hidden="true" focusable="false">{make_icons.ICONS[key]}</svg>')


def client(name, size=48):
    """one of the client's own icons (pages/img/icons, from resvescowork.pt) — light grounds only, its line is black"""
    return f'<img class="rv-ic rv-ic--img" src="/img/icons/{name}.webp" width="{size}" height="{size}" alt="" loading="lazy" decoding="async">'


def mark(key, extra=''):
    return f'<span class="ic-mark{extra}" aria-hidden="true">{line(key)}</span>'


def hero_copy(html, lang, visit, quote, ctrl, price):
    t = TXT[lang]
    facts = ''.join(f'<li>{mark(ic, " hx__ic")}<b>{a}</b><small>{b}</small></li>' for ic, a, b in t['facts'])
    return f'''<div class="sf-hero__copy hx uh on-dark">
        <div class="container hx__inner">
          <div class="hx__top">
            <h1 id="hero-title" class="uh__title hx__h1" data-acf="hero_title"><span class="uh__l1"><span class="ln"><span>{t["h1a"]}</span></span></span> <span class="uh__l2"><span class="ln"><em><small class="heading-aside">{t["h1b"]}</small> <span class="uh__hl">{t["h1c"]}</span></em></span></span></h1>
            <p class="hx__text" data-acf="hero_subtitle">{t["text"]}</p>
            <div class="hx__cta">
              {visit}
              {quote}
            </div>
          </div>
          <div class="hx__band hx__deck">
            <div class="hx__meta"><p class="hx__loc" data-acf="hero_label">{mark("pin", " hx__pin")}{t["pill"]}</p><p class="hx__avail" data-acf="hero_availability"><span class="hx__dot" aria-hidden="true"></span>{t["avail"]}</p></div>
            <p class="hx__ticket" data-acf="hero_price"><span class="hx__t-from">{t["from_"]}</span><b class="hx__t-num">{price}</b><span class="hx__t-per">{t["per"]}</span></p>
            <ul class="hx__dfacts" data-acf="hero_facts">{facts}</ul>
          </div>
          {ctrl}
        </div>
      </div>'''


# What's included: the three box headers get a numbered eyebrow and a colour dot (user, from a reference, 2026-12-13)
IXH = {'en': ['Workspace', 'Amenities', 'Support'], 'pt': ['Espaço de trabalho', 'Comodidades', 'Apoio']}


def included_heads(html, lang):
    for k, lab in enumerate(IXH[lang], 1):
        html, n = re.subn(rf'(<h3 id="wi-g0{k}" class="wi__h ox__h">.*?</h3>)',
                          lambda m: (f'<div class="ixh ixh--{k}"><div class="ixh__text"><span class="ixh__kicker"><span>0{k}</span>{lab}</span>{m.group(1)}</div>'
                                     f'<span class="ixh__dot" aria-hidden="true"></span></div>'), html, count=1, flags=re.S)
        if not n:
            raise SystemExit(f'hero_merge: included box {k} title not found')
    return html


def location_tidy(html):
    """Location copy as one block (user, from a reference, 2026-12-13): eyebrow, title, lead · hairline · small
    'Campo de Ourique' label, ONE paragraph (the two neighbourhood lines joined), then the points."""
    m = re.search(r'<p class="og__big" data-acf="location_text">(.*?)</p>\s*<p class="og__text">(.*?)</p>', html, re.S)
    if not m:
        raise SystemExit('hero_merge: location copy not found')
    return html[:m.start()] + f'<p class="og__big og__merged" data-acf="location_text">{m.group(1)} {m.group(2)}</p>' + html[m.end():]


def _block(html, start):
    depth = 0
    for m in re.finditer(r'<(/?)div\b[^>]*>', html[start:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return start, start + m.end()
    raise ValueError('unbalanced')


def apply(html, dest):
    lang = PAGES.get(dest)
    if not lang or 'data-hero-merged' in html:
        return html
    # ---------- 1. the introduction's copy and calls
    k = html.find('<div class="oc__next sf-next un"')
    if k < 0:
        raise SystemExit(f'hero_merge: introduction not found on {dest}')
    a, b = _block(html, k)
    intro = html[a:b]
    text = re.search(r'<p class="un__text"[^>]*>(.*?)</p>', intro, re.S).group(1)
    quote = re.search(r'<a class="btn btn--outline" data-acf="intro_cta_quote"[^>]*>.*?</a>', intro, re.S).group(0)
    quote = quote.replace('btn btn--outline', 'btn btn--on-dark').replace('data-acf="intro_cta_quote"', 'data-acf="hero_cta_quote"')
    # comment + block out, an empty anchor element in its place
    start = html.rfind('<!-- 02 · Introduction', 0, a)
    start = start if start > 0 and html[start:a].count('-->') == 1 else a
    html = html[:start] + '<div class="sf-next" aria-hidden="true"></div>' + html[b:]

    # ---------- 2. the hero copy rebuilt (film, shade and pause button kept)
    c = html.find('<div class="sf-hero__copy uh on-dark">')
    if c < 0:
        raise SystemExit(f'hero_merge: hero copy not found on {dest}')
    ca, cb = _block(html, c)
    old = html[ca:cb]
    visit = re.search(r'<a class="btn btn--primary"[^>]*data-acf="hero_cta"[^>]*>.*?</a>', old, re.S).group(0)
    ctrl = old[old.index('<div class="hs-ctrl">'):]
    ctrl = ctrl[:_block(ctrl, 0)[1]]
    price = re.search(r'<p class="uh__price"[^>]*>.*?<b>(.*?)</b>', old, re.S).group(1)
    html = html[:ca] + hero_copy(html, lang, visit, quote, ctrl, price) + html[cb:]
    html = html.replace('<section class="sf-hero" data-tone="paper" data-sf-hero', '<section class="sf-hero sf-hero--merged sf-hero--hx" data-tone="paper" data-sf-hero data-hero-static data-hero-merged', 1)

    html = included_heads(html, lang)                 # numbered eyebrows + colour dots on the three boxes
    html = location_tidy(html)                        # one neighbourhood paragraph under a hairline
    html = offices_v2(html, lang)                     # the offices block in the new card + team-panel layout
    html = hub_names(html)                            # Dec 2026: one name per office, Hub + capacity, everywhere on the page
    html = faq_v2(html, lang)                         # Dec 2026: the FAQ for companies (terms, deposit, access, meeting room)
    html = community_v2(html, lang)                   # Dec 2026: team quotes + client logos around the Google reviews

    # ---------- 3. the offices section straight after the hero
    m = re.search(r'\s*<section class="section wi wi--flow" id="offices".*?</section>', html, re.S)
    if not m:
        raise SystemExit(f'hero_merge: offices section not found on {dest}')
    offices = m.group(0)
    html = html[:m.start()] + html[m.end():]
    end = html.index('</section>', html.index('<section class="sf-hero')) + len('</section>')
    html = html[:end] + offices + html[end:]
    return html


# ---------------------------------------------------------------- offices block v2 (user, from a reference layout)
# Photo cards (name chip on the photo, area + people row, price, the client's line, Book a visit + Request a quote),
# then a divider line and the Premium Team Space as a dark panel (photo, tags, title, text, three stat boxes, two
# ticks, indicative price, calls). Copy = landing_v2.TXT (the client's offices copy, confirmed facts only).
OFX = {
 'en': dict(label='Private offices · 6 to 20 people', title='The right <span class="tw-hl">space</span> for your team', lead='Four options to compare. The price covers your office, the shared spaces and the services.', avail='Available from January 2027',
            badge='Paid monthly · No minimum stay · 2 months’ deposit · <span class="tbc" title="To confirm with the client: notice period, 1 month (A) or 2 months (B)">1 month’s notice</span>', divider='Need a whole area for your team?',
            photo_tag='Upper floor · Natural light', tags=['Upper floor', 'By the entrance', 'One company or team'],
            shots_label='Premium Team Space photos', prev='Previous photo', next='Next photo',
            teaser_k='Hub 24', teaser='Premium Team Space below', div_k='Up to 24 people', div_hl='whole area',
            shots=['Open-plan team space with long shared tables, artwork and daylight from the entrance',
                   'The same area with its wall of windows and natural light',
                   'Team members working at the long wooden tables',
                   'Long shared table under the artwork wall',
                   'A quieter corner of the area with plants and a skylight'],
            stats=[('~90', 'm²', 'Open-plan area, approx.'), ('24', 'people', 'Team capacity'), ('3', 'tables', 'Eight seats each')]),
 'pt': dict(label='Escritórios privados · 6 a 20 pessoas', title='O <span class="tw-hl">espaço</span> certo para a tua equipa', lead='Quatro opções para comparar. O preço inclui o escritório, os espaços partilhados e os serviços.', avail='Disponível a partir de janeiro de 2027',
            badge='Pagamento mensal · Sem permanência mínima · Caução de 2 meses · <span class="tbc" title="To confirm with the client: notice period, 1 month (A) or 2 months (B)">Pré-aviso de 1 mês</span>', divider='Precisas de uma área inteira para a tua equipa?',
            photo_tag='Piso de cima · Luz natural', tags=['Piso de cima', 'Junto à entrada', 'Só para uma empresa ou equipa'],
            shots_label='Fotografias do Premium Team Space', prev='Fotografia anterior', next='Fotografia seguinte',
            teaser_k='Hub 24', teaser='Premium Team Space mais abaixo', div_k='Até 24 pessoas', div_hl='área inteira',
            shots=['Espaço de equipa em open space com mesas compridas partilhadas, arte e luz natural vinda da entrada',
                   'A mesma área com a parede de janelas e luz natural',
                   'Membros da equipa a trabalhar nas mesas compridas de madeira',
                   'Mesa comprida partilhada junto à parede com arte',
                   'Um canto mais calmo da área, com plantas e claraboia'],
            stats=[('~90', 'm²', 'Área em open space, aprox.'), ('24', 'pessoas', 'Capacidade da equipa'), ('3', 'mesas', 'Oito lugares cada')]),
}
_ARROW = '<svg class="btn__icon btn__icon--arrow" aria-hidden="true"><use href="#i-arrow"/></svg>'


def _pic(name, alt, sizes):
    if name.startswith('hero-office'):
        return f'<img src="/img/hero/{name}.webp" width="1280" height="720" alt="{alt}" loading="lazy" decoding="async">'
    return (f'<img src="/img/{name}-1600.webp" srcset="/img/{name}-800.webp 800w, /img/{name}-1600.webp 1600w" sizes="{sizes}" '
            f'width="1600" height="1067" alt="{alt}" loading="lazy" decoding="async">')


def offices_v2(html, lang):
    import landing_v2
    t, o = landing_v2.TXT[lang], OFX[lang]
    k = html.find('<div class="po2" role="region"')
    if k < 0:
        raise SystemExit('hero_merge: offices block not found')
    a, b = _block(html, k)
    contact = '/pt/contacto/' if lang == 'pt' else '/contact/'
    area_ic, people_ic = mark('layout'), mark('users')
    cards = ''
    for n, (name, area, ppl, price, desc, pic, alt) in enumerate(t['offices']):
        comb = '+' in name  # Hub naming (2026-12-15, client idea): the chip leads with 'Hub <capacity>', the office number stays as the small reference
        # card identity (user, 2026-12-16): no chips on the photo; a kicker says what it is, the name is a heading
        if comb:
            parts = [int(x) for x in re.findall(r'\d+', name)]
            hubs = ' + '.join(str(next(o[2] for o in t['offices'] if re.search(rf'\b{k}$', o[0]))) for k in parts)
            kick = (f'Hubs {hubs} juntos' if lang == 'pt' else f'Hubs {hubs} joined')
        else:
            kick = 'Escritório privado' if lang == 'pt' else 'Private office'
        cards += f'''
            <article class="ofx__card{' ofx__card--combined' if comb else ''}" aria-labelledby="ofx-o{n}">
              <figure class="ofx__pic">{_pic(pic, alt, "(min-width: 1100px) 22vw, (min-width: 640px) 44vw, 90vw")}</figure>
              <div class="ofx__body">
                <div class="ofx__id"><p class="ofx__kick{' ofx__kick--joined' if comb else ''}">{kick}</p><h3 class="ofx__nm" id="ofx-o{n}">Hub <span class="ofx__nm-n">{ppl}</span></h3></div>
                <p class="ofx__spec"><span>{area_ic}<b>{area}</b> m²</span><span>{people_ic}<b>{ppl}</b> {t["people"]}</span></p>
                <p class="ofx__price"><b>{price}</b> <span>{t["month"]}</span></p>
                <p class="ofx__avail"><span class="ofx__avail-dot" aria-hidden="true"></span>{o["avail"]}</p>
                <p class="ofx__desc">{desc}</p>
                <a class="btn btn--primary ofx__visit" href="{contact}" data-open-dialog="visit" data-plan="{name}" aria-describedby="ofx-o{n}">{t["visit"]}</a>
                <a class="ofx__quote" href="#quote" data-office="{name}" aria-describedby="ofx-o{n}">{t["quote"]}<svg aria-hidden="true"><use href="#i-arrow"/></svg></a>
              </div>
            </article>'''
    tt = t['team']
    stats = ''.join(f'<li><p><b>{x}</b> <span>{u}</span></p><small>{d}</small></li>' for x, u, d in o['stats'])
    ticks = ''.join(f'<li>{mark(k, " ofx__tick-ic")}<span>{x}</span></li>' for k, x in zip(('users', 'coffee'), tt['list']))   # the site's own icon family (user, 2026-12-16): team · shared amenities
    tags = ''.join(f'<li>{x}</li>' for x in o['tags'])
    shots = o['shots']
    slides_li = ''.join(f'<li class="ofx__slide" role="group" aria-roledescription="slide" aria-label="{k + 1} / {len(shots)}"><img src="/img/team-space-{k + 1}-1600.webp" srcset="/img/team-space-{k + 1}-800.webp 800w, /img/team-space-{k + 1}-1600.webp 1600w, /img/team-space-{k + 1}-2400.webp 2400w" sizes="(min-width: 1000px) 44vw, 90vw" width="1600" height="1067" alt="{alt}" loading="lazy" decoding="async"></li>' for k, alt in enumerate(shots))   # far below the fold: all lazy (Ads speed, 2026-12-15)
    _chev = lambda d: f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="{"M15 5l-7 7 7 7" if d < 0 else "M9 5l7 7-7 7"}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    thumbs = ''.join(f'<button type="button" class="ofx__thumb" data-ofx-go="{k}" aria-label="{k + 1} / {len(shots)}: {alt}"{" aria-current=\"true\"" if k == 0 else ""}><img src="/img/team-space-{k + 1}-800.webp" width="800" height="533" alt="" loading="lazy" decoding="async"></button>' for k, alt in enumerate(shots))
    slides = (f'<div class="ofx__slider" data-ofx-slider role="region" aria-roledescription="carousel" aria-label="{o["shots_label"]}">'
              f'<ul class="ofx__track" data-ofx-track tabindex="0">{slides_li}</ul>'
              f'<div class="ofx__sl-ctrl"><button type="button" class="ofx__sl-btn" data-ofx-prev aria-label="{o["prev"]}">{_chev(-1)}</button>'
              f'<span class="ofx__sl-count" aria-live="polite"><b data-ofx-now>1</b> / {len(shots)}</span>'
              f'<button type="button" class="ofx__sl-btn" data-ofx-next aria-label="{o["next"]}">{_chev(1)}</button></div></div>')
    block = f'''<div class="ofx" role="region" aria-labelledby="offices-title">
        <div class="container">
          <header class="ofx__head">
            <p class="label ofx__label">{o["label"]}</p>
            <h2 id="offices-title" class="ofx__title">{o["title"]}</h2>
            <p class="ofx__lead">{o["lead"]}</p>
          </header>
          <div class="ofx__grid" data-acf="offices">{cards}
          </div>
          <p class="ofx__more"><a class="ofx__teaser" href="#whole-area">{o["teaser"]}<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 5v14M6 13l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></a></p>
          <div class="ofx__divider ofx__divider--v2" id="whole-area"><p class="ofx__div-t">{o["divider"].replace(o["div_hl"], f'<span class="tw-hl">{o["div_hl"]}</span>')}</p></div>
          <article class="ofx__team ofx__team--light ofx__team--v2" id="team-space" data-acf="team_space" aria-labelledby="ofx-team">
            <div class="ofx__team-media">
              <figure class="ofx__team-pic ofx__team-pic--slider">{slides}</figure>
              <div class="ofx__thumbs" role="group" aria-label="{o['shots_label']}">{thumbs}</div>
            </div>
            <div class="ofx__team-body">
              <p class="ofx__team-eyebrow"><span class="ofx__dot" aria-hidden="true"></span><span class="ofx__team-tags"><b class="ofx__team-hub">Hub 24</b>{"".join(f'<span class="ofx__team-tag"> · {x}</span>' for x in o["tags"])}</span></p>
              <h3 class="ofx__team-title" id="ofx-team">{tt["name"].replace("Team Space", "<span class=\"tw-hl\">Team Space</span>")}</h3>
              <p class="ofx__team-text">{tt["text"]}</p>
              <ul class="ofx__stats">{stats}</ul>
              <ul class="ofx__ticks">{ticks}</ul>
              <div class="ofx__team-foot">
                <p class="ofx__team-price"><span>{tt["price_label"]}</span><b>{tt["price"]}</b> <small>{tt["per"]}</small></p>
                <div class="ofx__team-actions">
                  <a class="btn btn--primary" href="{contact}" data-open-dialog="visit" data-plan="Premium Team Space">{t["visit"]}{_ARROW}</a>
                  <a class="btn btn--outline" href="#quote" data-office="Premium Team Space">{t["quote"]}</a>
                </div>
              </div>
            </div>
          </article>
        </div>
      </div>'''
    return html[:a] + block + html[b:]


# ---------------------------------------------------------------- community v2 (user, 2026-12-15)
# Google rating card stays on top; then a dark panel of quotes from companies in the private offices (slots: the
# client sends the real quotes, so the preview shows marked placeholders, never invented text); then the Google
# reviews under their own label; then a row of client logos (from the live site's "Clients & partners", companies
# only: no press, events or cafés; which ones were office teams is still to confirm, Q29).
# Company quotes for the private offices: placeholders until the client sends real ones (with consent). While False the
# teams slider is not built at all, so no sample quote can be mistaken for a real customer (visual pass, 2026-12-16).
TEAM_QUOTES_LIVE = False

TQ = {
 'en': dict(label='Reviews · Members and teams', region='Reviews from members and teams',
            title='What our members and <span class="tw-hl">teams</span> say', lead='Our members on Google, and companies who have had their own office here.', label_solo='Reviews · Google', title_solo='What our <span class="tw-hl">members</span> say', lead_solo='Reviews from people who work at Resvés, on Google.',
            google='Google rating', google_src='Google review', stars='5 out of 5 stars', teams_label='Teams in our private offices',
            tag_a='Work independently,', tag_b='not alone.',
            life='Events, workshops and an international community of entrepreneurs, creatives and teams, right outside your office door.',
            life_alts=['A workshop at Resvés, members on yellow chairs facing a screen', 'Members sharing a long lunch table on the street outside Resvés',
                       'A member working at a long wooden desk under the artwork', 'Members laughing together at an evening event'],
            logos='Companies and teams who have worked from Resvés',
            logo_slot='Company logo', prev='Previous review', next='Next review',
            slots=[('Quote from a team in one of our private offices: why they chose Resvés and how the team works here, in two or three sentences.', 'Name Surname', 'Role · Company', 'Private office · team of [n]'),
                   ('Quote from a second company: what the office, the shared spaces and the community have changed for the team.', 'Name Surname', 'Role · Company', 'Private office · since [year]'),
                   ('Quote from a team that has worked here before and moved on: what they valued most during their time at Resvés.', 'Name Surname', 'Role · Company', 'Former office team · [years]')]),
 'pt': dict(label='Avaliações · Membros e equipas', region='Avaliações de membros e equipas',
            title='O que dizem os nossos membros e <span class="tw-hl">equipas</span>', lead='Os nossos membros no Google e as empresas que já tiveram aqui o seu escritório.', label_solo='Avaliações · Google', title_solo='O que dizem os nossos <span class="tw-hl">membros</span>', lead_solo='Avaliações no Google de quem trabalha no Resvés.',
            google='Avaliação no Google', google_src='Avaliação no Google', stars='5 de 5 estrelas', teams_label='Equipas nos nossos escritórios privados',
            tag_a='Trabalho independente,', tag_b='não sozinho.',
            life='Eventos, workshops e uma comunidade internacional de empreendedores, criativos e equipas, mesmo à porta do teu escritório.',
            life_alts=['Um workshop no Resvés, membros em cadeiras amarelas virados para um ecrã', 'Membros a almoçar numa mesa comprida na rua, à porta do Resvés',
                       'Um membro a trabalhar numa secretária comprida de madeira, sob as obras de arte', 'Membros a rir num evento ao fim do dia'],
            logos='Empresas e equipas que já trabalharam no Resvés',
            logo_slot='Logótipo da empresa', prev='Avaliação anterior', next='Avaliação seguinte',
            slots=[('Testemunho de uma equipa num dos nossos escritórios privados: porque escolheu o Resvés e como trabalha aqui, em duas ou três frases.', 'Nome Apelido', 'Função · Empresa', 'Escritório privado · equipa de [n]'),
                   ('Testemunho de uma segunda empresa: o que o escritório, os espaços partilhados e a comunidade mudaram para a equipa.', 'Nome Apelido', 'Função · Empresa', 'Escritório privado · desde [ano]'),
                   ('Testemunho de uma equipa que já trabalhou aqui: o que mais valorizou durante o tempo no Resvés.', 'Nome Apelido', 'Função · Empresa', 'Antiga equipa de escritório · [anos]')]),
}
LOGOS = [('moonpay', 'MoonPay', 360, 66), ('todoist', 'Todoist', 360, 90), ('studio-graphene', 'Studio Graphene', 360, 83),
         ('vaimo', 'Vaimo', 360, 117), ('equitybee', 'Equitybee', 347, 74), ('hubble', 'Hubble', 360, 98),
         ('melon-optics', 'Melon Optics', 356, 106), ('welink', 'Welink', 288, 117), ('photoweb', 'Photoweb', 265, 72),
         ('sonder', 'Sonder', 160, 160)]
_QMARK = ('<svg class="tq__mark" viewBox="0 0 32 24" aria-hidden="true" focusable="false"><path d="M0 24V13.6C0 5.4 4.6.9 12.4 0l1 3.6C8.7 4.7 6.6 7.4 6.4 11H12v13H0Zm18.4 0V13.6C18.4 5.4 23 .9 30.8 0l1 3.6c-4.7 1.1-6.8 3.8-7 7.4h5.6v13H18.4Z" fill="currentColor"/></svg>')


def _chev(d):
    path = 'M15 5l-7 7 7 7' if d < 0 else 'M9 5l7 7-7 7'
    return f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="{path}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def community_v2(html, lang):
    """Community + the team quotes as ONE section (user, 2026-12-15): a head that fits both (eyebrow, title,
    description, the Google rating card beside them), one slider of 6 reviews that moves on by itself (3 Google
    reviews from the page + 3 company quote slots, alternating), then the client logos running. Same light card for all."""
    import rating_card
    t = TQ[lang]
    c = html.find('id="community"')
    if c < 0:
        raise SystemExit('hero_merge: community section not found')
    start = html.rfind('<section', 0, c)
    com = html.rfind('<!--', 0, start)
    if com > 0 and html[com:start].count('-->') == 1 and 'Community' in html[com:start]:
        start = com
    end = html.index('</section>', c) + len('</section>')
    old = html[start:end]
    rating = re.search(r'<p class="tm__rating[^>]*><b>(.*?)</b>', old).group(1)
    star = '<svg aria-hidden="true"><use href="#i-star"/></svg>'
    stars = f'<span class="rv__stars" role="img" aria-label="{t["stars"]}">{star * 5}</span>'
    google = re.findall(r'<blockquote([^>]*)><p>(.*?)</p></blockquote>\s*<figcaption><span class="tc__avatar"[^>]*>(.*?)</span><span class="tc__who"><b>(.*?)</b>', old, re.S)
    n = len(t['slots'])
    tslides = ''.join(
        f'<li class="rv2__slide" role="group" aria-roledescription="slide" aria-label="{k + 1} / {n}">{_QMARK}'
        f'<blockquote><p><span class="tbc">{q}</span></p></blockquote>'
        f'<div class="rv2__by"><span class="rv2__logo">{t["logo_slot"]}</span><span class="rv2__who"><b>{who}</b><small>{role}</small></span><small class="rv2__meta">{meta}</small></div></li>'
        for k, (q, who, role, meta) in enumerate(t['slots']))
    greviews = ''.join(
        f'<li><div class="rv2__g-top">{stars}<small>{t["google_src"]}</small></div><blockquote{la}><p>{q.strip().lstrip('“"').rstrip('”"')}</p></blockquote><p class="rv2__g-who"><span class="rv2__av" aria-hidden="true">{ini}</span>{who}</p></li>'
        for la, q, ini, who in google)
    logos = ''.join(f'<li><img src="/img/logos/{f}.webp" width="{w}" height="{h}" alt="{a}" loading="lazy" decoding="async"></li>'
                    for f, a, w, h in LOGOS)
    logos_dup = logos.replace(' alt="', ' alt="" data-alt="')
    photos = ''.join(f'<li><img src="/img/{n}-800.webp" srcset="/img/{n}-400.webp 400w, /img/{n}-800.webp 800w" sizes="(min-width: 900px) 16vw, 44vw" width="800" height="1000" alt="{a}" loading="lazy" decoding="async"></li>'
                     for n, a in zip(('life-workshop', 'life-street-lunch', 'life-members-art', 'life-evening'), t['life_alts']))
    teams_box = ("\n" + f'''        <article class="rv2__teams" data-rvs role="region" aria-roledescription="carousel" aria-label="{t["region"]}">
          <p class="rv2__label">{t["teams_label"]}</p>
          <ul class="rv2__track" data-rvs-track tabindex="0">{tslides}</ul>
          <div class="rv2__nav"><button type="button" class="rv__btn" data-rvs-prev aria-label="{t["prev"]}">{_chev(-1)}</button><button type="button" class="rv__btn" data-rvs-next aria-label="{t["next"]}">{_chev(1)}</button></div>
        </article>''') if TEAM_QUOTES_LIVE else ''
    if not TEAM_QUOTES_LIVE:   # no real company quotes yet: the head speaks of members only
        t = dict(t, title=t['title_solo'], lead=t['lead_solo'], label=t['label_solo'])
    # the Google button also inside the copy column, shown on wide screens only, so eyebrow → button sit centred as
    # one group beside the score + reviews (user, 2026-12-16); phones keep the one below the reviews
    more_in = (f'\n          <a class="rv2__more rv2__more--in btn btn--outline" href="https://maps.google.com/?q=Rua+Saraiva+de+Carvalho+1C,+1250-240+Lisboa" '
               f'target="_blank" rel="noopener">{'Ver todas as avaliações no Google' if lang == 'pt' else 'See all reviews on Google'}</a>')
    head_copy = f'''
        <div class="rv__copy">
          <p class="label eyebrow"><span class="eyebrow__title">{t["label"]}</span></p>
          <h2 id="community-title" class="rv__title hm" data-hm>{t["title"]}</h2>
          <p class="rv__lead">{t["lead"]}</p>{'' if TEAM_QUOTES_LIVE else more_in}
        </div>'''
    head_block = f'      <div class="rv__head">{head_copy}\n      </div>\n'
    sec = f'''<!-- ============================================ 5 · Reviews: members (Google) + teams in the private offices, one slider + client logos -->
  <section class="section rv" id="community" data-tone="sage" aria-labelledby="community-title">
    <div class="container">
{'' if not TEAM_QUOTES_LIVE else head_block}      <div class="rv2{'' if TEAM_QUOTES_LIVE else ' rv2--solo'}">{teams_box}
        <article class="rv2__google" aria-label="{t["google"]}">
          <div class="rv2__side">{'' if TEAM_QUOTES_LIVE else head_copy}
          <div class="rv2__score"><b>{rating}</b><div>{stars}<span class="rv2__src">{rating_card.G}{t["google"]}</span></div></div>
          <a class="rv2__more btn btn--outline" href="https://maps.google.com/?q=Rua+Saraiva+de+Carvalho+1C,+1250-240+Lisboa" target="_blank" rel="noopener">{'Ver todas as avaliações no Google' if lang == 'pt' else 'See all reviews on Google'}</a>
          </div>
          <ul class="rv2__reviews">{greviews}</ul>
        </article>
      </div>
    </div>
  </section>

  <!-- ============================================ 5b · Community: tagline, real photos, client logos -->
  <section class="section rv-life" id="life" data-tone="sage" aria-labelledby="life-title">
    <div class="container">
      <div class="rv__life">
        <div class="rv__life-copy"><h2 id="life-title" class="rv__tagline">{t["tag_a"]} <span class="tw-hl">{t["tag_b"]}</span></h2><p class="rv__life-lead">{t["life"]}</p></div>
        <div class="rv__life-media">
          <ul class="rv__photos">{photos}</ul>
          <div class="tl"><div class="tl__run"><ul class="tl__logos" aria-label="{t["logos"]}">{logos}</ul><ul class="tl__logos" aria-hidden="true">{logos_dup}</ul></div></div>
        </div>
      </div>
    </div>
  </section>'''
    return html[:start] + sec + html[end:]


# ---------------------------------------------------------------- FAQ v2 (user, 2026-12-15)
# The questions companies ask before renting an office: availability, contract terms, minimum commitment, deposit,
# what's included, access, meeting room, move-in, visit. Answers = the client's two questionnaires (A + B) and the
# offices table (docs/SERVICES_AND_CONTENT.md). Where A and B disagree or the client hasn't cleared it for the page,
# the words are marked .tbc and the question stays out of the FAQPage JSON-LD. Same accordion design.
_T = lambda txt, why: f'<span class="tbc" title="To confirm with the client: {why}">{txt}</span>'
FAQ2 = {
 'en': dict(intro='Availability, terms and what’s included: what <mark class="mk">teams ask first</mark>.', items=[
    ('Which offices are available, and from when?',
     'Four options are free from January 2027: Hub 6 (up to 6 people, 17 m²), Hub 8 (up to 8, 30 m²), Hub 12 (up to 12, 40 m²) '
     'and Hub 20, Hubs 8 and 12 joined (up to 20, 70 m²). For up to 24, ask about Hub 24, the Premium Team Space. '
     'You can move in as soon as your office is free and the first payment is made.'),
    ('What are the contract terms, minimum stay and deposit?',
     'You pay monthly, prices are + VAT, and there is no minimum stay. A deposit of two months’ rent is paid at the start. '
     'To leave, you give ' + _T('one month’s', 'notice period, 1 month (A) or 2 months (B)') + ' notice.'),
    ('What’s included in the monthly price?',
     'Desks and ergonomic chairs, fibre internet, cleaning, ' + _T('electricity and heating', 'utilities, A and B differ') +
     ', coffee and tea, 24/7 access, the phone booths, printing, a company address with mail handling and our community events. '
     'You’re also free to decorate your office.'),
    ('When can our team access the space?',
     'Any time. Your team has access to the building and to your office 24 hours a day, 7 days a week.'),
    ('Can we use the meeting room?',
     'Yes. Each office includes ' + _T('up to 3 hours a day', 'meeting room hours on the page, Q8') +
     ' in the meeting room, subject to availability. For calls, the phone booths are always there.'),
 ]),
 'pt': dict(intro='Disponibilidade, condições e o que está incluído: o que <mark class="mk">as equipas perguntam primeiro</mark>.', items=[
    ('Que escritórios estão livres, e a partir de quando?',
     'Há quatro opções livres a partir de janeiro de 2027: Hub 6 (até 6 pessoas, 17 m²), Hub 8 (até 8, 30 m²), Hub 12 (até 12, 40 m²) '
     'e Hub 20, os Hubs 8 e 12 juntos (até 20, 70 m²). Para até 24 pessoas, pergunta-nos pelo Hub 24, o Premium Team Space. '
     'Podes mudar-te assim que o escritório estiver livre e o primeiro pagamento feito.'),
    ('Como funciona o contrato: permanência mínima e caução?',
     'Pagas ao mês, os preços acrescem de IVA e não há permanência mínima. No início pagas uma caução de dois meses de renda. '
     'Para saíres, basta avisares com ' + _T('um mês', 'pré-aviso, 1 mês (A) ou 2 meses (B)') + ' de antecedência.'),
    ('O que está incluído no preço mensal?',
     'Secretárias e cadeiras ergonómicas, internet por fibra, limpeza, ' + _T('eletricidade e aquecimento', 'despesas, A e B diferem') +
     ', café e chá, acesso 24/7, cabines telefónicas, impressão, morada fiscal com receção de correio e os nossos eventos. '
     'E podes decorar o escritório à tua maneira.'),
    ('Quando é que a equipa pode usar o espaço?',
     'Sempre. A tua equipa tem acesso ao edifício e ao escritório 24 horas por dia, 7 dias por semana.'),
    ('Podemos usar a sala de reuniões?',
     'Sim. Cada escritório inclui ' + _T('até 3 horas por dia', 'horas de sala de reuniões na página, Q8') +
     ' na sala de reuniões, conforme a disponibilidade. Para chamadas, tens sempre as cabines.'),
 ]),
}


def faq_v2(html, lang):
    import json
    f = FAQ2[lang]
    k = html.find('<div class="faq fq__box')
    if k < 0:
        raise SystemExit('hero_merge: FAQ box not found')
    a, b = _block(html, k)
    box = html[a:b]
    visit = re.findall(r'<details class="faq__item">.*?</details>', box, re.S)[-1]   # the "visit first" item, kept as is
    items = ''.join(f'\n        <details class="faq__item"><summary class="faq__q">{q}<span class="faq__icon" aria-hidden="true"></span></summary>'
                    f'\n          <div class="faq__a"><div class="faq__a-inner"><p>{ans}</p></div></div></details>' for q, ans in f['items'])
    open_tag = box[:box.index('>') + 1]
    html = html[:a] + open_tag + items + '\n        ' + visit + '\n      </div>' + html[b:]
    html = re.sub(r'(<p class="fq__intro[^>]*>).*?(</p>)', lambda m: m.group(1) + f['intro'] + m.group(2), html, count=1, flags=re.S)
    # FAQPage JSON-LD: confirmed answers only (no .tbc), plus the visit question
    vq = re.sub(r'<[^>]+>', '', re.search(r'<summary class="faq__q">(.*?)<span', visit, re.S).group(1)).strip()
    va = re.sub(r'<[^>]+>', '', re.search(r'<div class="faq__a-inner"><p>(.*?)</p>', visit, re.S).group(1)).strip()
    qa = [(q, re.sub(r'<[^>]+>', '', ans)) for q, ans in f['items'] if 'tbc' not in ans] + [(vq, va)]
    ent = ',\n    '.join(json.dumps({'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': t}}, ensure_ascii=False) for q, t in qa)
    html = re.sub(r'("@type": "FAQPage",.*?"mainEntity": \[).*?(\n  \]\n\})', lambda m: m.group(1) + '\n    ' + ent + m.group(2), html, count=1, flags=re.S)
    return html


# ---------------------------------------------------------------- one name per office (user, 2026-12-15)
# The client's idea: offices named by capacity. "Office 1" etc. leave the page (cards, forms, alt texts, JSON-LD);
# the combined office is Hub 20. Form submissions arrive with the Hub name: Hub 6 = Office 1, Hub 8 = Office 3,
# Hub 12 = Office 4, Hub 20 = Offices 3 + 4.
HUBS = [('Offices 3 + 4', 'Hub 20'), ('Escritórios 3 + 4', 'Hub 20'), ('Office 1', 'Hub 6'), ('Escritório 1', 'Hub 6'),
        ('Office 3', 'Hub 8'), ('Escritório 3', 'Hub 8'), ('Office 4', 'Hub 12'), ('Escritório 4', 'Hub 12')]


def hub_names(html):
    for old, new in HUBS:
        html = html.replace(old, new)
    # "Hub 8 · 30 m² · 8 people": the capacity is already in the name
    html = re.sub(r'(Hub (\d+) · \d+ m²) · \2 (?:people|pessoas)', r'\1', html)
    return html
