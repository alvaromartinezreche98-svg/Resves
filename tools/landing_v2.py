"""Offices landing v2 — the client's feedback of December 2026, applied as a redesign (preview).

Runs on a staged site (after tools/stage.py) and rebuilds the <main> of the two offices landings
(private-offices/index.html, pt/escritorios-privados/index.html) in the order the client asked for:
  hero → available offices → Premium Team Space → what's included → identity, community, reviews
  → location → FAQ → quote form, visit pop-up and footer.
Motion: no scroll-triggered or entrance animation, nothing to wait for; only hover/focus feedback and
the hero film (offices clips, pause button, still image with reduced motion). Compact spacing, smaller
headings, real photos first. No preloader. The final footer banner is dropped (client §9).

Reuses from the staged page, word for word: header, quote form section, FAQ section, visit / quote
pop-ups, footer, icon sprite, the included lists, location copy and map, reviews. New copy lives in TXT
(EN British, PT European formal — see PHASE_02_DECISIONS K13; the client's "tu" is still open).

usage: python3 tools/landing_v2.py <staged-dir>
"""
import pathlib, re, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = {'private-offices/index.html': 'en', 'pt/escritorios-privados/index.html': 'pt'}

TXT = {
 'en': dict(
  kicker='Private offices · Campo de Ourique, Lisbon',
  h1a='Private offices', h1b='in the heart of', h1c='Lisbon',
  sub='A private space for your team. Everything else, taken care of.',
  from_='From', per='/ office / month + VAT',
  facts=['Offices for up to 20 people · Team space for 24', 'Fully equipped and move-in ready', 'Services included, 24/7 access'],
  visit='Book a visit', quote='Request a quote',
  trust=['<b>4.9</b> on Google', 'Since 2019', '5 min from Rato metro', 'Two floors in Campo de Ourique'],
  pause='Pause the video', play='Play the video',
  off_label='Available private offices', off_title='The right space for your team',
  off_text="Whether you're a small team looking for a private base or a growing company in need of more room, we have different office sizes to match your needs.",
  people='people', month='/ month + VAT', combined='Combined',
  offices=[('Office 1', 17, 6, '€1,100', 'A private office for a small team.', 'office-card-1', 'Bright private office with wooden desks, a whiteboard and high windows'),
           ('Office 3', 30, 8, '€1,450', 'More room to work side by side.', 'office-card-3', 'Two people working at a wooden table in a bright private office'),
           ('Office 4', 40, 12, '€1,650', 'Plenty of space for a growing team.', 'office-card-4', 'Private office with a wooden door, shared wooden desks and task lamps'),
           ('Offices 3 + 4', 70, 20, '€3,100', 'Two offices joined, for teams of up to 20.', 'office-card-34', 'Team working in a glass-walled office with large windows')],
  team=dict(label='Upper floor · Open plan · Natural light', name='Premium Team Space',
            text='An open-plan area on the upper floor, by the entrance, with plenty of natural light. Rented as a whole to one company or team.',
            facts=[('90', 'm² approx.'), ('24', 'people'), ('3', 'large eight-person tables')],
            list=['Your team’s own area, without full physical separation from the coworking areas', 'Access to all of Resvés’ shared spaces and amenities'],
            price_label='Indicative price', price='€6,000', per='/ month + VAT',
            alt='Open-plan team space on the upper floor, with long shared tables and daylight from the entrance'),
  inc_note='One monthly price. No set-up, no contracts with suppliers, no office to manage.',
  id_label='More than an office', id_title=('Work', 'independently,', 'not alone.'),
  id_text=['Resvés is an independent coworking space in Campo de Ourique, with art on the walls, events, workshops and an international community of entrepreneurs, creatives and teams.',
           'Your own office, with that community around you.'],
  id_alts=['Members working at shared desks under the yellow ceiling ducts', 'Two members at a desk with paintings on the wall', 'White wall with hanging plants and small framed prints above a desk', 'Kitchen corner with a coffee station, yellow chairs and a wall of postcards'],
  rating='Google rating', reviews='What our members say',
  footer_label='Footer', stars='5 out of 5 stars',
 ),
 'pt': dict(
  kicker='Escritórios privados · Campo de Ourique, Lisboa',
  h1a='Escritórios privados', h1b='no coração de', h1c='Lisboa',
  sub='Um espaço privado para a sua equipa. Tratamos de todo o resto.',
  from_='Desde', per='/ escritório / mês + IVA',
  facts=['Escritórios até 20 pessoas · Espaço de equipa para 24', 'Totalmente equipados e prontos a utilizar', 'Serviços incluídos, acesso 24/7'],
  visit='Marca uma visita', quote='Pede uma proposta',
  trust=['<b>4,9</b> no Google', 'Desde 2019', 'A 5 min do metro do Rato', 'Dois pisos em Campo de Ourique'],
  pause='Pausar o vídeo', play='Reproduzir o vídeo',
  off_label='Escritórios privados disponíveis', off_title='O espaço certo para a sua equipa',
  off_text='Seja uma pequena equipa à procura de um espaço privado ou uma empresa em crescimento que precisa de mais espaço, temos diferentes soluções para responder às necessidades do seu negócio.',
  people='pessoas', month='/ mês + IVA', combined='Combinado',
  offices=[('Escritório 1', 17, 6, '1.100 €', 'Um escritório privado para uma equipa pequena.', 'office-card-1', 'Escritório privado luminoso com secretárias de madeira, quadro branco e janelas altas'),
           ('Escritório 3', 30, 8, '1.450 €', 'Mais espaço para trabalharem lado a lado.', 'office-card-3', 'Duas pessoas a trabalhar numa mesa de madeira num escritório privado luminoso'),
           ('Escritório 4', 40, 12, '1.650 €', 'Espaço de sobra para uma equipa a crescer.', 'office-card-4', 'Escritório privado com porta de madeira, secretárias partilhadas e candeeiros'),
           ('Escritórios 3 + 4', 70, 20, '3.100 €', 'Dois escritórios juntos, para equipas até 20 pessoas.', 'office-card-34', 'Equipa a trabalhar num escritório com paredes de vidro e janelas grandes')],
  team=dict(label='Piso superior · Open space · Luz natural', name='Premium Team Space',
            text='Uma área em open space no piso de cima, junto à entrada, com muita luz natural. Arrenda-se inteira a uma só empresa ou equipa.',
            facts=[('90', 'm² aprox.'), ('24', 'pessoas'), ('3', 'mesas grandes de oito lugares')],
            list=['Uma área só para a tua equipa, sem separação física total das zonas de coworking', 'Acesso a todos os espaços e serviços partilhados do Resvés'],
            price_label='Preço indicativo', price='6.000 €', per='/ mês + IVA',
            alt='Espaço de equipa em open space no piso superior, com mesas compridas partilhadas e luz natural vinda da entrada'),
  inc_note='Um único valor mensal. Sem montagem, sem contratos com fornecedores, sem escritório para gerir.',
  id_label='Mais do que um escritório', id_title=('Trabalho', 'independente,', 'não sozinho.'),
  id_text=['O Resvés é um coworking independente em Campo de Ourique, com arte nas paredes, eventos, workshops e uma comunidade internacional de empreendedores, criativos e equipas.',
           'O seu próprio escritório, com essa comunidade à sua volta.'],
  id_alts=['Membros a trabalhar em secretárias partilhadas sob as condutas amarelas do teto', 'Dois membros numa secretária com quadros na parede', 'Parede branca com plantas suspensas e pequenos quadros por cima de uma secretária', 'Canto da cozinha com estação de café, cadeiras amarelas e uma parede de postais'],
  rating='Classificação no Google', reviews='O que dizem os nossos membros',
  footer_label='Rodapé', stars='5 de 5 estrelas',
 ),
}

