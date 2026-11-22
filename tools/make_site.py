"""Inner pages of the site, on the homepage's shell (same head, header, hero component, visit block,
footer, dialog and scripts), per the content map (Claude Doc "Resvés Cowork — نقشه‌ی محتوا", rev 11):
  /memberships/  ↔ /pt/planos/        every plan with its price, anchors per plan, a comparison table
  /features/     ↔ /pt/o-espaco/      the client's features list, grouped, and the two floors
  /about/        ↔ /pt/sobre-nos/     values + community (story, team, events wait for questionnaire §3–5)
Copy: resvescowork.pt word for word where it exists; facts from the client's answers as written in the
content map (meeting room 20€/hour for non-members, 24/7 for desks and offices, two floors). Blocks whose
facts are still missing are left out, not invented (Cosy vs Sunny, parking, team, house rules).
usage: python3 tools/make_pt.py && python3 tools/make_home.py && python3 tools/make_site.py
"""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from make_home import C as HOME, ARROW, PORTAL

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ROOT / 'pages'
SITE = 'https://resvescowork.pt'

ALT = {
 'en': {'kitchen-coffee-corner': 'Kitchen corner with a coffee station, yellow chairs and a wall of postcards',
        'lounge-window-plants': 'Lounge by the street window in Campo de Ourique, with plants, a grey sofa and yellow cushions',
        'meeting-room': 'Meeting room with a long table and chairs, where workshops and gatherings take place',
        'plant-wall-art': 'White wall with hanging plants and small framed prints above a desk',
        'private-office-whiteboard': 'Private office with desks along the wall and a whiteboard',
        'private-office-wood-door': 'Private office with a wooden door, a shared worktable and black task chairs'},
 'pt': {'kitchen-coffee-corner': 'Canto da cozinha com estação de café, cadeiras amarelas e uma parede de postais',
        'lounge-window-plants': 'Sala de estar junto à montra, em Campo de Ourique, com plantas, sofá cinzento e almofadas amarelas',
        'meeting-room': 'Sala de reunião com mesa comprida e cadeiras, onde decorrem workshops e encontros',
        'plant-wall-art': 'Parede branca com plantas suspensas e pequenos quadros por cima de uma secretária',
        'private-office-whiteboard': 'Escritório privado com secretárias junto à parede e um quadro branco',
        'private-office-wood-door': 'Escritório privado com porta de madeira, mesa de trabalho partilhada e cadeiras pretas'},
}

URLS = {'memberships': ('/memberships/', '/pt/planos/'), 'features': ('/features/', '/pt/o-espaco/'), 'about': ('/about/', '/pt/sobre-nos/')}

PAGE = {
 ('memberships', 'en'): dict(
  title='Coworking Memberships and Prices in Lisbon | Resvés Cowork',
  desc='Hot desk from 25€ a day or 205€ a month, dedicated desks from 255€ and a virtual office at 540€ a year in Campo de Ourique, Lisbon. Prices without VAT.',
  crumb='Memberships', photos=['plant-wall-art', 'lounge-window-plants', 'kitchen-coffee-corner', 'meeting-room'],
  kicker='Memberships · Campo de Ourique, Lisbon',
  h1_a='Coworking <small class="heading-aside">is all about</small>', h1_b='<span class="uh__hl">flexibility.</span>',
  sub='Choose a membership that best fits your needs and if you don’t find what you’re looking for, contact us.',
  facts=['Day pass <b>25€</b>', 'Monthly from <b>205€</b>', 'Own desk from <b>255€</b>', 'Prices without VAT'],
  b2=('Private offices', '/private-offices/'),
  intro=['Every', 'plan', 'side', 'by side,', 'with its price,', 'from a single day', 'to a year.'],
  intro_text='Passes and a monthly hot desk for flexible weeks, a desk of your own, space for visiting teams and an address for your company. Private offices have their own page.',
  thumb='kitchen-coffee-corner', caption=('Compare the plans', '#compare'),
 ),
 ('memberships', 'pt'): dict(
  title='Planos e Preços de Coworking em Lisboa | Resvés Cowork',
  desc='Hot desk desde 25€ por dia ou 205€ por mês, secretárias dedicadas desde 255€ e escritório virtual a 540€ por ano em Campo de Ourique, Lisboa. Sem IVA.',
  crumb='Planos', photos=['plant-wall-art', 'lounge-window-plants', 'kitchen-coffee-corner', 'meeting-room'],
  kicker='Planos · Campo de Ourique, Lisboa',
  h1_a='Coworking <small class="heading-aside">é</small>', h1_b='<span class="uh__hl">flexibilidade</span> <small class="heading-aside">acima de tudo.</small>',
  sub='Escolhe uma membership que se adequa a ti, e se não encontrares o que procuras, fala connosco.',
  facts=['Passe diário <b>25€</b>', 'Mensal desde <b>205€</b>', 'Secretária própria desde <b>255€</b>', 'Preços sem IVA'],
  b2=('Escritórios privados', '/pt/escritorios-privados/'),
  intro=['Todos', 'os', 'planos', 'lado a lado,', 'com o preço,', 'de um só dia', 'a um ano.'],
  intro_text='Passes e hot desk mensal para semanas flexíveis, uma secretária só tua, espaço para equipas de passagem e uma morada para a tua empresa. Os escritórios privados têm a sua própria página.',
  thumb='kitchen-coffee-corner', caption=('Comparar os planos', '#compare'),
 ),
 ('features', 'en'): dict(
  title='Coworking Features in Campo de Ourique | Resvés Cowork',
  desc='Meeting room, phone booths, ergonomic chairs, coffee and tea, lounge areas, a terrace and 24/7 access for members with a desk. Coworking in Campo de Ourique, Lisbon.',
  crumb='Features', photos=['meeting-room', 'kitchen-coffee-corner', 'lounge-window-plants', 'plant-wall-art'],
  kicker='Features · Campo de Ourique, Lisbon',
  h1_a='Everything <small class="heading-aside">you need,</small>', h1_b='<small class="heading-aside">on</small> <span class="uh__hl">two floors</span>',
  sub='Desks, phone booths and a meeting room. A kitchen with <mark class="uh__mark">free coffee and tea.</mark> An outdoor terrace.',
  facts=['<b>84</b> desks', '<b>4</b> private offices', '<b>24/7</b> with a desk or office', '<b>5 min</b> from Rato'],
  b2=('Memberships', '/memberships/'),
  intro=['Two', 'floors,', 'each', 'with', 'its own job:', 'work and rest upstairs,', 'offices below.'],
  intro_text='The ground floor holds the shared desks, the lounge areas, the kitchen and the terrace. The four private offices are one floor down.',
  thumb='lounge-window-plants', caption=('The two floors', '#floors'),
 ),
 ('features', 'pt'): dict(
  title='O Espaço de Coworking em Campo de Ourique | Resvés Cowork',
  desc='Sala de reuniões, phone booths, cadeiras ergonómicas, café e chá, zonas lounge, esplanada e acesso 24/7 com secretária. Coworking em Campo de Ourique, Lisboa.',
  crumb='O espaço', photos=['meeting-room', 'kitchen-coffee-corner', 'lounge-window-plants', 'plant-wall-art'],
  kicker='O espaço · Campo de Ourique, Lisboa',
  h1_a='Tudo <small class="heading-aside">o que precisas,</small>', h1_b='<small class="heading-aside">em</small> <span class="uh__hl">dois pisos</span>',
  sub='Secretárias, phone booths e uma sala de reuniões. Uma cozinha com <mark class="uh__mark">café e chá.</mark> Uma esplanada.',
  facts=['<b>84</b> lugares', '<b>4</b> escritórios privados', '<b>24/7</b> com secretária ou escritório', '<b>5 min</b> do Rato'],
  b2=('Planos', '/pt/planos/'),
  intro=['Dois', 'pisos,', 'cada', 'um', 'com a sua função:', 'trabalho e pausa em cima,', 'escritórios em baixo.'],
  intro_text='No piso térreo ficam as secretárias partilhadas, as zonas lounge, a cozinha e a esplanada. Os quatro escritórios privados ficam um piso abaixo.',
  thumb='lounge-window-plants', caption=('Os dois pisos', '#floors'),
 ),
 ('about', 'en'): dict(
  title='About Us and Our Community | Resvés Cowork',
  desc='Resvés is a locally-owned coworking space in Campo de Ourique, Lisbon, open since 2019. Our values, our community and what members say about working here.',
  crumb='About & community', photos=['lounge-window-plants', 'kitchen-coffee-corner', 'plant-wall-art', 'private-office-wood-door'],
  kicker='About &amp; community · Campo de Ourique, Lisbon',
  h1_a='It’s all <small class="heading-aside">about</small>', h1_b='<small class="heading-aside">the</small> <span class="uh__hl">people</span>',
  sub='Work independently,<br><mark class="uh__mark">not alone.</mark>',
  facts=['Since <b>2019</b>', '<b>4.9</b> on Google', '<b>84</b> desks', 'Locally owned'],
  b2=('Features', '/features/'),
  intro=['A', 'locally-owned', 'coworking', 'space', 'for those who value', 'collaboration, authenticity', 'and creativity.'],
  intro_text='Our purpose is to create a space in which our people feel embraced and safe, giving them the foundation to produce, create, inspire and grow.',
  thumb='plant-wall-art', caption=('Our values', '#values'),
 ),
 ('about', 'pt'): dict(
  title='Sobre Nós e a Nossa Comunidade | Resvés Cowork',
  desc='O Resvés é um espaço de coworking local em Campo de Ourique, Lisboa, aberto desde 2019. Os nossos valores, a comunidade e o que dizem os membros.',
  crumb='Sobre nós', photos=['lounge-window-plants', 'kitchen-coffee-corner', 'plant-wall-art', 'private-office-wood-door'],
  kicker='Sobre nós · Campo de Ourique, Lisboa',
  h1_a='It’s all <small class="heading-aside">about</small>', h1_b='<small class="heading-aside">the</small> <span class="uh__hl">people</span>',
  sub='Trabalho independente,<br><mark class="uh__mark">não sozinho.</mark>',
  facts=['Desde <b>2019</b>', '<b>4,9</b> no Google', '<b>84</b> lugares', 'Gerido localmente'],
  b2=('O espaço', '/pt/o-espaco/'),
  intro=['Um', 'coworking', 'gerido', 'localmente,', 'para quem valoriza', 'a colaboração, autenticidade', 'e criatividade.'],
  intro_text='O nosso objectivo é criar um espaço onde as pessoas se sentem acolhidas, onde lhes é dada uma boa base para produzir, criar, inspirarem-se e crescerem.',
  thumb='plant-wall-art', caption=('Os nossos valores', '#values'),
 ),
}