AR = '<svg class="btn__icon btn__icon--arrow" aria-hidden="true"><use href="#i-arrow"/></svg>'
STAR = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 1.6l2.6 5.3 5.8.8-4.2 4.1 1 5.8L10 14.9l-5.2 2.7 1-5.8L1.6 7.7l5.8-.8z"/></svg>'


def img(name, alt, sizes, eager=False, ext=None):
    if name.startswith('hero-office') or name.startswith('hero-entrance'):
        src = f'/img/hero/{name}.webp'
        return f'<img src="{src}" width="1280" height="720" alt="{alt}" {"fetchpriority=\"high\"" if eager else "loading=\"lazy\""} decoding="async">'
    big = 1400 if name == 'office-glass-team' else 1600
    return (f'<img src="/img/{name}-{big}.webp" srcset="/img/{name}-800.webp 800w, /img/{name}-{big}.webp {big}w" sizes="{sizes}" width="1600" height="1067" alt="{alt}" '
            f'{"fetchpriority=\"high\"" if eager else "loading=\"lazy\""} decoding="async">')


def no_reveal(v):
    v = re.sub(r'\sclass="([^"]*)"', lambda m: ' class="' + ' '.join(c for c in m.group(1).split() if c not in ('reveal', 'sf-reveal') and not re.match(r'^[a-z]+__in$', c)) + '"', v)
    return re.sub(r'\sdata-(?:hm|lr|sx|words)(?:="[^"]*")?(?=[\s>])', '', v)