def img(name, lang, sizes, lazy=True, cls=''):
    return (f'<img{cls} src="/img/{name}-1600.webp" srcset="/img/{name}-800.webp 800w, /img/{name}-1600.webp 1600w" sizes="{sizes}" '
            f'width="1600" height="1067" alt="{ALT[lang][name]}"{" loading=\"lazy\"" if lazy else ""} decoding="async">')


# ---------------------------------------------------------------- memberships
def plan_card(p, c, pid, extra_id=''):
    rows = ''.join(f'<li><span>{a}</span><b>{b}</b></li>' for a, b in p['rows'])
    rows = f'<ul class="mb__rows">{rows}</ul>' if rows else ''
    name, href, kind = p['cta']
    attrs = {'ext': f'href="{href}" rel="noopener"', 'visit': f'href="{c["contact"]}" data-open-dialog="visit" data-plan="dedicated-desk"',
             'anchor': 'href="#contact"', 'page': f'href="{href}"'}[kind]
    cls = 'btn btn--primary' if p.get('featured') else 'btn btn--outline'
    price = f'<p class="mb__price">{"<span>" + p["from_"] + "</span> " if p["from_"] else ""}<b>{p["price"]}</b>{" <span>" + p["per"] + "</span>" if p["per"] else ""}</p>'
    note = f'<p class="mb__note">{p["note"]}</p>' if p['note'] else ''
    pre = f'<span id="{extra_id}" class="mb__anchor" aria-hidden="true"></span>' if extra_id else ''
    return (f'\n        <article class="mb__card{" mb__card--featured" if p.get("featured") else ""}" id="{pid}">{pre}'
            f'<h3 class="mb__name">{p["name"]}</h3><p class="mb__line">{p["line"]}</p><p class="mb__text">{p["text"]}</p>'
            f'{note}{rows}{price}<a class="{cls}" {attrs}>{name}{ARROW}</a></article>')


def memberships(lang, c):
    en = lang == 'en'
    ids = ['hot-desk', 'dedicated-desks', 'team-spaces', 'private-offices'] if en else ['hot-desk', 'secretarias-dedicadas', 'espacos-para-equipas', 'escritorios-privados']
    cards = ''.join(plan_card(p, c, ids[i], 'passes' if i == 0 else '') for i, p in enumerate(c['plans']))
    vo, ev = c['others']
    meeting = (dict(name='Meeting Room', text='The meeting room can also be booked by the hour if you are not a member.', price='20€', per='/ hour', note='Non-members', cta=('Contact Us', '#contact'))
               if en else dict(name='Sala de Reuniões', text='A sala de reuniões também pode ser reservada à hora, mesmo sem seres membro.', price='20€', per='/ hora', note='Não membros', cta=('Contacta-nos', '#contact')))
    oid = [('virtual-office', vo), ('meeting-room', meeting), ('events', ev)] if en else [('escritorio-virtual', vo), ('sala-de-reunioes', meeting), ('eventos', ev)]
    others = ''.join(f'\n        <article class="mb__other" id="{i}"><h3 class="mb__name">{o["name"]}</h3><p class="mb__text">{o["text"]}</p>'
                     f'<p class="mb__note">{o["note"]}</p><p class="mb__price"><b>{o["price"]}</b>{" <span>" + o["per"] + "</span>" if o["per"] else ""}</p>'
                     f'<a class="link" href="{o["cta"][1]}">{o["cta"][0]}{ARROW}</a></article>' for i, o in oid)
    T = (['Plan', 'Access', 'Desk', 'Price'] if en else ['Plano', 'Acesso', 'Secretária', 'Preço'])
    rows = ([('Hot desk', 'Monday – Friday, 9h–18h (except national holidays)', 'Shared hot desks', '25€ / day · 205€ / month'),
             ('Dedicated desk', '24/7', 'Your own desk, with an ergonomic chair', 'from 255€ / month'),
             ('Private office', '24/7', 'A furnished office for your team, up to 20 people', 'from 1,100€ / month'),
             ('Team spaces', 'Upon request', 'Tailored to your team', 'Upon request'),
             ('Virtual office', '—', 'Company address, mail and packages', '540€ / year')] if en else
            [('Hot desk', 'Segunda a sexta, 9h–18h (exceto feriados nacionais)', 'Mesas partilhadas', '25€ / dia · 205€ / mês'),
             ('Secretária dedicada', '24/7', 'Uma secretária só tua, com cadeira ergonómica', 'desde 255€ / mês'),
             ('Escritório privado', '24/7', 'Um escritório mobilado para a tua equipa, até 20 pessoas', 'desde 1.100€ / mês'),
             ('Team spaces', 'Sob pedido', 'À medida da tua equipa', 'Sob pedido'),
             ('Escritório virtual', '—', 'Morada da empresa, correio e encomendas', '540€ / ano')])
    trs = ''.join(f'\n            <tr><th scope="row">{a}</th><td>{b}</td><td>{d}</td><td>{e}</td></tr>' for a, b, d, e in rows)
    cmp_title = 'Compare <small class="heading-aside">the</small> <span class="tw-hl">plans</span>' if en else 'Compara <small class="heading-aside">os</small> <span class="tw-hl">planos</span>'
    vat = 'Prices are shown without VAT.' if en else 'Os preços não incluem IVA.'
    return f'''
  <!-- ============================================ Plans: the homepage cards, one anchor per plan -->
  <section class="section mb mb--page" id="plans" data-tone="linen" aria-labelledby="mb-title">
    <div class="container">
      <header class="mb__head">
        <p class="label">{c["mb_label"]}</p>
        <h2 id="mb-title" class="mb__title">{c["mb_title"]}</h2>
        <p class="mb__vat">{vat}</p>
      </header>
      <div class="mb__grid">{cards}
      </div>
    </div>
  </section>
  <!-- v127: the other solutions on a screen of their own -->
  <section class="section mb mb--page mb--others" id="other-solutions" data-tone="linen" aria-labelledby="mb-more-title">
    <div class="container">
      <div class="mb__more mb__more--3">
        <h3 class="label" id="mb-more-title">{c["other_label"]}</h3>
        <p class="mb__more-title">{c["other_title"]}</p>{others}
      </div>
    </div>
  </section>

  <!-- ============================================ Comparison: for anyone choosing between two plans -->
  <section class="section cmp" id="compare" data-tone="paper" aria-labelledby="cmp-title">
    <div class="container">
      <header class="cmp__head"><p class="label">{"Side by side" if en else "Lado a lado"}</p><h2 id="cmp-title" class="cmp__title">{cmp_title}</h2></header>
      <div class="cmp__wrap" role="region" aria-labelledby="cmp-title" tabindex="0">
        <table class="cmp__table">
          <thead><tr>{"".join(f'<th scope="col">{t}</th>' for t in T)}</tr></thead>
          <tbody>{trs}
          </tbody>
        </table>
      </div>
      <p class="cmp__vat">{vat}</p>
    </div>
  </section>'''