def grab(s, start, end):
    i = s.index(start); j = s.index(end, i)
    return s[i:j]


def main_html(s, lang):
    t = TXT[lang]
    q = 'data-open-dialog="visit"'
    contact = '/pt/contacto/' if lang == 'pt' else '/contact/'
    # ---------- pieces from the staged page
    wi = grab(s, '<section class="wi" id="included"', '<section class="section wi wi--flow" id="offices"')
    inc_label = re.search(r'data-acf="included_label"><span class="eyebrow__title">(.*?)</span>', wi).group(1)
    inc_h2 = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', re.search(r'<h2 id="included-title".*?</h2>', wi, re.S).group(0))).strip()
    inc_lead = re.search(r'data-acf="included_subtitle">(.*?)</p>', wi).group(1)
    inc_text = re.search(r'data-acf="included_text">(.*?)</p>', wi).group(1)
    groups = re.findall(r'<h3 id="wi-g0\d"[^>]*>(.*?)</h3>\s*<div class="ox__side">\s*(<ul class="wi__list">.*?</ul>)', wi, re.S)
    badge = re.search(r'data-acf="offices_available">(.*?)<', s).group(1)
    og = grab(s, '<section class="section wi wi--flow" id="location"', '<section class="section tm')
    loc_label = re.search(r'data-acf="location_label"><span class="eyebrow__title">(.*?)</span>', og).group(1)
    loc_h2 = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', re.search(r'<h2 id="location-title".*?</h2>', og, re.S).group(0))).strip()
    loc_lead = re.search(r'data-acf="location_subtitle">(.*?)</p>', og).group(1)
    loc_big = re.search(r'data-acf="location_text">(.*?)</p>', og).group(1)
    loc_text = re.search(r'<p class="og__text">(.*?)</p>', og).group(1)
    loc_items = re.findall(r'<li data-og-card[^>]*>(<span class="wi__icon".*?</span>)<span class="og__t">(.*?)</span>', og, re.S)
    loc_map = re.search(r'<a class="og__map".*?</a>', og, re.S).group(0).replace(' data-og-map', '')
    tm = grab(s, '<section class="section tm', '<section class="section fq"')
    reviews = re.findall(r'<blockquote[^>]*><p>(.*?)</p></blockquote>\s*<figcaption><span class="tc__avatar" aria-hidden="true">(.*?)</span><span class="tc__who"><b>(.*?)</b><span>(.*?)</span>', tm, re.S)
    fq = grab(s, '<section class="section fq"', '<section class="qm"')
    qm = grab(s, '<section class="qm"', '</main>')
    fq, qm = no_reveal(fq), no_reveal(qm)   # everything visible from the start

    # ---------- 01 hero
    facts = ''.join(f'<li><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10.5l4 4 8-9" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>{f}</li>' for f in t['facts'])
    trust = ''.join(f'<li>{x}</li>' for x in t['trust'])
    hero = f'''
  <section class="lv-hero" id="top" data-tone="paper" aria-labelledby="hero-title" data-bar-start>
    <div class="container lv-hero__grid">
      <div class="lv-hero__copy">
        <p class="label lv-eyebrow">{t["kicker"]}</p>
        <h1 id="hero-title" class="lv-hero__title">{t["h1a"]} <span class="lv-hero__l2"><small>{t["h1b"]}</small> <span class="tw-hl">{t["h1c"]}</span></span></h1>
        <p class="lv-hero__sub">{t["sub"]}</p>
        <p class="lv-price"><span class="lv-price__from">{t["from_"]}</span> <b>{t["offices"][0][3]}</b> <span class="lv-price__per">{t["per"]}</span></p>
        <ul class="lv-facts">{facts}</ul>
        <div class="lv-actions">
          <a class="btn btn--primary" href="{contact}" {q} data-plan="private-office">{t["visit"]}{AR}</a>
          <a class="btn btn--outline" href="#quote">{t["quote"]}</a>
        </div>
      </div>
      <div class="lv-hero__media">
        <video class="lv-hero__video" data-lv-film muted playsinline preload="none" poster="/img/hero/hero-office-door.webp" aria-hidden="true" tabindex="-1"
          data-clips="/img/hero/hero-office-door.mp4 /img/hero/hero-office-desks.mp4" data-clips-sm="/img/hero/hero-office-door-640.mp4 /img/hero/hero-office-desks-640.mp4"></video>
        <button class="lv-film-btn" type="button" data-lv-film-btn aria-pressed="false" data-pause="{t["pause"]}" data-play="{t["play"]}"><span class="lv-film-btn__i" aria-hidden="true"></span><span class="visually-hidden">{t["pause"]}</span></button>
      </div>
    </div>
    <div class="container"><ul class="lv-trust">{trust}</ul></div>
  </section>'''

    # ---------- 02 offices
    cards = ''
    for k, (name, area, ppl, price, desc, pic, alt) in enumerate(t['offices']):
        comb = f'<span class="lv-tag">{t["combined"]}</span>' if '+' in name else ''
        cards += f'''
        <article class="lv-office" aria-labelledby="lv-o{k}">
          <figure class="lv-office__pic">{img(pic, alt, "(min-width: 1100px) 24vw, (min-width: 640px) 46vw, 92vw")}</figure>
          <div class="lv-office__body">
            <h3 class="lv-office__name" id="lv-o{k}">{name}{comb}</h3>
            <p class="lv-office__spec"><span><b>{area}</b> m²</span><span><b>{ppl}</b> {t["people"]}</span></p>
            <p class="lv-office__price"><b>{price}</b> <span>{t["month"]}</span></p>
            <p class="lv-office__desc">{desc}</p>
            <div class="lv-office__cta">
              <a class="btn btn--primary btn--sm" href="{contact}" {q} data-plan="{name}" aria-describedby="lv-o{k}">{t["visit"]}</a>
              <a class="lv-link" href="#quote" data-office="{name}" aria-describedby="lv-o{k}">{t["quote"]}{AR}</a>
            </div>
          </div>
        </article>'''
    offices = f'''
  <section class="lv-sec lv-offices" id="lv-offices" data-tone="paper" aria-labelledby="lv-offices-title">
    <div class="container">
      <header class="lv-head lv-head--row">
        <div><p class="label lv-eyebrow">{t["off_label"]}</p><h2 id="lv-offices-title" class="lv-h2">{t["off_title"]}</h2></div>
        <div class="lv-head__side"><p>{t["off_text"]}</p><p><span class="badge badge--soon">{badge}</span></p></div>
      </header>
      <div class="lv-offices__grid">{cards}
      </div>
    </div>
  </section>'''

    # ---------- 03 Premium Team Space
    tt = t['team']
    tfacts = ''.join(f'<li><b>{a}</b> <span>{b}</span></li>' for a, b in tt['facts'])
    tlist = ''.join(f'<li>{x}</li>' for x in tt['list'])
    team = f'''
  <section class="lv-sec lv-sec--tight" id="lv-team" data-tone="paper" aria-labelledby="lv-team-title">
    <div class="container">
      <article class="lv-team on-dark">
        <figure class="lv-team__pic"><img src="/img/team-space-upper-floor-1600.webp" srcset="/img/team-space-upper-floor-800.webp 800w, /img/team-space-upper-floor-1600.webp 1600w, /img/team-space-upper-floor-2400.webp 2400w" sizes="(min-width: 900px) 58vw, 92vw" width="1600" height="1067" alt="{tt["alt"]}" loading="lazy" decoding="async"></figure>
        <div class="lv-team__body">
          <p class="label lv-eyebrow">{tt["label"]}</p>
          <h2 class="lv-h2" id="lv-team-title">{tt["name"]}</h2>
          <p>{tt["text"]}</p>
          <ul class="lv-team__facts">{tfacts}</ul>
          <ul class="lv-team__list">{tlist}</ul>
          <p class="lv-team__price"><span>{tt["price_label"]}</span> <b>{tt["price"]}</b> <span>{tt["per"]}</span></p>
          <div class="lv-actions">
            <a class="btn btn--primary" href="{contact}" {q} data-plan="Premium Team Space">{t["visit"]}{AR}</a>
            <a class="btn btn--on-dark" href="#quote" data-office="Premium Team Space">{t["quote"]}</a>
          </div>
        </div>
      </article>
    </div>
  </section>'''

    # ---------- 04 included
    cols = ''.join(f'<div class="lv-inc__col"><h3 class="lv-h3">{h}</h3>{ul}</div>' for h, ul in groups)
    included = f'''
  <section class="lv-sec lv-sec--alt lv-inc" id="lv-included" data-tone="linen" aria-labelledby="lv-included-title">
    <div class="container">
      <header class="lv-head lv-head--row">
        <div><p class="label lv-eyebrow">{inc_label}</p><h2 id="lv-included-title" class="lv-h2">{inc_h2}</h2></div>
        <div class="lv-head__side"><p class="lv-lead">{inc_lead}</p><p>{inc_text} {t["inc_note"]}</p></div>
      </header>
      <div class="lv-inc__grid">{cols}</div>
    </div>
  </section>'''

    # ---------- 05 identity, community, reviews
    pics = ['open-space-yellow', 'members-at-desk-art', 'kitchen-coffee-corner']
    mosaic = ''.join(f'<figure class="lv-mosaic__i lv-mosaic__i--{k}">{img(p if p != "open-space-yellow" else "community-coworking", t["id_alts"][(0, 1, 3)[k]], "(min-width: 900px) 25vw, 46vw")}</figure>' for k, p in enumerate(pics))
    revs = ''.join(f'''
        <figure class="lv-review"><div class="lv-stars" role="img" aria-label="{t["stars"]}">{STAR * 5}</div><blockquote{' lang="en"' if lang == 'pt' else ''}><p>{q_}</p></blockquote>
          <figcaption><span class="lv-review__av" aria-hidden="true">{av}</span><span><b>{who}</b><small>{src}</small></span></figcaption></figure>''' for q_, av, who, src in reviews)
    a, b, c = t['id_title']
    identity = f'''
  <section class="lv-sec lv-id" id="lv-community" data-tone="paper" aria-labelledby="lv-community-title">
    <div class="container">
      <div class="lv-id__grid">
        <div class="lv-id__copy">
          <p class="label lv-eyebrow">{t["id_label"]}</p>
          <h2 id="lv-community-title" class="lv-h2">{a} <span class="tw-hl">{b}</span> {c}</h2>
          {''.join(f"<p>{p}</p>" for p in t["id_text"])}
          <p class="lv-rating"><b>4{"," if lang == "pt" else "."}9</b><span class="lv-stars" role="img" aria-label="{t["stars"]}">{STAR * 5}</span><span>{t["rating"]}</span></p>
        </div>
        <div class="lv-mosaic">{mosaic}</div>
      </div>
      <h3 class="lv-h3 lv-reviews__title">{t["reviews"]}</h3>
      <div class="lv-reviews">{revs}
      </div>
    </div>
  </section>'''

    # ---------- 06 location
    items = ''.join(f'<li>{ic}<span>{tx}</span></li>' for ic, tx in loc_items)
    location = f'''
  <section class="lv-sec lv-sec--alt lv-loc" id="lv-location" data-tone="linen" aria-labelledby="lv-location-title">
    <div class="container lv-loc__grid">
      <div class="lv-loc__copy">
        <p class="label lv-eyebrow">{loc_label}</p>
        <h2 id="lv-location-title" class="lv-h2">{loc_h2}</h2>
        <p class="lv-lead">{loc_lead}</p>
        <p>{loc_big} {loc_text}</p>
        <ul class="lv-loc__list">{items}</ul>
      </div>
      <div class="lv-loc__map og">{loc_map}</div>
    </div>
  </section>'''

    return f'<main id="main" class="lv">{hero}{offices}{team}{included}{identity}{location}\n  {fq}{qm}</main>'