# ---------------------------------------------------------------- features
FEAT_GROUPS = {
 'en': [
  ('work', 'Work', ['internet', 'table-chair', 'meeting-room', 'print', 'locker']),
  ('rest', 'Rest', ['coffee', 'lounge', 'wellbeing', 'art-culture']),
  ('care', 'Access &amp; care', ['location', 'hours', 'pet', 'cleaning', 'staff', 'community']),
 ],
 'pt': [
  ('work', 'Trabalho', ['internet', 'table-chair', 'meeting-room', 'print', 'locker']),
  ('rest', 'Pausa', ['coffee', 'lounge', 'wellbeing', 'art-culture']),
  ('care', 'Acesso e cuidado', ['location', 'hours', 'pet', 'cleaning', 'staff', 'community']),
 ],
}
FEAT_NOTE = {   # only what the live site or the client's answers say
 'en': {'table-chair': 'On every dedicated desk. Bring your monitor or rent one from us.',
        'meeting-room': 'For members, and by the hour for non-members (20€ / hour).',
        'coffee': 'Free coffee and tea in a fully-equipped kitchen.',
        'lounge': 'Lounge areas indoors and an outdoor terrace.',
        'art-culture': 'Quirky artwork and small details in every corner.',
        'location': 'A quiet street, a 5-minute walk from Rato and the Estrela Park.',
        'hours': 'Around the clock with a dedicated desk or a private office. Hot desks: Monday to Friday, 9h–18h.',
        'staff': 'On site Monday to Friday, 9:00–18:00.',
        'community': 'Activities that bring people together.'},
 'pt': {'table-chair': 'Em todas as secretárias dedicadas. Traz o teu monitor ou aluga um connosco.',
        'meeting-room': 'Para membros e, à hora, para quem não é membro (20€ / hora).',
        'coffee': 'Café e chá numa cozinha totalmente equipada.',
        'lounge': 'Zonas de lounge e uma esplanada exterior.',
        'art-culture': 'Peças de arte originais e pequenos detalhes em cada canto.',
        'location': 'Numa rua calma, a 5 minutos do Largo do Rato e do Jardim da Estrela.',
        'hours': 'A qualquer hora com secretária dedicada ou escritório privado. Hot desk: segunda a sexta, 9h–18h.',
        'staff': 'No local de segunda a sexta, das 9h00 às 18h00.',
        'community': 'Atividades que aproximam as pessoas.'},
}


def features(lang, c):
    en = lang == 'en'
    names = dict(c['features'])
    floors = ([('Ground floor', 'The shared desks, the lounge areas, the kitchen and the outdoor terrace.', 'lounge-window-plants', ('Memberships', '/memberships/')),
               ('Floor −1', 'The four private offices, furnished and ready for teams of up to 20 people.', 'private-office-wood-door', ('Private offices', '/private-offices/'))] if en else
              [('Piso térreo', 'As secretárias partilhadas, as zonas lounge, a cozinha e a esplanada.', 'lounge-window-plants', ('Planos', '/pt/planos/')),
               ('Piso −1', 'Os quatro escritórios privados, mobilados e prontos para equipas até 20 pessoas.', 'private-office-wood-door', ('Escritórios privados', '/pt/escritorios-privados/'))])
    fl = ''.join(f'''
        <article class="fl__card">
          <figure class="fl__pic">{img(p, lang, "(min-width: 900px) 40vw, 100vw")}</figure>
          <div class="fl__copy"><h3 class="fl__name">{n}</h3><p>{t}</p><a class="link" href="{h}">{l}{ARROW}</a></div>
        </article>''' for n, t, p, (l, h) in floors)
    groups = ''
    for gid, gname, keys in FEAT_GROUPS[lang]:
        items = ''.join(f'\n            <li><img class="ft-ic" src="/img/icons/{k}.webp" width="64" height="64" alt="" loading="lazy" decoding="async">'
                        f'<div><h4 class="fg__name">{names[k]}</h4>{"<p>" + FEAT_NOTE[lang][k] + "</p>" if k in FEAT_NOTE[lang] else ""}</div></li>' for k in keys)
        groups += f'''
        <div class="fg__group" id="{gid}">
          <h3 class="fg__h">{gname}</h3>
          <ul class="fg__list">{items}
          </ul>
        </div>'''
    t_fl = 'Two <span class="tw-hl">floors</span>' if en else 'Dois <span class="tw-hl">pisos</span>'
    t_fg = 'Every <small class="heading-aside">feature,</small> <span class="tw-hl">in detail</span>' if en else 'Todas <small class="heading-aside">as</small> <span class="tw-hl">características</span>'
    return f'''
  <!-- ============================================ Two floors (content map: ground floor + floor −1) -->
  <section class="section fl" id="floors" data-tone="linen" aria-labelledby="fl-title">
    <div class="container">
      <header class="fl__head"><p class="label">{"The space" if en else "O espaço"}</p><h2 id="fl-title" class="fl__title">{t_fl}</h2></header>
      <div class="fl__grid">{fl}
      </div>
    </div>
  </section>

  <!-- ============================================ The client's features, grouped (work · rest · access & care) -->
  <section class="section fg" id="all-features" data-tone="sage" aria-labelledby="fg-title">
    <div class="container">
      <header class="fg__head"><p class="label">{"Features" if en else "Características"}</p><h2 id="fg-title" class="fg__title">{t_fg}</h2></header>
      <div class="fg__groups">{groups}
      </div>
    </div>
  </section>'''


# ---------------------------------------------------------------- about
def about(lang, c, community):
    en = lang == 'en'
    v = c['values']
    t = 'Our <span class="tw-hl">values</span>' if en else 'Os <small class="heading-aside">nossos</small> <span class="tw-hl">valores</span>'
    values = f'''
  <!-- ============================================ Our values (resvescowork.pt, word for word) -->
  <section class="section vl" id="values" data-tone="linen" aria-labelledby="vl-title">
    <div class="container vl__grid">
      <div class="vl__copy">
        <p class="label">{"About Resvés" if en else "Sobre o Resvés"}</p>
        <h2 id="vl-title" class="vl__title">{t}</h2>
        <p class="vl__big">{v[1]}</p>
        <p class="vl__close">{v[2]}</p>
      </div>
      <div class="vl__pics">
        <figure class="vl__pic">{img("kitchen-coffee-corner", lang, "(min-width: 900px) 30vw, 100vw")}</figure>
        <figure class="vl__pic vl__pic--b">{img("lounge-window-plants", lang, "(min-width: 900px) 20vw, 60vw")}</figure>
      </div>
    </div>
  </section>'''
    # community: the reviews carousel, with its own title here (the hero already says "not alone")
    cm = community
    cm = cm.replace(' tm--light', '').replace('id="community" data-tone="paper"', 'id="community" data-tone="dark"').replace(' tm--dark', '').replace(' tm--panel', '').replace('id="community" data-tone="dark"', 'id="community" data-tone="sage"')   # the dark header + floating carousel is the offices page's own (v99)
    cm = re.sub(r'<h2 id="community-title".*?</h2>', (
        '<h2 id="community-title" class="tm__title"><span class="sx__l1"><span>' + ('Our members,' if en else 'Os nossos membros,') +
        '</span></span> <span class="sx__l2"><span><small class="heading-aside">' + ('in their' if en else 'nas suas') + '</small> <span class="tw-hl">' +
        ('words' if en else 'palavras') + '</span></span></span></h2>'), cm, flags=re.S)
    cm = re.sub(r'(<div class="tm__intro[^>]*>).*?(</div>)', r'\g<1>' + (
        '<p class="tm__quote">“It’s all about the people”</p><p>' + (
            'We often hear from our members that the energy here feels special. We say it’s because of the people.' if en else
            'Ouvimos bastante vezes dos nossos membros que a energia do espaço é especial. E nós respondemos sempre - é por causa das pessoas.') + '</p>') + r'\g<2>', cm, count=1, flags=re.S)
    return values + '\n  ' + cm