def apply(path, lang):
    s = path.read_text()
    t = TXT[lang]
    i, j = s.index('<main id="main">'), s.index('</main>') + len('</main>')
    s = s[:i] + main_html(s, lang) + s[j:]
    # no preloader / intro
    s = re.sub(r'<script>\s*/\* Intro runs on the first visit only.*?</script>', '', s, count=1, flags=re.S)
    s = s.replace('<body class="lp has-quote-bar">', '<body class="lp lv-page has-quote-bar">')
    # footer: the final banner goes (client §9)
    s = re.sub(r'\s*<div class="fe__invite">.*?\n  </div>\n(?=  <div class="fe__foot">)', '\n', s, count=1, flags=re.S)
    s = s.replace('aria-labelledby="ft-title"', f'aria-label="{t["footer_label"]}"', 1)
    # the phone bar carries WhatsApp; the floating button stays for larger screens
    wa = re.search(r'<a class="fab-wa" href="([^"]+)"', s).group(1)
    s = s.replace('<div class="quote-bar__info">', f'<a class="lv-bar-wa" href="{wa}" rel="noopener" aria-label="WhatsApp"><svg aria-hidden="true"><use href="#i-wa"/></svg></a><div class="quote-bar__info">', 1)
    # styles + script
    css = re.search(r'<link rel="stylesheet" href="(/assets/app\.[^"]+\.css)">', s).group(0)
    s = s.replace(css, css + '\n<link rel="stylesheet" href="/assets/landing-v2.css?v=1">', 1)
    s = s.replace('</body>', '<script src="/assets/landing-v2.js?v=1" defer></script>\n</body>', 1)
    path.write_text(s)


def main():
    out = pathlib.Path(sys.argv[1])
    for dest, lang in PAGES.items():
        apply(out / dest, lang)
        print('landing_v2:', dest)
    for f in ('hero-clip-office3-800.webp', 'hero-clip-office3-1600.webp', 'office-glass-team-800.webp', 'office-glass-team-1400.webp'):
        shutil.copy(ROOT / 'pages' / 'img' / f, out / 'img' / f)
    shutil.copy(ROOT / 'pages' / 'assets' / 'landing-v2.css', out / 'assets' / 'landing-v2.css')
    shutil.copy(ROOT / 'pages' / 'assets' / 'landing-v2.js', out / 'assets' / 'landing-v2.js')


if __name__ == '__main__':
    main()