# ---------------------------------------------------------------- shell
def build(key, lang):
    c = HOME[lang]; p = PAGE[(key, lang)]; en = lang == 'en'
    url_en, url_pt = URLS[key]; url = url_en if en else url_pt
    src = (PAGES / ('home.html' if en else 'pt/home.html')).read_text()
    src = re.sub(r'(?<=["\s,])(?:\.\./)*(design-system|img|assets|fonts)/', r'/\1/', src)   # absolute paths (pages live at /x/ and /pt/x/)
    head_end = src.index('<header class="lp-header"')
    head, rest = src[:head_end], src[head_end:]
    # head
    head = re.sub(r'<title>.*?</title>', f'<title>{p["title"]}</title>', head)
    for prop, val in (('name="description"', p['desc']), ('property="og:title"', p['title']), ('property="og:description"', p['desc']), ('property="og:url"', SITE + url)):
        head = re.sub(rf'(<meta {prop} content=")[^"]*', lambda m: m.group(1) + val, head)
    head = re.sub(r'<link rel="canonical"[^>]*>', f'<link rel="canonical" href="{SITE}{url}">', head)
    for hl, u in (('en', url_en), ('pt-PT', url_pt), ('x-default', url_en)):
        head = re.sub(rf'(<link rel="alternate" hreflang="{hl}" href=")[^"]*', lambda m: m.group(1) + SITE + u, head)
    head = re.sub(r'<script type="application/ld\+json">\s*\{"@context": "https://schema.org", "@type": "WebSite".*?</script>\n?', '', head, flags=re.S)
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Resvés Cowork", "item": SITE + ('/' if en else '/pt/')},
        {"@type": "ListItem", "position": 2, "name": p['crumb'], "item": SITE + url}]}
    head = head.replace('</head>', '<script type="application/ld+json">\n' + json.dumps(crumbs, ensure_ascii=False) + '\n</script>\n</head>')
    head = head.replace('<body class="lp hp">', f'<body class="lp hp ip ip--{key}">')
    # language switch → this page's twin (header and footer)
    rest = re.sub(r'(<nav class="lang"[^>]*><a href=")/(" lang="en")', rf'\g<1>{url_en}\2', rest)
    rest = re.sub(r'(<a href=")/pt/(" lang="pt-PT")', rf'\g<1>{url_pt}\2', rest)
    # header: this page is the current one
    rest = rest.replace(f'<li><a href="{url}">', f'<li><a href="{url}" aria-current="page">', 1)
    # preloader arch: this page's first slide (the intro opens straight into it, no swap)
    head = re.sub(r'<img class="preloader__still[^"]*" src="[^"]*"(?: srcset="[^"]*" sizes="[^"]*")? width="\d+" height="\d+"',
                  f'<img class="preloader__still" src="/img/{p["photos"][0]}-1600.webp" width="1600" height="1067"', head, count=1)
    # hero: photo slides, the page's title, facts and actions
    hero_i = rest.index('<section class="sf-hero'); hero_j = rest.index('</section>', hero_i) + len('</section>')
    # v125: the homepage hero is its own (centred, dome); inner pages keep the pinned hero → arch intro, taken
    # from the offices page source and normalised (absolute paths, facts instead of the price, no offices label)
    off = (PAGES / ('private-offices.html' if en else 'pt/escritorios-privados.html')).read_text()
    oi = off.index('<section class="sf-hero'); oj = off.index('</section>', oi) + len('</section>')
    hero = off[oi:oj]
    hero = re.sub(r'([\s",])(?:\.\./)?((?:img|assets)/)', r'\1/\2', hero)
    hero = re.sub(r'<p class="uh__price".*?</p>', '<ul class="uh__facts"></ul>', hero, count=1, flags=re.S)
    hero = re.sub(r'\s*<p class="label un__eyebrow"[^>]*>[^<]*</p>', '', hero, count=1)
    hero = re.sub(r'\s*<p class="lp-price">.*?</p>', '', hero, count=1, flags=re.S)
    hero = hero.replace(' data-carry-src', '').replace('<p class="uh__sub" data-acf="hero_subtitle">', '<p class="uh__sub">')
    visit = f'<a class="btn btn--primary" href="{c["contact"]}" data-open-dialog="visit" data-plan="coworking">{c["cta"]}{ARROW}</a>'
    hero = re.sub(r'<div class="uh__actions">.*?</div>', lambda m: f'<div class="uh__actions">\n                {visit}\n                <a class="btn btn--on-dark" href="#">x{ARROW}</a>\n              </div>', hero, count=1, flags=re.S)
    hero = re.sub(r'<div class="actions" data-page-cta>.*?</div>', lambda m: f'<div class="actions" data-page-cta>\n            {visit}\n            <a class="btn btn--outline" href="#">x{ARROW}</a>\n          </div>', hero, count=1, flags=re.S)
    rest = rest[:hero_i] + hero + rest[hero_j:]
    hero_j = hero_i + len(hero)
    slides = ''.join(f'\n        <div class="hs{" is-on" if k == 0 else ""}" data-hs data-duration="4">{img(n, lang, "100vw", lazy=k > 0).replace("<img ", "<img fetchpriority=\"high\" " if k == 0 else "<img ", 1)}</div>' for k, n in enumerate(p['photos']))
    hero = re.sub(r'(data-acf="hero_slides">).*?(\s*<div class="sf-hero__shade")', lambda m: m.group(1) + slides + m.group(2), hero, flags=re.S)
    hero = re.sub(r'(<p class="uh__kicker[^>]*>)[^<]*', lambda m: m.group(1) + p['kicker'], hero)
    hero = re.sub(r'<h1 id="hero-title".*?</h1>', lambda m: (
        f'<h1 id="hero-title" class="uh__title"><span class="uh__l1 sf-hero__half sf-hero__half--a"><span class="ln"><span>{p["h1_a"]}</span></span></span> '
        f'<span class="uh__rule" aria-hidden="true"></span> <span class="uh__l2 sf-hero__half sf-hero__half--b"><span class="ln"><em>{p["h1_b"]}</em></span></span></h1>'), hero, flags=re.S)
    hero = re.sub(r'<p class="uh__sub">.*?</p>', lambda m: f'<p class="uh__sub">{p["sub"]}</p>', hero, flags=re.S)
    hero = re.sub(r'<ul class="uh__facts">.*?</ul>', lambda m: '<ul class="uh__facts">' + ''.join(f'<li>{f}</li>' for f in p['facts']) + '</ul>', hero, flags=re.S)
    hero = re.sub(r'(<div class="uh__actions">.*?<a class="btn btn--on-dark" href=")[^"]*(">)[^<]*', lambda m: m.group(1) + p['b2'][1] + m.group(2) + p['b2'][0], hero, count=1, flags=re.S)
    hero = re.sub(r'<span class="visually-hidden">[^<]*</span>', '<span class="visually-hidden">' + ('Pause the slideshow' if en else 'Pausar as imagens') + '</span>', hero)
    # intro statement
    w = p['intro']
    t1 = ' '.join(f'<span class="w" style="--w:{k}">{x}</span>' for k, x in enumerate(w[:4]))
    t2 = f'<span class="tw-hl"><span class="w" style="--w:4">{w[4]}</span></span>'
    t3 = f'<small class="heading-aside w" style="--w:5">{w[5]}</small> <span class="w" style="--w:6">{w[6]}</span>'
    hero = re.sub(r'<h2 id="intro-title".*?</h2>', lambda m: f'<h2 id="intro-title" class="un__title"><span class="un__t1">{t1}</span> <span class="un__t2">{t2}</span> <em class="un__t3">{t3}</em></h2>', hero, flags=re.S)
    hero = re.sub(r'(<figure class="un__frame" data-oc-slot aria-hidden="true">)<img[^>]*>', lambda m: m.group(1) + f'<img src="/img/{p["photos"][0]}-1600.webp" width="1600" height="1067" alt="" loading="lazy" decoding="async">', hero)
    hero = re.sub(r'(<figure class="un__thumb">)<img[^>]*>', lambda m: m.group(1) + img(p['thumb'], lang, '(min-width: 900px) 20vw, 60vw'), hero)
    hero = re.sub(r'<a class="un__caption"[^>]*>[^<]*</a>', f'<a class="un__caption" href="{p["caption"][1]}">{p["caption"][0]}</a>', hero)
    hero = re.sub(r'(<p class="un__text"[^>]*>)[^<]*', lambda m: m.group(1) + p['intro_text'], hero)
    hero = re.sub(r'(<div class="actions" data-page-cta>.*?<a class="btn btn--outline" href=")[^"]*(">)[^<]*', lambda m: m.group(1) + p['b2'][1] + m.group(2) + p['b2'][0], hero, count=1, flags=re.S)
    # body: page sections, then the shared visit block (contact + map)
    after = rest[hero_j:]
    ct_i = after.index('<!-- ============================================ 07 · Contact')
    cm_i = after.index('<section class="section tm'); cm_j = after.index('</section>', cm_i) + len('</section>')
    community = after[cm_i:cm_j]
    body = {'memberships': lambda: memberships(lang, c), 'features': lambda: features(lang, c), 'about': lambda: about(lang, c, community)}[key]()
    html = head + rest[:hero_i] + hero + '\n' + body + '\n\n  ' + after[ct_i:]
    out = PAGES / (f'{key}.html' if en else f'pt/{key}.html')
    out.write_text(html)
    return out


ROUTES = {f'{u.strip("/")}/index.html': (f'{k}.html' if u == URLS[k][0] else f'pt/{k}.html') for k in URLS for u in URLS[k]}

if __name__ == '__main__':
    for k in URLS:
        for l in ('en', 'pt'):
            print('wrote', build(k, l).relative_to(ROOT))
