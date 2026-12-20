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
from make_home import C as HOME, ARROW, PORTAL, FEAT_NOTE, partners_html, un_two_columns

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ROOT / 'pages'
SITE = 'https://resvescowork.pt'

ALT = {
 'en': {'kitchen-coffee-corner': 'Kitchen corner with a coffee station, yellow chairs and a wall of postcards',
        'lounge-window-plants': 'Lounge by the street window in Campo de Ourique, with plants, a grey sofa and yellow cushions',
        'meeting-room': 'Meeting room with a long table and chairs, where workshops and gatherings take place',
        'plant-wall-art': 'White wall with hanging plants and small framed prints above a desk',
        'private-office-whiteboard': 'Private office with desks along the wall and a whiteboard',
        'private-office-wood-door': 'Private office with a wooden door, a shared worktable and black task chairs',
        'community-coworking': 'The main floor under the skylight: members at the long desks, hanging plants and framed prints',
        'focus-desk-headphones': 'A member working with headphones at a desk under hanging plants and colourful art',
        'members-at-desk-art': 'Two members working at a shared wooden desk beside framed portraits',
        'reception-team': 'The wooden reception desk with the team, yellow ducts and a neon sign'},
 'pt': {'kitchen-coffee-corner': 'Canto da cozinha com estação de café, cadeiras amarelas e uma parede de postais',
        'lounge-window-plants': 'Sala de estar junto à montra, em Campo de Ourique, com plantas, sofá cinzento e almofadas amarelas',
        'meeting-room': 'Sala de reunião com mesa comprida e cadeiras, onde decorrem workshops e encontros',
        'plant-wall-art': 'Parede branca com plantas suspensas e pequenos quadros por cima de uma secretária',
        'private-office-whiteboard': 'Escritório privado com secretárias junto à parede e um quadro branco',
        'private-office-wood-door': 'Escritório privado com porta de madeira, mesa de trabalho partilhada e cadeiras pretas',
        'community-coworking': 'O piso principal sob a claraboia: membros nas mesas compridas, plantas suspensas e quadros',
        'focus-desk-headphones': 'Uma pessoa a trabalhar de auscultadores numa secretária sob plantas suspensas e arte colorida',
        'members-at-desk-art': 'Duas pessoas a trabalhar numa mesa de madeira partilhada, ao lado de retratos emoldurados',
        'reception-team': 'A receção em madeira com a equipa, condutas amarelas e um letreiro néon'},
}

URLS = {'memberships': ('/membership/', '/pt/planos/'), 'features': ('/the-space/', '/pt/o-espaco/'), 'about': ('/about/', '/pt/sobre-nos/'),
        'contact': ('/contact/', '/pt/contacto/')}   # v325: Contact (PAGE_UX_SPECIFICATIONS §6, BOOKING_ARCHITECTURE §3)

PAGE = {
 # v325 Contact — main message from the spec ("Come by for a coffee and we'll show you around"); visits Mon–Fri
 # 9:00–18:00 and the team on site 9:00–18:00 as the homepage's contact block already says; no reply time (MISSING)
 ('contact', 'en'): dict(
  title='Contact Us and Book a Visit | Resvés Cowork',
  desc='Book a visit to Resvés Cowork in Campo de Ourique, Lisbon: Rua Saraiva de Carvalho 1C, 5 minutes from Rato metro. Or write on WhatsApp, call +351 932 034 939 or email us.',
  crumb='Contact', photos=['lounge-window-plants', 'kitchen-coffee-corner', 'plant-wall-art', 'meeting-room'],
  kicker='Contact · Campo de Ourique, Lisbon',
  h1_a='Come by <small class="heading-aside">for</small>', h1_b='<span class="uh__hl">a coffee.</span>',
  sub='We’ll show you around.<br><mark class="uh__mark">Visits Monday to Friday, 10:00–17:00.</mark>',
  facts=['<b>5 min</b> from Rato metro', 'Team on site <b>9:00–18:00</b>', '<b>WhatsApp</b>, phone or email', 'Campo de Ourique'],
  b2=('WhatsApp', 'https://wa.me/351932034939'),
  intro=['Book', 'a', 'visit,', 'ask', 'a question', 'or find', 'your way here.'],
  intro_text='Tell us which day suits you and what you’re looking for. We will confirm your visit by email.',
  thumb='kitchen-coffee-corner', caption=('Book a visit', '#book'),
 ),
 ('contact', 'pt'): dict(
  title='Contactos e Marcação de Visitas | Resvés Cowork',
  desc='Marque uma visita ao Resvés Cowork em Campo de Ourique, Lisboa: Rua Saraiva de Carvalho 1C, a 5 minutos do metro do Rato. Ou fale connosco por WhatsApp, telefone +351 932 034 939 ou email.',
  crumb='Contacto', photos=['lounge-window-plants', 'kitchen-coffee-corner', 'plant-wall-art', 'meeting-room'],
  kicker='Contacto · Campo de Ourique, Lisboa',
  h1_a='Passe <small class="heading-aside">por cá para</small>', h1_b='<small class="heading-aside">um</small> <span class="uh__hl">café.</span>',
  sub='Mostramos-lhe o espaço.<br><mark class="uh__mark">Visitas de segunda a sexta, das 10h00 às 17h00.</mark>',
  facts=['<b>5 min</b> do metro do Rato', 'Equipa no local <b>9h00–18h00</b>', '<b>WhatsApp</b>, telefone ou email', 'Campo de Ourique'],
  b2=('WhatsApp', 'https://wa.me/351932034939'),
  intro=['Marque', 'uma', 'visita,', 'faça', 'uma pergunta', 'ou descubra', 'como chegar.'],
  intro_text='Diga-nos que dia lhe dá jeito e o que procura. Confirmamos a sua visita por email.',
  thumb='kitchen-coffee-corner', caption=('Marcar visita', '#book'),
 ),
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
  sub='Escolha uma membership que se adeque a si e, se não encontrar o que procura, fale connosco.',
  facts=['Passe diário <b>25€</b>', 'Mensal desde <b>205€</b>', 'Secretária própria desde <b>255€</b>', 'Preços sem IVA'],
  b2=('Escritórios privados', '/pt/escritorios-privados/'),
  intro=['Todos', 'os', 'planos', 'lado a lado,', 'com o preço,', 'de um só dia', 'a um ano.'],
  intro_text='Passes e hot desk mensal para semanas flexíveis, uma secretária só sua, espaço para equipas de passagem e uma morada para a sua empresa. Os escritórios privados têm a sua própria página.',
  thumb='kitchen-coffee-corner', caption=('Comparar os planos', '#compare'),
 ),
 ('features', 'en'): dict(
  title='Coworking Features in Campo de Ourique | Resvés Cowork',
  desc='Meeting room, phone booths, ergonomic chairs, coffee and tea, lounge areas, a terrace and 24/7 access for members with a desk. Coworking in Campo de Ourique, Lisbon.',
  crumb='The space', photos=['meeting-room', 'kitchen-coffee-corner', 'lounge-window-plants', 'plant-wall-art'],
  kicker='The space · Campo de Ourique, Lisbon',
  h1_a='Everything <small class="heading-aside">you need,</small>', h1_b='<small class="heading-aside">on</small> <span class="uh__hl">two floors</span>',
  sub='Desks, phone booths and a meeting room. Free coffee and a terrace.',
  facts=['<b>84</b> desks', '<b>4</b> private offices', '<b>24/7</b> with a desk or office', '<b>5 min</b> from Rato'],
  b2=('Memberships', '/membership/'),
  intro=['Two', 'floors,', 'each', 'with', 'its own job:', 'work and rest on the ground floor,', 'offices one floor down.'],
  intro_text='The ground floor holds the shared desks, the lounge areas, the kitchen and the terrace. The four private offices are one floor down.',
  thumb='lounge-window-plants', caption=('The two floors', '#floors'),
 ),
 ('features', 'pt'): dict(
  title='O Espaço de Coworking em Campo de Ourique | Resvés Cowork',
  desc='Sala de reuniões, phone booths, cadeiras ergonómicas, café e chá, zonas lounge, esplanada e acesso 24/7 com secretária. Coworking em Campo de Ourique, Lisboa.',
  crumb='O espaço', photos=['meeting-room', 'kitchen-coffee-corner', 'lounge-window-plants', 'plant-wall-art'],
  kicker='O espaço · Campo de Ourique, Lisboa',
  h1_a='Tudo <small class="heading-aside">o que precisa,</small>', h1_b='<small class="heading-aside">em</small> <span class="uh__hl">dois pisos</span>',
  sub='Secretárias, phone booths e sala de reuniões. Café grátis e esplanada.',
  facts=['<b>84</b> lugares', '<b>4</b> escritórios privados', '<b>24/7</b> com secretária ou escritório', '<b>5 min</b> do Rato'],
  b2=('Planos', '/pt/planos/'),
  intro=['Dois', 'pisos,', 'cada', 'um', 'com a sua função:', 'trabalho e pausa no piso térreo,', 'escritórios um piso abaixo.'],
  intro_text='No piso térreo ficam as secretárias partilhadas, as zonas lounge, a cozinha e a esplanada. Os quatro escritórios privados ficam um piso abaixo.',
  thumb='lounge-window-plants', caption=('Os dois pisos', '#floors'),
 ),
 ('about', 'en'): dict(
  title='About Us and Our Community | Resvés Cowork',
  desc='Resvés is a locally-owned coworking space in Campo de Ourique, Lisbon, open since 2019. Our values, our community and what members say about working here.',
  crumb='About and community', photos=['lounge-window-plants', 'kitchen-coffee-corner', 'plant-wall-art', 'private-office-wood-door'],
  kicker='About &amp; community · Campo de Ourique, Lisbon',
  h1_a='It’s all <small class="heading-aside">about</small>', h1_b='<small class="heading-aside">the</small> <span class="uh__hl">people</span>',
  sub='Work independently,<br><mark class="uh__mark">not alone.</mark>',
  facts=['Since <b>2019</b>', '<b>4.9</b> on Google', '<b>84</b> desks', 'Locally owned'],
  b2=('The space', '/the-space/'),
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
  intro_text='O nosso objetivo é criar um espaço onde as pessoas se sentem acolhidas, onde lhes é dada uma boa base para produzir, criar, inspirarem-se e crescerem.',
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


MS = {   # v348 Memberships, after studiomodular.be's first sections: hero with two framed photos, a headline split by photos
         # that open with the scroll, the plans as "case" cards (photo, name, price line, what's in it). Copy = the site's own.
 'en': dict(h1='Coworking is all about <span class="tw-hl">flexibility.</span>', cmp=('Compare the plans', '#compare'),
            split=[('Every plan', 'private-office-whiteboard'), ('from a single day', 'lounge-window-plants'), ('to a year.', 'private-office-wood-door')],
            split_label='Every plan, from a single day to a year.', film_title='Every plan, <span class="tw-hl">from a single day to a year.</span>', vat='Prices are shown without VAT.', more='What’s in it', plans_title='Pick <small class="heading-aside">your</small> <span class="tw-hl">plan</span>'),
 'pt': dict(h1='Coworking é <span class="tw-hl">flexibilidade</span> acima de tudo.', cmp=('Comparar os planos', '#compare'),
            split=[('Todos os planos', 'private-office-whiteboard'), ('de um só dia', 'lounge-window-plants'), ('a um ano.', 'private-office-wood-door')],
            split_label='Todos os planos, de um só dia a um ano.', film_title='Todos os planos, <span class="tw-hl">de um só dia a um ano.</span>', vat='Os preços não incluem IVA.', more='O que inclui', plans_title='Escolha <small class="heading-aside">o seu</small> <span class="tw-hl">plano</span>'),
}
MS_PICS = [('community-coworking', 'kitchen-coffee-corner'), ('plant-wall-art', 'lounge-window-plants'),
           ('meeting-room', 'community-coworking'), ('private-office-wood-door', 'private-office-whiteboard')]


def _pic(n, cls, sizes, lazy=True):
    lz = ' loading="lazy"' if lazy else ''
    return (f'<img class="{cls}" src="/img/{n}-800.webp" srcset="/img/{n}-800.webp 800w, /img/{n}-1600.webp 1600w" sizes="{sizes}" '
            f'width="1600" height="1067" alt=""{lz} decoding="async">')


def memberships_hero(lang, p, visit):
    """v372 after mojostudio.co's first screen: centred, huge type — a small line, a medium line, then
    FROM A DAY / [tilted film] [tilted sticker word that turns] / TO A YEAR, soft rings behind. On scroll the film
    straightens and opens to the content box with the intro on it (v371)."""
    en = lang == 'en'
    words = (['day pass', 'hot desk', 'own desk', 'team space', 'virtual office'] if en else
             ['passe diário', 'hot desk', 'secretária', 'espaço de equipa', 'escritório virtual'])
    rot = ''.join(f'<span class="mj__w{" is-on" if k == 0 else ""}" data-t="{w}">{w}</span>' for k, w in enumerate(words))
    s1, s2, b1, b2 = (('Coworking is all about', 'flexibility', 'from a day', 'to a year.') if en else
                      ('Coworking é tudo sobre', 'flexibilidade', 'de um dia', 'a um ano.'))
    label = (f'{s1} {s2}, {b1} {b2}')
    # v397: the offices' hero type — big caps, the small words set light between them, one accent word in clay
    sm = lambda w: f'<small class="heading-aside">{w}</small>'
    s1 = s1.split(' ', 1); s1 = f'{s1[0]}{sm(s1[1])}'
    s2 = f'<span class="fh__acc">{s2}</span>'
    # v398: FROM A DAY / TO A YEAR stay whole and big, as before
    star = '<svg class="mj__star mj__star--{n}" viewBox="0 0 40 40" aria-hidden="true"><path d="M20 2 C21 14 26 19 38 20 C26 21 21 26 20 38 C19 26 14 21 2 20 C14 19 19 14 20 2Z"/></svg>'
    return f"""<section class="mj mj--c" id="top" data-tone="paper" aria-labelledby="hero-title" data-acf="hero" data-mj>
    <div class="mj__pin">
      <div class="container mj__wrap">
        <h1 id="hero-title" class="mj__title" aria-label="{label}" data-acf="hero_title">
          <span class="mj__s1" aria-hidden="true">{s1}</span>
          <span class="mj__s2" aria-hidden="true">{s2}</span>
          <span class="mj__big" aria-hidden="true">{b1}</span>
          <span class="mj__mid" aria-hidden="true"><span class="mj__slot" data-mj-slot></span><span class="mj__stk"><span class="mj__rot" data-mj-rot>{rot}</span></span></span>
          <span class="mj__big" aria-hidden="true">{b2}</span>
        </h1>
        <p class="mj__sub" data-acf="hero_subtitle">{p["sub"]}</p>
        <div class="mj__actions">{visit}<a class="mj__jump" href="#compare">{MS[lang]["cmp"][0]}<svg aria-hidden="true" viewBox="0 0 16 16"><path d="M8 2v11M3 8.5 8 13.5l5-5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></a></div>
      </div>
      <figure class="mj__film" data-mj-film><video aria-hidden="true" muted loop playsinline autoplay preload="metadata" poster="/img/hero/hero-office-desks.webp"><source src="/img/hero/hero-office-desks-640.mp4" type="video/mp4"></video>
        <figcaption class="mj__over" data-acf="intro"><h2 class="mj__otitle" data-acf="intro_title">{MS[lang]["film_title"]}</h2><p class="mj__otext" data-acf="intro_text">{p["intro_text"]}</p></figcaption></figure>
      <ul class="visually-hidden">{"".join(f"<li>{f}</li>" for f in p["facts"])}</ul>
    </div>
  </section>"""


def ms_split(lang):
    """the headline split by photos that open as it scrolls through (studiomodular's 'Van strategie / tot implementatie')"""
    t = MS[lang]
    parts = ''.join(f'<span class="msp__line"><span class="msp__w">{w}</span><span class="msp__img" style="--k:{k}">{_pic(n, "", "20vw")}</span></span>'
                    for k, (w, n) in enumerate(t['split']))
    return f'''
  <!-- ============================================ v348 split headline -->
  <section class="section msp" id="intro" data-tone="paper" aria-label="{t["split_label"]}" data-acf="intro_statement">
    <div class="container"><p class="msp__title" aria-hidden="true" data-msp>{parts}</p><p class="visually-hidden">{t["split_label"]}</p></div>
  </section>'''


# v404: shorter card copy on the Memberships page (the homepage keeps the client's full lines). Every fact stays —
# prices, access hours, 24/7, capacity, what's included — and the plan names keep the search terms; only the
# wording is tightened. PT in the formal register.
MS_SHORT = {
 'en': [dict(line='For individuals who need a flexible desk.', text='Shared hot desks, lounge areas and phone booths.',
             note='Except national holidays.', spec=[('Access', 'Mon–Fri, <span class="nw">9h–18h</span>'), ('Desk', 'Shared'), ('Term', 'A day to a month')]),
        dict(line='Your own desk, for stability &amp; community.', text='An ergonomic chair comes with it. Bring your monitor or rent one from us.',
             note='', spec=[('Access', '24/7'), ('Desk', 'Your own'), ('Term', 'Monthly')]),
        dict(line='For teams working on a project together.', text='Tailored space for remote or hybrid teams spending a few days or weeks in Lisbon.',
             note='', spec=[('Access', 'Upon request'), ('Desk', 'For your team'), ('Term', 'Days or weeks')]),
        dict(line='Fewer distractions, more collaboration.', text='Furnished offices with ergonomic chairs and premium worktables, plus the meeting room, phone booths, events and coffee &amp; tea.',
             note='', spec=[('Access', '24/7'), ('Desk', 'Private, up to 20'), ('Term', 'Monthly')])],
 'pt': [dict(line='Para profissionais que precisam de uma desk flexível.', text='Mesas partilhadas, zonas de lounge e phone booths.',
             note='Exceto feriados nacionais.', spec=[('Acesso', 'Seg–Sex, <span class="nw">9h–18h</span>'), ('Secretária', 'Partilhada'), ('Duração', 'Um dia a um mês')]),
        dict(line='Uma desk só sua, com estabilidade e comunidade.', text='Inclui cadeira ergonómica. Traga o seu monitor ou alugue um connosco.',
             note='', spec=[('Acesso', '24/7'), ('Secretária', 'Só sua'), ('Duração', 'Mensal')]),
        dict(line='Para equipas a trabalhar num projeto em conjunto.', text='Espaço à medida para equipas remotas ou híbridas que passam alguns dias ou semanas em Lisboa.',
             note='', spec=[('Acesso', 'Sob pedido'), ('Secretária', 'Para a equipa'), ('Duração', 'Dias ou semanas')]),
        dict(line='Menos distrações, mais colaboração.', text='Escritórios mobilados com cadeiras ergonómicas e mesas premium, mais a sala de reuniões, phone booths, eventos e café &amp; chá.',
             note='', spec=[('Acesso', '24/7'), ('Secretária', 'Privada, até 20'), ('Duração', 'Mensal')])],
}


# v463: the client's own icon family on the plan facts (Access · Desk · Term)
SPEC_IC = ['<img class="msc__ic" src="/img/icons/hours.webp" width="64" height="64" alt="" loading="lazy" decoding="async">',
           '<img class="msc__ic" src="/img/icons/table-chair.webp" width="64" height="64" alt="" loading="lazy" decoding="async">',
           '<svg class="msc__ic" aria-hidden="true"><use href="#wi-calendar"/></svg>']


def ms_card(p, c, pid, k, extra_id=''):
    name, href, kind = p['cta']
    attrs = {'ext': f'href="{href}" rel="noopener"', 'visit': f'href="{c["contact"]}" data-open-dialog="visit" data-plan="dedicated-desk"',
             'anchor': 'href="#contact"', 'page': f'href="{href}"'}[kind]
    a, b = MS_PICS[k]
    price = f'{p["from_"] + " " if p["from_"] else ""}<b>{p["price"]}</b>{" " + p["per"] if p["per"] else ""}'
    rows = ''.join(f'<li><span>{x}</span><b>{y}</b></li>' for x, y in p['rows'])
    tags = (f'<ul class="msc__rows">{rows}</ul>' if rows else '') + (f'<p class="msc__note">{p["note"]}</p>' if p['note'] and not p.get('spec') else '')
    pre = f'<span id="{extra_id}" class="mb__anchor" aria-hidden="true"></span>' if extra_id else ''
    return (f'\n        <article class="msc{" msc--featured" if p.get("featured") else ""}" id="{pid}" style="--k:{k}">{pre}'
            f'<figure class="msc__pic" aria-hidden="true">{_pic(a, "msc__a", "(min-width: 900px) 42vw, 100vw")}{_pic(b, "msc__b", "(min-width: 900px) 42vw, 100vw")}'
            f'<span class="msc__num">{k + 1:02d}</span></figure>'
            f'<div class="msc__body"><p class="msc__price">{price}</p><h3 class="msc__name">{p["name"]}</h3><p class="msc__line">{p["line"]}</p>'
            + (('<dl class="msc__spec">' + ''.join(f'<div>{SPEC_IC[i]}<dt>{a}</dt><dd>{b}' + (f'<small>{p["note"]}</small>' if i == 0 and p['note'] else '') + '</dd></div>' for i, (a, b) in enumerate(p['spec'])) + '</dl>') if p.get('spec') else '')
            + f'<p class="msc__text">{p["text"]}</p>{tags}'
            f'<a class="btn {"btn--primary" if p.get("featured") else "btn--outline"}" {attrs}>{name}{ARROW}</a></div></article>')


def pk_card(p, c, pid, k, extra_id=''):
    """v511 Memberships 'Pick your plan' after the Features floors: a white card — the plan's name, its facts as a
    chip line and the round arrow on top, a large photo, then price, price list and the call."""
    name, href, kind = p['cta']
    attrs = {'ext': f'href="{href}" rel="noopener"', 'visit': f'href="{c["contact"]}" data-open-dialog="visit" data-plan="dedicated-desk"',
             'anchor': 'href="#contact"', 'page': f'href="{href}"'}[kind]
    a, _ = MS_PICS[k]
    price = f'{"<span>" + p["from_"] + "</span> " if p["from_"] else ""}<b>{p["price"]}</b>{" <span>" + p["per"] + "</span>" if p["per"] else ""}'
    rows = ''.join(f'<li><span>{x}</span><b>{y}</b></li>' for x, y in p['rows'])
    chips = ''.join(f'<li>{v}</li>' for _, v in p.get('spec', []))
    pre = f'<span id="{extra_id}" class="mb__anchor" aria-hidden="true"></span>' if extra_id else ''
    note = f'<p class="pk__note">{p["note"]}</p>' if p.get('note') else ''
    return (f'\n        <article class="pk__card{" pk__card--featured" if p.get("featured") else ""}" id="{pid}" style="--k:{k}" data-pk-card '
            f'data-line="{re.sub("<[^>]+>", "", p["line"]).replace(chr(34), "&quot;")}" data-text="{re.sub("<[^>]+>", "", p["text"]).replace(chr(34), "&quot;")}">{pre}'
            f'<div class="pk__top"><div><h3 class="pk__name">{p["name"]}</h3><ul class="pk__chips">{chips}</ul></div>'
            f'<span class="pk__go" aria-hidden="true"><svg><use href="#i-arrow"/></svg></span></div>'
            f'<p class="pk__line">{p["line"]}</p><p class="pk__text">{p["text"]}</p>'   # v676: each plan's own line + words (the held side box is gone)
            f'<figure class="pk__pic" aria-hidden="true">{_pic(a, "pk__img", "(min-width: 1024px) 46vw, 100vw")}<span class="pk__num">{k + 1:02d}</span></figure>'
            f'<div class="pk__foot"><div class="pk__buy"><p class="pk__price">{price}</p>'
            f'<a class="btn {"btn--primary" if p.get("featured") else "btn--outline"}" {attrs}>{name}{ARROW}</a></div>'
            + (f'<ul class="pk__rows">{rows}</ul>' if rows else '') + note + '</div></article>')


def other_solutions(lang, c, oid):
    """v374 after edge.studio "Our focus": the title + lead stick on the left; on the right the three solutions stack as
    panels — filled and open in turn, joined by inverted corners — each with its drawn icon, a big price and a CTA."""
    from features import ICONS
    en = lang == 'en'
    ic = {0: 'wi-mail', 1: 'wi-meet', 2: 'wi-users'}
    lead = ('Not ready for a membership? Use our address, book the meeting room or host a workshop.' if en else
            'Ainda sem membership? Use a nossa morada, reserve a sala de reuniões ou organize um workshop.')
    # v431: a shorter title on this page (the homepage keeps the client's line)
    os_title = ('Solutions <small class="heading-aside">for</small> <span class="tw-hl">your growth.</span>' if en else
                'Soluções <small class="heading-aside">para o</small> <span class="tw-hl">seu crescimento.</span>')
    rows = []
    for k, (aid, o) in enumerate(oid):
        paths = ''.join(f'<path pathLength="1" style="--pj:{j}" d="{d}"/>' for j, d in enumerate(ICONS[ic[k]]))
        icon = (f'<span class="os__ic" aria-hidden="true"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5" '
                f'stroke-linecap="round" stroke-linejoin="round">{paths}</svg></span>')
        price = '<span class="os__amt"><b>' + o["price"] + '</b>' + (f'<span>{o["per"]}</span>' if o['per'] else '') + '</span>'
        # v429 after two26.studio/about "The office rules": stacked sticky cards — a label row, the big name left,
        # the text, price and link right, and a line that draws as the next card arrives
        rows.append(f"""
          <article class="os__item" id="{aid}" style="--k:{k}">
            <p class="os__bar" aria-hidden="true"><span><b class="os__num">{k + 1:02d}</b> {re.sub("<[^>]+>", "", o["name"]).replace("&amp;", "&")}</span><span class="os__barp">{re.sub("<[^>]+>", "", o["price"])}{(" " + o["per"]) if o["per"] else ""}</span></p>
            <div class="os__body"><h3 class="os__name">{o["name"]}</h3>
              <div class="os__side"><p class="os__text">{o["text"]}</p>
                <div class="os__foot"><p class="os__price">{price}<small>{o["note"]}</small></p>
                  <a class="btn btn--outline os__btn" href="{o["cta"][1]}">{o["cta"][0]}{ARROW}</a></div></div></div>
            <span class="os__line" aria-hidden="true"></span>
          </article>""")
    # v440 after bakerstudio.nl ("Waarom Baker Studio"), light: a pinned panel with a tab; the title and the solutions
    # run sideways as you scroll; the card at the centre opens (arrow turns down, text shows), the arch photo turns behind
    cards = ''.join(f"""
          <article class="osx__card" id="{aid}" style="--k:{k}">
            <span class="osx__arrow" aria-hidden="true"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M6 24h34M28 12l12 12-12 12"/></svg></span>
            <div class="osx__body"><h3 class="osx__name">{o["name"]}</h3>
              <div class="osx__more"><div class="osx__in"><p class="osx__text">{o["text"]}</p>
                <div class="osx__foot"><p class="osx__price"><b>{o["price"]}</b>{(" <span>" + o["per"] + "</span>") if o["per"] else ""}<small>{o["note"]}</small></p>
                  <a class="btn btn--outline" href="{o["cta"][1]}">{o["cta"][0]}{ARROW}</a></div></div></div></div>
          </article>""" for k, (aid, o) in enumerate(oid))
    # v442: the centre is a large line drawing of the open card's subject (mail · talk · people), drawn in on its sun
    art = ''.join('<svg class="osx__draw" data-k="' + str(k) + '" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="0.7" stroke-linecap="round" stroke-linejoin="round">'
                  + ''.join(f'<path pathLength="1" style="--pj:{j}" d="{d}"/>' for j, d in enumerate(ICONS[key])) + '</svg>'
                  for k, key in enumerate(['wi-mail', 'wi-meet', 'wi-users']))
    return f"""  <!-- ============================================ v440 other solutions (after bakerstudio.nl) -->
  <section class="section osx" id="other-solutions" data-tone="paper" aria-labelledby="os-title" data-osx>
    <div class="osx__pin"><div class="osx__panel">
      <p class="label osx__tab">{c["other_label"]}</p>
      <figure class="osx__art" aria-hidden="true"><span class="osx__sun"></span>{art}</figure>
      <div class="osx__head"><h2 id="os-title" class="osx__title" data-acf="other_title">{os_title}</h2><p class="osx__lead" data-acf="other_subtitle">{lead}</p></div>
      <div class="osx__track">{cards}
      </div>
    </div></div>
  </section>"""


def pk_scene():
    """v681/v687: the workspace scene under the Pick your plan head, drawn thinner — v687: a floor line it stands on, the
    chair reaching it, a framed picture on the wall, a mug by the laptop, the lamp's light and a rug block."""
    P = ['M14 124h188',                                                 # the floor
         'M33 44a10 10 0 0 1 10-10h14a10 10 0 0 1 10 10v28H33z',      # chair back
         'M27 80h46',                                                   # seat
         'M50 80v20M32 124l18-24 18 24M50 100v24',                       # stem and base (on the floor)
         'M80 72h114M80 80h114',                                        # desk top
         'M86 80v44M188 80v44M150 80v20h38',                           # legs (to the floor) and the drawer
         'M110 72l6-28h36l-6 28',                                       # laptop (from behind)
         'M155 72v-9h8v9M163 65.5a3 3 0 0 1 0 5',                      # mug
         'M168 72h18M177 72l-9-26 17-11',                               # lamp: base and arm
         'M183 37l15-8 6 12-16 7z',                                     # lamp shade
         'M88 72l2-12h16l2 12',                                         # plant pot
         'M98 60c-2-9-9-13-15-13c1 7 6 12 15 13M98 60c1-10 6-15 11-16c-1 8-5 14-11 16M98 60V44',   # leaves
         'M122 6h32v22h-32z',                                           # a framed picture
         'M126 25l8-9 6 6 4-4 7 7']                                     # its little landscape
    A = [('un__acc--l', '196,46 182,72 210,72'),                       # the lamp's light
         ('un__acc--s', '38,52 72,52 64,84 30,84'),                    # sage behind the chair
         ('un__acc--y', '124,40 156,40 150,66 118,66'),                # yellow behind the laptop
         ('un__acc--g', '90,36 110,36 104,58 84,58'),                  # green behind the plant
         ('un__acc--r', '22,124 82,124 78,130 18,130'),                # a rug under the chair
         ('un__acc--y', '140,8 156,8 152,20 136,20')]                  # a colour in the frame
    acc = ''.join(f'<polygon class="un__acc {c}" style="--ai:{i}" points="{pt}"/>' for i, (c, pt) in enumerate(A))
    paths = ''.join(f'<path pathLength="1" style="--pi:{i}" d="{d}"/>' for i, d in enumerate(P))
    return ('\n        <figure class="pk__scene" aria-hidden="true"><svg viewBox="10 2 202 130" fill="none" stroke="currentColor" stroke-width="2.4" '
            f'stroke-linecap="round" stroke-linejoin="round" focusable="false"><g class="un__accs" stroke="none">{acc}</g>{paths}</svg></figure>')


def memberships(lang, c):
    en = lang == 'en'
    ids = ['hot-desk', 'dedicated-desks', 'team-spaces', 'private-offices'] if en else ['hot-desk', 'secretarias-dedicadas', 'espacos-para-equipas', 'escritorios-privados']
    plans = [dict(p, **MS_SHORT[lang][i]) for i, p in enumerate(c['plans'])]   # v348 · v404 short copy
    cards = ''.join(pk_card(p, c, ids[i], i, 'passes' if i == 0 else '') for i, p in enumerate(plans))   # v511 floors-style cards
    vo, ev = c['others']
    meeting = (dict(name='Meeting Room', text='The meeting room can also be booked by the hour if you are not a member.', price='20€', per='/ hour', note='Non-members', cta=('Contact Us', '#contact'))
               if en else dict(name='Sala de Reuniões', text='A sala de reuniões também pode ser reservada à hora, mesmo sem ser membro.', price='20€', per='/ hora', note='Não membros', cta=('Contacte-nos', '#contact')))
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
             ('Secretária dedicada', '24/7', 'Uma secretária só sua, com cadeira ergonómica', 'desde 255€ / mês'),
             ('Escritório privado', '24/7', 'Um escritório mobilado para a sua equipa, até 20 pessoas', 'desde 1.100€ / mês'),
             ('Team spaces', 'Sob pedido', 'À medida da sua equipa', 'Sob pedido'),
             ('Escritório virtual', '—', 'Morada da empresa, correio e encomendas', '540€ / ano')])
    trs = ''.join(f'\n            <tr><th scope="row">{a}</th><td>{b}</td><td>{d}</td><td>{e}</td></tr>' for a, b, d, e in rows)
    cmp_title = 'Compare <small class="heading-aside">the</small> <span class="tw-hl">plans</span>' if en else 'Compara <small class="heading-aside">os</small> <span class="tw-hl">planos</span>'
    vat = 'Prices shown without VAT' if en else 'Preços sem IVA'
    os_html = other_solutions(lang, c, oid)
    # v376 compare: one ink-edged board, a column per plan (icon, name, price, then access and desk) — the page's card language
    from features import ICONS
    cic = ['wi-clock', 'wi-desk', 'wi-layout', 'wi-users', 'wi-mail']
    href = ['#hot-desk', '#dedicated-desks', '/private-offices/' if en else '/pt/escritorios-privados/', '#team-spaces', '#virtual-office'] if en else \
           ['#hot-desk', '#secretarias-dedicadas', '/pt/escritorios-privados/', '#espacos-para-equipas', '#escritorio-virtual']
    def cic_svg(k):
        return ('<span class="cmx__ic" aria-hidden="true"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
                + ''.join(f'<path d="{d}"/>' for d in ICONS[cic[k]]) + '</svg></span>')
    lab = dict(zip(['plan', 'access', 'desk', 'price'], T))
    cols = ''.join(f"""
        <li class="cmx__col{" cmx__col--hl" if k == 2 else ""}" style="--k:{k}">
          <a class="cmx__top" href="{href[k]}">{cic_svg(k)}<h3 class="cmx__name">{a}</h3><span class="cmx__more" aria-hidden="true"><svg><use href="#i-arrow"/></svg></span></a>
          <p class="cmx__price"><span class="cmx__k">{lab["price"]}</span>{e}</p>
          <p class="cmx__row"><span class="cmx__k">{lab["access"]}</span>{b}</p>
          <p class="cmx__row"><span class="cmx__k">{lab["desk"]}</span>{d}</p>
        </li>""" for k, (a, b, d, e) in enumerate(rows))
    cmp_cols = f'''      <ul class="cmx" role="list">{cols}
      </ul>'''
    return f'''
  <!-- ============================================ Plans: the homepage cards, one anchor per plan -->
  <section class="section pk" id="plans" data-tone="linen" aria-labelledby="mb-title" data-pk-sec>
    <div class="container pk__grid">
      <header class="pk__side"><span id="compare" class="mb__anchor" aria-hidden="true"></span>
        <p class="label">{c["mb_label"]}</p>
        <h2 id="mb-title" class="pk__title" data-acf="plans_title">{MS[lang]["plans_title"]}</h2>
        <p class="pk__lead hm-lead" data-acf="plans_subtitle">{"Four ways to work at Resvés." if en else "Quatro formas de trabalhar no Resvés."} <span class="pk__vat">{vat}</span></p>
      </header>
      <div class="pk__cards">{cards}
      </div>
    </div>
  </section>
{os_html}'''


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


FS = {   # v327 Features page, after two26.studio's homepage: statement fill, ribbon, work cards, drawn path, chat Q&A.
         # Every sentence is a confirmed fact already on the site (FEAT_NOTE / the homepage), only rearranged.
 'en': dict(
  st_label='The space',
  st=['A quiet street, a 5-minute walk from Rato and the Estrela Park.', 'Free coffee and tea in a fully-equipped kitchen,',
      'lounge areas indoors and an outdoor terrace,', 'and quirky artwork in every corner.'],
  stickers=['84 desks', '24/7 with a desk', 'Pet-friendly', 'Free coffee &amp; tea'],
  ribbon='Work independently, not alone',
  fl_label='Room by room', fl_lead='Work and rest on the ground floor,<br class="br-d"> the private offices one floor down.', fl_title='Two <span class="tw-hl">floors</span>',
  fl_tags=['Desks · lounges · kitchen · terrace', '4 private offices'],
  ft_label='Features', ft_lead='What you’ll find on the two floors.', ft_title='Every <small class="heading-aside">feature,</small> <span class="tw-hl">in detail</span>',
  qa_label='Good to know', qa_lead='Quick answers before your visit.', qa_title='Things <small class="heading-aside">you</small> <span class="tw-hl">might ask</span>',
  qa_more='Something else? Ask us on WhatsApp',
  qa=[('Can I bring my dog?', 'Yes. Resvés is pet-friendly.'),
      ('When can I come in?', 'Around the clock with a dedicated desk or a private office. Hot desks: Monday to Friday, 9h–18h.'),
      ('Is coffee included?', 'Yes. Free coffee and tea in a fully-equipped kitchen.'),
      ('Can I use the meeting room if I’m not a member?', 'Yes. It’s for members, and by the hour for non-members (20€ / hour).'),
      ('Do I need to bring a monitor?', 'An ergonomic chair and a premium table come with every dedicated desk. Bring your monitor or rent one from us.'),
      ('How do I get there?', 'We’re on a quiet street, a 5-minute walk from Rato and the Estrela Park.'),
      ('Is someone there to help?', 'The team is on site Monday to Friday, 9:00–18:00.')],
 ),
 'pt': dict(
  st_label='O espaço',
  st=['Uma rua calma, a 5 minutos do Largo do Rato e do Jardim da Estrela.', 'Café e chá numa cozinha totalmente equipada,',
      'zonas de lounge e uma esplanada exterior,', 'e peças de arte originais em cada canto.'],
  stickers=['84 secretárias', '24/7 com secretária', 'Pet-friendly', 'Café e chá grátis'],
  ribbon='Trabalho independente, não sozinho',
  fl_label='Divisão a divisão', fl_lead='Trabalho e pausa no piso térreo,<br class="br-d"> os escritórios privados um piso abaixo.', fl_title='Dois <span class="tw-hl">pisos</span>',
  fl_tags=['Secretárias · lounge · cozinha · esplanada', '4 escritórios privados'],
  ft_label='Características', ft_lead='O que vais encontrar nos dois pisos.', ft_title='Todas <small class="heading-aside">as</small> <span class="tw-hl">características</span>',
  qa_label='Bom saber', qa_lead='Respostas rápidas antes da sua visita.', qa_title='Coisas <small class="heading-aside">que pode</small> <span class="tw-hl">perguntar</span>',
  qa_more='Outra dúvida? Pergunte-nos por WhatsApp',
  qa=[('Posso trazer o meu cão?', 'Sim. O Resvés é pet-friendly.'),
      ('Quando posso entrar?', 'A qualquer hora com secretária dedicada ou escritório privado. Hot desk: segunda a sexta, 9h–18h.'),
      ('O café está incluído?', 'Sim. Café e chá numa cozinha totalmente equipada.'),
      ('Posso usar a sala de reuniões sem ser membro?', 'Sim. É para membros e, à hora, para quem não é membro (20€ / hora).'),
      ('Tenho de trazer monitor?', 'Todas as secretárias dedicadas têm cadeira ergonómica e mesa premium. Traga o seu monitor ou alugue um connosco.'),
      ('Como chego lá?', 'Numa rua calma, a 5 minutos do Largo do Rato e do Jardim da Estrela.'),
      ('Há alguém para ajudar?', 'A equipa está no local de segunda a sexta, das 9h00 às 18h00.')],
 ),
}


FH = {   # v328 Features hero, after two26.studio's: a huge two-line title with tilted stickers, clay loops, a drawn scene
 'en': dict(l1='Everything <small class="heading-aside">you need,</small>', l2='<small class="heading-aside">on</small> <span class="fh__acc">two floors</span>', stickers=['Campo de Ourique', 'Free coffee &amp; tea'],
            art='A drawing of the Resvés room: the yellow ceiling duct, the “foi por um triz” neon, hanging plants and small prints on the white wall, the pine counter with a laptop and a coffee, yellow shell chairs at a round table, and the grey sofa with yellow cushions under a pendant lamp.'),
 'pt': dict(l1='Tudo <small class="heading-aside">o que precisa,</small>', l2='<small class="heading-aside">em</small> <span class="fh__acc">dois pisos</span>', stickers=['Campo de Ourique', 'Café e chá grátis'],
            art='Um desenho da sala do Resvés: a conduta amarela no teto, o néon “foi por um triz”, plantas suspensas e pequenos quadros na parede branca, o balcão de pinho com um portátil e um café, cadeiras amarelas numa mesa redonda e o sofá cinzento com almofadas amarelas sob um candeeiro.'),
}

SCENE = """<svg class="fh__scene" viewBox="-70 0 780 440" role="img" aria-labelledby="fh-art-{lang}"><title id="fh-art-{lang}">{art}</title>
  <path class="sc-wall" d="M178 230 V176 A142 142 0 0 1 462 176 V230 Z"/>
  <g class="sc-shadows"><ellipse class="sc-shadow" cx="-6" cy="421" rx="52" ry="5"/><ellipse class="sc-shadow" cx="310" cy="421" rx="74" ry="6"/><ellipse class="sc-shadow" cx="622" cy="421" rx="70" ry="5"/></g>
  <g class="sc-clock"><circle class="sc-fill-paper" cx="118" cy="92" r="40"/><circle pathLength="1" class="sc-dr sc-ink" cx="118" cy="92" r="40" fill="none"/>
    <text class="sc-label" x="118" y="126" text-anchor="middle">24/7</text>
    <line class="sc-ink sc-hand sc-hand--h" x1="118" y1="92" x2="118" y2="70"/><line class="sc-ink sc-hand sc-hand--m" x1="118" y1="92" x2="138" y2="92"/>
    <circle class="sc-fill-clay" cx="118" cy="92" r="4"/></g>
  <g class="sc-art"><g class="sc-pic"><path class="sc-ink sc-string" fill="none" d="M450 40 L490 12 L530 46"/><circle class="sc-fill-ink" cx="490" cy="12" r="3.5"/><g transform="rotate(4 490 82)"><rect pathLength="1" class="sc-dr sc-fill-paper sc-ink" x="434" y="36" width="112" height="86" rx="4"/>
    <circle class="sc-fill-sun" cx="470" cy="70" r="14"/><path pathLength="1" class="sc-dr sc-ink" fill="none" d="M446 108 C 470 86, 488 112, 508 92 S 532 84, 536 98"/></g></g></g>
  <line pathLength="1" class="sc-dr sc-ink sc-floor" x1="-60" y1="420" x2="700" y2="420"/>
  <g class="sc-desk"><rect pathLength="1" class="sc-dr sc-fill-wood sc-ink" x="116" y="230" width="408" height="16" rx="6"/>
    <line pathLength="1" class="sc-dr sc-ink" x1="146" y1="246" x2="146" y2="420"/><line pathLength="1" class="sc-dr sc-ink" x1="494" y1="246" x2="494" y2="420"/></g>
  <g class="sc-plant"><path class="sc-fill-sage sc-ink sc-leaf sc-leaf--1" d="M170 200 C 140 180, 140 150, 152 132 C 168 150, 174 176, 170 200 Z"/>
    <path class="sc-fill-sage sc-ink sc-leaf sc-leaf--2" d="M170 200 C 170 168, 186 140, 206 132 C 210 160, 194 186, 170 200 Z"/>
    <path class="sc-fill-sage sc-ink sc-leaf sc-leaf--3" d="M170 200 C 160 174, 166 140, 176 118 C 190 140, 184 176, 170 200 Z"/></g>
  <path pathLength="1" class="sc-dr sc-fill-sun sc-ink sc-pot" d="M148 200 L192 200 L186 230 L154 230 Z"/>
  <g class="sc-laptop"><rect pathLength="1" class="sc-dr sc-fill-paper sc-ink" x="232" y="120" width="150" height="102" rx="8"/>
    <rect class="sc-code sc-code--1 sc-fill-clay" x="248" y="138" width="70" height="7" rx="3.5"/><rect class="sc-code sc-code--2 sc-fill-sage" x="260" y="154" width="96" height="7" rx="3.5"/>
    <rect class="sc-code sc-code--3 sc-fill-sun" x="260" y="170" width="52" height="7" rx="3.5"/><rect class="sc-code sc-code--4 sc-fill-clay" x="248" y="186" width="84" height="7" rx="3.5"/>
    <rect class="sc-cursor sc-fill-ink" x="338" y="185" width="3" height="10"/>
    <path pathLength="1" class="sc-dr sc-fill-paper sc-ink" d="M212 230 L402 230 L390 222 L224 222 Z"/></g>
  <g class="sc-mug"><path class="sc-steam sc-steam--1 sc-ink" fill="none" d="M420 188 c-7 -8 7 -14 0 -22 s7 -14 0 -22"/>
    <path class="sc-steam sc-steam--2 sc-ink" fill="none" d="M432 186 c-7 -8 7 -14 0 -22 s7 -14 0 -22"/>
    <path class="sc-steam sc-steam--3 sc-ink" fill="none" d="M444 188 c-7 -8 7 -14 0 -22 s7 -14 0 -22"/>
    <path pathLength="1" class="sc-dr sc-fill-clay sc-ink" d="M410 194 H454 V222 a8 8 0 0 1 -8 8 H418 a8 8 0 0 1 -8 -8 Z"/>
    <path pathLength="1" class="sc-dr sc-ink" fill="none" d="M454 200 h6 a9 9 0 0 1 0 18 h-6"/></g>
<g class="sc-locker"><rect pathLength="1" class="sc-dr sc-fill-paper sc-ink" x="-48" y="250" width="84" height="170" rx="4"/>
    <line class="sc-ink" x1="-6" y1="250" x2="-6" y2="420"/><line class="sc-ink" x1="-48" y1="307" x2="36" y2="307"/><line class="sc-ink" x1="-48" y1="364" x2="36" y2="364"/>
    <line class="sc-ink" x1="-16" y1="272" x2="-16" y2="286"/><line class="sc-ink" x1="4" y1="272" x2="4" y2="286"/><line class="sc-ink" x1="-16" y1="329" x2="-16" y2="343"/>
    <line class="sc-ink" x1="4" y1="329" x2="4" y2="343"/><line class="sc-ink" x1="-16" y1="386" x2="-16" y2="400"/><circle class="sc-lockdot sc-fill-clay" cx="4" cy="393" r="4"/></g>
  <g class="sc-wifi"><circle class="sc-fill-ink" cx="307" cy="106" r="3.5"/><path class="sc-ink sc-wave sc-wave--1" fill="none" d="M293 96 a20 20 0 0 1 28 0"/>
    <path class="sc-ink sc-wave sc-wave--2" fill="none" d="M283 86 a34 34 0 0 1 48 0"/><path class="sc-ink sc-wave sc-wave--3" fill="none" d="M273 76 a48 48 0 0 1 68 0"/></g>
  <g class="sc-chair"><g class="sc-swivel"><rect class="sc-fill-ink" x="304" y="300" width="12" height="20"/>
    <rect pathLength="1" class="sc-dr sc-fill-sun sc-ink" x="258" y="252" width="104" height="58" rx="22"/>
    <line class="sc-ink" x1="250" y1="300" x2="250" y2="320"/><line class="sc-ink" x1="370" y1="300" x2="370" y2="320"/>
    <rect pathLength="1" class="sc-dr sc-fill-ink sc-ink" x="236" y="292" width="30" height="10" rx="5"/><rect pathLength="1" class="sc-dr sc-fill-ink sc-ink" x="354" y="292" width="30" height="10" rx="5"/>
    <rect pathLength="1" class="sc-dr sc-fill-sun sc-ink" x="240" y="316" width="140" height="22" rx="11"/></g>
    <rect class="sc-fill-ink" x="303" y="338" width="14" height="48" rx="3"/>
    <path class="sc-ink sc-base" fill="none" d="M244 398 L310 384 L376 398 M310 384 L310 400"/>
    <circle class="sc-fill-ink" cx="244" cy="408" r="8"/><circle class="sc-fill-ink" cx="310" cy="410" r="7"/><circle class="sc-fill-ink" cx="376" cy="408" r="8"/></g>
  <g class="sc-lounge"><line class="sc-ink" x1="576" y1="400" x2="570" y2="420"/><line class="sc-ink" x1="668" y1="400" x2="674" y2="420"/>
    <rect pathLength="1" class="sc-dr sc-fill-sage sc-ink" x="566" y="298" width="112" height="70" rx="22"/>
    <rect pathLength="1" class="sc-dr sc-fill-sage sc-ink" x="560" y="352" width="124" height="48" rx="12"/>
    <rect pathLength="1" class="sc-dr sc-fill-sage sc-ink" x="550" y="334" width="24" height="60" rx="11"/><rect pathLength="1" class="sc-dr sc-fill-sage sc-ink" x="670" y="334" width="24" height="60" rx="11"/>
    <ellipse class="sc-cushion sc-fill-clay sc-ink" cx="622" cy="340" rx="28" ry="15"/></g>
  <g class="sc-hang"><g class="sc-swing"><line class="sc-ink" x1="622" y1="0" x2="622" y2="196"/><circle class="sc-glow sc-fill-sun" cx="622" cy="226" r="16"/>
    <path pathLength="1" class="sc-dr sc-fill-sun sc-ink" d="M596 222 L648 222 L636 196 L608 196 Z"/></g></g>
</svg>"""

from features_scene import scene as _room_scene
SCENE = _room_scene()   # v415: the office itself (duct, neon, hanging plants, pine counter, shell chairs, sofa)

def _sub2(sub):
    """v394: the offices' hero sub — first sentence strong, the rest lighter"""
    plain = re.sub(r'<br>|</?mark[^>]*>', ' ', sub).replace('  ', ' ').strip()
    m = re.match(r'(.+?[.!?])\s+(.*)', plain)
    return f'<b>{m.group(1)}</b> <span>{m.group(2)}</span>' if m else plain


def features_hero(lang, p, visit, t=None, scene=None):
    """v328: the page's own hero — not the photo hero the other pages share. v344: Contact reuses it (own text + scene)."""
    t = t or FH[lang]; scene = scene or SCENE; en = lang == 'en'
    stk = ''.join(f'<span class="fh__stk fh__stk--{n}" aria-hidden="true">{x}</span>' for n, x in zip((1, 3), t['stickers']))   # v331: no "84 desks" (it sat on the kicker)
    return f"""<section class="fh" id="top" data-tone="paper" aria-labelledby="hero-title" data-acf="hero">
    <div class="container fh__wrap">
      <p class="label fh__kicker" data-acf="hero_kicker">{p["kicker"]}</p>
      <h1 id="hero-title" class="fh__title" data-acf="hero_title"><span class="fh__l1">{t["l1"]}</span> <span class="fh__l2">{t["l2"]}</span>{stk}</h1>
      <p class="visually-hidden">{" · ".join(t["stickers"])}</p>
      <div class="fh__art">{scene.replace("{lang}", lang).replace("{art}", t["art"])}</div>
      <div class="fh__foot">
        <p class="fh__sub" data-acf="hero_subtitle">{_sub2(p["sub"])}</p>
        <div class="fh__actions">{visit}<a class="fh__more" href="{p["b2"][1]}">{p["b2"][0]}<svg aria-hidden="true"><use href="#i-arrow"/></svg></a></div>
      </div>
    </div>
  </section>"""


# ---------------------------------------------------------------- v344 Contact in the Features page's design
CH = {   # hero: the spec's main message ("Come by for a coffee and we'll show you around"), facts from PAGE contact
 'en': dict(l1='Come by', l2='<small class="heading-aside">for</small> <span class="fh__acc">a coffee.</span>', stickers=['Campo de Ourique', 'Rua Saraiva de Carvalho 1C'],
            art='A drawn shopfront at number 1C: an open door, a coffee board with steam, a plant, a chat bubble and a paper plane.'),
 'pt': dict(l1='Passe por cá', l2='<small class="heading-aside">para</small> <span class="fh__acc">um café.</span>', stickers=['Campo de Ourique', 'Rua Saraiva de Carvalho 1C'],
            art='Uma fachada desenhada no número 1C: porta aberta, um quadro com café a fumegar, uma planta, um balão de conversa e um avião de papel.'),
}
CS = {   # statement: only facts the page already gives (visits, team hours, the ways to reach us, the walk)
 'en': dict(st_label='Visits', st=['Come by for a coffee and we’ll show you around.', 'Visits run Monday to Friday, 10:00–17:00,',
            'and the team is on site from 9:00 to 18:00.', 'Pick a day below, or write to us on WhatsApp.'],
            stickers=['5 min from Rato', 'WhatsApp', 'Mon–Fri', 'Free coffee &amp; tea'], ribbon='Come by for a coffee'),
 'pt': dict(st_label='Visitas', st=['Passe por cá para um café e mostramos-lhe o espaço.', 'Visitas de segunda a sexta, das 10h00 às 17h00,',
            'e a equipa está no local das 9h00 às 18h00.', 'Escolha um dia abaixo, ou fale connosco por WhatsApp.'],
            stickers=['5 min do Rato', 'WhatsApp', 'Seg–Sex', 'Café e chá grátis'], ribbon='Passe por cá para um café'),
}

_SCENE_CT = """<svg class="fh__scene" viewBox="0 0 640 440" role="img" aria-labelledby="fh-art-{lang}"><title id="fh-art-{lang}">{art}</title>
  <g class="sc-plane"><path class="sc-ink sc-trail" fill="none" d="M40 150 C 80 110, 70 84, 126 80"/>
    <path class="sc-fill-paper sc-ink" d="M106 60 L172 34 L148 98 Z"/><path class="sc-ink" fill="none" d="M172 34 L127 79"/></g>
  <g class="sc-bubble"><path class="sc-fill-sage sc-ink" d="M488 40 H600 a14 14 0 0 1 14 14 V96 a14 14 0 0 1 -14 14 H520 L500 128 L504 110 H488 a14 14 0 0 1 -14 -14 V54 a14 14 0 0 1 14 -14 Z"/>
    <circle class="sc-dot sc-dot--1 sc-fill-ink" cx="516" cy="75" r="6"/><circle class="sc-dot sc-dot--2 sc-fill-ink" cx="544" cy="75" r="6"/><circle class="sc-dot sc-dot--3 sc-fill-ink" cx="572" cy="75" r="6"/></g>
  <line class="sc-ink sc-floor" x1="24" y1="420" x2="616" y2="420"/>
  <g class="sc-shop"><rect class="sc-fill-paper sc-ink" x="170" y="150" width="300" height="270" rx="4"/>
    <path class="sc-fill-clay sc-ink" d="M156 132 H484 V162 q-16.4 18 -32.8 0 q-16.4 18 -32.8 0 q-16.4 18 -32.8 0 q-16.4 18 -32.8 0 q-16.4 18 -32.8 0 q-16.4 18 -32.8 0 q-16.4 18 -32.8 0 q-16.4 18 -32.8 0 q-16.4 18 -32.8 0 q-16.4 18 -32.8 0 Z"/>
    <rect class="sc-fill-sage sc-ink" x="196" y="212" width="86" height="104" rx="4"/><line class="sc-ink" x1="239" y1="212" x2="239" y2="316"/><line class="sc-ink" x1="196" y1="264" x2="282" y2="264"/>
    <rect class="sc-fill-sun sc-ink" x="320" y="250" width="84" height="170" rx="4"/><circle class="sc-fill-ink" cx="390" cy="338" r="5"/>
    <rect class="sc-fill-ink" x="340" y="214" width="44" height="24" rx="4"/><text class="sc-label sc-num" x="362" y="231" text-anchor="middle">1C</text></g>
  <g class="sc-board"><path class="sc-fill-ink sc-ink" d="M70 420 L92 314 H148 L170 420"/>
    <path class="sc-fill-paper sc-ink" d="M100 336 H134 V360 a8 8 0 0 1 -8 8 H108 a8 8 0 0 1 -8 -8 Z"/><path class="sc-ink sc-chalk" fill="none" d="M134 342 h5 a7 7 0 0 1 0 14 h-5"/>
    <path class="sc-steam sc-steam--1 sc-ink sc-chalk" fill="none" d="M110 331 c-4 -4 4 -7 0 -11"/><path class="sc-steam sc-steam--2 sc-ink sc-chalk" fill="none" d="M124 331 c-4 -4 4 -7 0 -11"/></g>
  <g class="sc-plant"><path class="sc-fill-sage sc-ink sc-leaf sc-leaf--1" d="M530 376 C 500 356, 500 326, 512 308 C 528 326, 534 352, 530 376 Z"/>
    <path class="sc-fill-sage sc-ink sc-leaf sc-leaf--2" d="M530 376 C 530 344, 546 316, 566 308 C 570 336, 554 362, 530 376 Z"/>
    <path class="sc-fill-sage sc-ink sc-leaf sc-leaf--3" d="M530 376 C 520 350, 526 316, 536 294 C 550 316, 544 352, 530 376 Z"/></g>
  <path class="sc-fill-clay sc-ink sc-pot" d="M508 376 L552 376 L546 420 L514 420 Z"/>
</svg>"""


def _drawn(sc):
    """every ink outline draws in (landing.css v343) except the ones that already loop (hands, leaves, steam)"""
    def add(m):
        t = m.group(0)
        if any(k in t for k in ('sc-hand', 'sc-leaf', 'sc-steam')): return t
        return t.replace('class="', 'pathLength="1" class="sc-dr ', 1)
    return re.sub(r'<(?:rect|circle|line|path)\b[^>]*class="[^"]*sc-ink[^"]*"[^>]*/>', add, sc)


SCENE_CT = _SCENE_CT   # v377: objects pop in whole — the stroke draw-in left stray caps and dashes mid-way


def statement_ribbon(t, lang, acf):
    """v344: the Features statement (pinned, words fill on scroll, stickers) + the curved ribbon, for any page."""
    words = ' '.join(t['st']).split(' ')
    st = ' '.join(f'<span class="fs__w">{w}</span>' for w in words)
    stick = ''.join(f'<span class="fs__stk fs__stk--{i + 1}" aria-hidden="true">{x}</span>' for i, x in enumerate(t['stickers']))
    rib = (' <tspan class="rb__dot">•</tspan> '.join([t['ribbon']] * 6))
    return f'''
  <section class="section fs" id="space" data-tone="paper" aria-labelledby="fs-label" data-acf="{acf}">
    <div class="fs__pin"><div class="container fs__wrap">
      <p class="label fs__label" id="fs-label">{t["st_label"]}</p>
      <p class="fs__text" data-fs>{st}</p>
      <div class="fs__stks">{stick}</div>
      <p class="visually-hidden">{" · ".join(t["stickers"])}</p>
    </div></div>
  </section>
  <div class="rb" aria-hidden="true">
    <svg class="rb__svg" viewBox="0 0 1600 260" preserveAspectRatio="xMidYMid slice"><path id="rb-path-{lang}" class="rb__band" d="M-200 250 A2868 2868 0 0 1 1800 250"/>
      <text class="rb__txt"><textPath href="#rb-path-{lang}" startOffset="0" data-rb>{rib} <tspan class="rb__dot">•</tspan> {rib}</textPath></text></svg>
  </div>'''


# v401: a line for the six features that had none (Features page only; the homepage bento keeps its own set).
# Built only from facts the client gave: offices doc ("printer and scanner credits", "business address and mail
# handling"), the FAQ ("Yes. Resvés is pet-friendly", "Can I bring my dog?") and the feature names themselves.
# PT in the copy doc's formal register (o seu / a sua).
FEAT_NOTE_MORE = {
 'en': {'internet': 'Fast, reliable wifi for calls, uploads and everything in between.',
        'print': 'Print and scan when you need to, and get your post at our address.',
        'locker': 'A locker to keep your things safe from one day to the next.',
        'wellbeing': 'Moments to look after body and mind during the working week.',
        'cleaning': 'Desks and shared areas kept clean and disinfected.',
        'pet': 'Bring your dog along: four-legged coworkers are welcome.'},
 'pt': {'internet': 'Wi-Fi rápido e estável para chamadas, uploads e tudo o resto.',
        'print': 'Imprima e digitalize quando precisar e receba a sua correspondência na nossa morada.',
        'locker': 'Um cacifo para guardar as suas coisas em segurança de um dia para o outro.',
        'wellbeing': 'Momentos para cuidar do corpo e da mente ao longo da semana de trabalho.',
        'cleaning': 'Secretárias e espaços comuns sempre limpos e desinfetados.',
        'pet': 'Traga o seu cão: os colegas de quatro patas são bem-vindos.'},
}


FP_IC = {'internet': 'wi-wifi', 'table-chair': 'wi-desk', 'meeting-room': 'wi-meet', 'print': 'wi-print', 'locker': 'wi-locker',
         'coffee': 'wi-coffee', 'lounge': 'wi-sofa', 'wellbeing': 'wi-calm', 'art-culture': 'wi-frame', 'location': 'wi-pin',
         'hours': 'wi-clock', 'pet': 'wi-dog', 'cleaning': 'wi-clean', 'staff': 'wi-smile', 'community': 'wi-users'}


def _fp_icon(k):
    """v329: the offices landing's drawn icons (features.ICONS): strokes draw one after another, an offset brand circle
    grows behind, then a small loop keeps it alive (landing.css v329)."""
    from features import ICONS
    key = FP_IC[k]
    paths = ''.join(f'<path pathLength="1" style="--pj:{j}" d="{d}"/>' for j, d in enumerate(ICONS[key]))
    return (f'<span class="fp__icon" data-ic="{key}" aria-hidden="true"><svg class="fp__draw" viewBox="0 0 48 48" fill="none" stroke="currentColor" '
            f'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" focusable="false">{paths}</svg></span>')


def features(lang, c):
    en = lang == 'en'; t = FS[lang]
    names = dict(c['features'])
    # 1 · statement: words fill on scroll, stickers land on it (two26 "A bit about us")
    words = ' '.join(t['st']).split(' ')
    st = ' '.join(f'<span class="fs__w">{w}</span>' for w in words)
    stick = ''.join(f'<span class="fs__stk fs__stk--{i + 1}" aria-hidden="true">{x}</span>' for i, x in enumerate(t['stickers']))
    # v435 after edge.studio's second section: the RESVÉS wordmark cut out of the page, a video playing through the
    # letters; on scroll the letters open until the video fills the screen, then a short line about the space sits on it
    short = ('A <em>quiet street</em> by Rato. <em>Free coffee</em>, lounges, a terrace and <em>art</em> in every corner.' if en else
             'Uma <em>rua calma</em> junto ao Rato. <em>Café grátis</em>, lounges, esplanada e <em>arte</em> em cada canto.')
    statement = f"""
  <!-- ============================================ v435 wordmark → video (after edge.studio) -->
  <section class="section fv" id="space" data-tone="paper" aria-labelledby="fv-label" data-acf="space_statement" data-fv>
    <div class="fv__pin">
      <video class="fv__vid" muted loop playsinline preload="none" poster="/img/hero/hero-reception.webp" aria-hidden="true"><source src="/img/hero/hero-reception.mp4" type="video/mp4"></video>
      <span class="fv__shade" aria-hidden="true"></span>
      <svg class="fv__cover" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid meet" aria-hidden="true" focusable="false">
        <defs><mask id="fv-m-{lang}" maskUnits="userSpaceOnUse" x="-600" y="-2600" width="2800" height="6100"><rect x="-600" y="-2600" width="2800" height="6100" fill="white"/>
          <text class="fv__word" x="800" y="565" text-anchor="middle" textLength="1360" lengthAdjust="spacingAndGlyphs" fill="black"><tspan class="fv__l" style="--li:0">R</tspan><tspan class="fv__l" style="--li:1">E</tspan><tspan class="fv__l" style="--li:2">S</tspan><tspan class="fv__l" style="--li:3">V</tspan><tspan class="fv__l" style="--li:4">É</tspan><tspan class="fv__l" style="--li:5">S</tspan></text></mask></defs>
        <g class="fv__zoom"><rect class="fv__paper" x="-600" y="-2600" width="2800" height="6100" mask="url(#fv-m-{lang})"/>
          <text class="fv__edge" x="800" y="565" text-anchor="middle" textLength="1360" lengthAdjust="spacingAndGlyphs" fill="none"><tspan class="fv__le" style="--li:0">R</tspan><tspan class="fv__le" style="--li:1">E</tspan><tspan class="fv__le" style="--li:2">S</tspan><tspan class="fv__le" style="--li:3">V</tspan><tspan class="fv__le" style="--li:4">É</tspan><tspan class="fv__le" style="--li:5">S</tspan></text></g>
      </svg>
      <div class="container fv__copy"><p class="label fv__label" id="fv-label">{t["st_label"]}</p><p class="fv__text">{short}</p></div>
    </div>
  </section>"""
    # 2 · ribbon (decorative: the tagline already reads in the footer)
    rib = (' <tspan class="rb__dot">•</tspan> '.join([t['ribbon']] * 6))   # tspan: an HTML span inside SVG text breaks out of the SVG
    ribbon = f'''
  <div class="rb" aria-hidden="true">
    <svg class="rb__svg" viewBox="0 0 1600 260" preserveAspectRatio="xMidYMid slice"><path id="rb-path-{lang}" class="rb__band" d="M-200 250 A2868 2868 0 0 1 1800 250"/>
      <text class="rb__txt"><textPath href="#rb-path-{lang}" startOffset="0" data-rb>{rib} <tspan class="rb__dot">•</tspan> {rib}</textPath></text></svg>
  </div>'''
    # 3 · two floors as work cards (two26 "Selected works")
    floors = ([('Ground floor', 'The shared desks, the lounge areas, the kitchen and the outdoor terrace.', 'lounge-window-plants', 'lounge', ('Memberships', '/membership/')),
               ('Floor −1', 'The four private offices, furnished and ready for teams of up to 20 people.', 'private-office-wood-door', 'table-chair', ('Private offices', '/private-offices/'))] if en else
              [('Piso térreo', 'As secretárias partilhadas, as zonas lounge, a cozinha e a esplanada.', 'lounge-window-plants', 'lounge', ('Planos', '/pt/planos/')),
               ('Piso −1', 'Os quatro escritórios privados, mobilados e prontos para equipas até 20 pessoas.', 'private-office-wood-door', 'table-chair', ('Escritórios privados', '/pt/escritorios-privados/'))])
    fl = ''.join(f'''
        <article class="wk__card" style="--k:{i}">
          <a class="wk__link" href="{h}">
            <figure class="wk__pic">{img(p, lang, "(min-width: 900px) 46vw, 100vw")}<span class="wk__play" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>{"Hover to play" if en else "Passe o rato"}</span><video class="wk__vid" muted loop playsinline preload="none" aria-hidden="true" data-wk-vid><source src="/img/hero/{"hero-reception" if i == 0 else "hero-office-desks"}-640.mp4" type="video/mp4"></video></figure>
            <div class="wk__meta"><img class="wk__ic" src="/img/icons/{ic}.webp" width="40" height="40" alt="" loading="lazy" decoding="async">
              <div><h3 class="wk__name">{n}</h3><ul class="wk__chips">{"".join(f"<li>{x.strip()}</li>" for x in t["fl_tags"][i].split("·"))}</ul></div>
              <span class="wk__go" aria-hidden="true"><svg><use href="#i-arrow"/></svg></span></div>
            <p class="wk__text">{tx} <span class="wk__cta">{l}</span></p>
          </a>
        </article>''' for i, (n, tx, p, ic, (l, h)) in enumerate(floors))
    works = f'''
  <!-- ============================================ v327 two floors (work cards) -->
  <section class="section wk" id="floors" data-tone="linen" aria-labelledby="fl-title" data-acf="floors">
    <div class="container">
      <header class="wk__head"><p class="label">{t["fl_label"]}</p><h2 id="fl-title" class="wk__title" data-acf="floors_title">{t["fl_title"]}</h2><p class="hm-lead" data-acf="floors_subtitle">{t["fl_lead"]}</p></header>
      <div class="wk__grid">{fl}
      </div>
    </div>
  </section>'''
    # 4 · v509 every feature, out of the room: an isometric corner of Resvés over the title; on scroll the room comes
    #   apart and six of its own pieces fly to their places around the title (which holds in the middle) and become
    #   features, their name and line under them; the next two scroll steps bring six new objects each (drop in).
    #   18 features: the client's 15, with three combined ones split (meeting room / phone booths, printer / mail,
    #   lounge / terrace) — no new claims. Narrow screens / reduced motion: the room, the title, then the list.
    #   (v508 icons: git 752cfc1 · v327 path: git 6aa3845)
    import fz_scene as fz_objects   # v512: the hero's drawing language
    en = lang == 'en'
    note = lambda k: FEAT_NOTE[lang].get(k) or FEAT_NOTE_MORE[lang].get(k) or ''
    own = {   # the split ones (from the client's own lines)
        'meeting': ('Meeting Room', 'For members, and by the hour for non-members (20€ / hour).') if en else ('Sala de Reuniões', 'Para membros e, à hora, para quem não é membro (20€ / hora).'),
        'booths': ('Phone Booths', 'A quiet booth when a call needs privacy.') if en else ('Phone Booths', 'Um espaço reservado quando uma chamada pede privacidade.'),
        'print': ('Printer &amp; Scanner', 'Print and scan when you need to.') if en else ('Impressora e Scanner', 'Imprima e digitalize quando precisar.'),
        'mail': ('Mail Services', 'Get your post at our address.') if en else ('Serviços de Correio', 'Receba a sua correspondência na nossa morada.'),
        'lounge': ('Lounge Areas', 'Lounge areas indoors for a proper break.') if en else ('Zonas Lounge', 'Zonas de lounge interiores para uma pausa a sério.'),
        'terrace': ('Outdoor Terrace', 'A terrace for a breath of fresh air.') if en else ('Esplanada Exterior', 'Uma esplanada para apanhar ar fresco.'),
    }
    # v517: one-line names, lines of two at most — the shortest true version of each
    SHORT = {'en': {'internet': (None, 'Fast, reliable wifi for calls and uploads.'), 'table-chair': ('Ergonomic Chair &amp; Desk', 'On every desk. Bring a monitor or rent one.'),
                    'locker': (None, 'Keep your things safe, day to day.'), 'meeting': (None, 'For members, or 20€ / hour for non-members.'),
                    'print': (None, 'Print and scan whenever you need.'), 'coffee': (None, 'Free coffee and tea in a full kitchen.'),
                    'booths': (None, 'A quiet booth for private calls.'), 'lounge': (None, 'Indoor lounges for a proper break.'),
                    'terrace': (None, 'An outdoor terrace for fresh air.'), 'wellbeing': (None, 'Moments for body and mind at work.'),
                    'art-culture': (None, 'Quirky art and small details everywhere.'), 'mail': (None, 'Get your post at our address.'),
                    'location': (None, 'A quiet street, 5 minutes from Rato.'), 'hours': (None, '24/7 with a desk or office. Hot desks 9h–18h.'),
                    'pet': (None, 'Four-legged coworkers are welcome.'), 'cleaning': (None, 'Desks and shared areas kept clean.'),
                    'staff': (None, 'On site Monday to Friday, 9:00–18:00.'), 'community': (None, 'Activities that bring people together.')},
             'pt': {'internet': (None, 'Wi-Fi rápido e estável para chamadas.'), 'table-chair': ('Cadeira e Mesa Ergonómicas', 'Em cada secretária. Traga ou alugue um monitor.'),
                    'locker': (None, 'Guarde as suas coisas em segurança.'), 'meeting': (None, 'Para membros, ou 20€ / hora para não membros.'),
                    'print': (None, 'Imprima e digitalize quando precisar.'), 'coffee': (None, 'Café e chá grátis numa cozinha equipada.'),
                    'booths': (None, 'Um espaço reservado para chamadas.'), 'lounge': (None, 'Zonas lounge para uma pausa a sério.'),
                    'terrace': (None, 'Uma esplanada para apanhar ar fresco.'), 'wellbeing': (None, 'Momentos para o corpo e a mente.'),
                    'art-culture': (None, 'Arte original e detalhes em cada canto.'), 'mail': (None, 'Receba a sua correspondência aqui.'),
                    'location': (None, 'Uma rua calma, a 5 minutos do Rato.'), 'hours': (None, '24/7 com secretária ou escritório. Hot desk 9h–18h.'),
                    'pet': (None, 'Colegas de quatro patas são bem-vindos.'), 'cleaning': (None, 'Secretárias e zonas comuns sempre limpas.'),
                    'staff': (None, 'No local de segunda a sexta, 9h00–18h00.'), 'community': (None, 'Atividades que aproximam as pessoas.')}}[lang]
    def F(k):
        n, l = own[k] if k in own else (names[k], note(k))
        sn, sl = SHORT.get(k, (None, None))
        return (sn or n, sl or l)
    STEPS = [[('internet', 'laptop'), ('table-chair', 'chair'), ('locker', 'lockers'), ('meeting', 'table'), ('print', 'printer'), ('coffee', 'coffee')],
             [('booths', 'booth'), ('lounge', 'sofa'), ('terrace', 'terrace'), ('wellbeing', 'mat'), ('art-culture', 'art'), ('mail', 'mail')],
             [('location', 'pin'), ('hours', 'clock'), ('pet', 'bed'), ('cleaning', 'cleaning'), ('staff', 'desk'), ('community', 'together')]]
    SLOTS = [('20%', '20%'), ('9.5%', '51%'), ('20%', '82%'), ('80%', '20%'), ('90.5%', '51%'), ('80%', '82%')]   # a ring around the title
    def two_tone(name):   # v510: the site's two-tone rule — the last word in clay
        head, _, last = name.rpartition(' ')
        return f'{head} <span class="fz__acc">{last}</span>' if head else f'<span class="fz__acc">{name}</span>'
    sets = ''
    for si, step in enumerate(STEPS):
        lis = ''
        for n, (k, obj) in enumerate(step):
            name, line = F(k); x, y = SLOTS[n]
            src = f' data-fz-from="{obj}"' if si == 0 else ''
            lis += (f'<li class="fz__it" style="--x:{x};--y:{y};--n:{n}"{src}><span class="fz__obj">{fz_objects.svg(obj)}</span>'
                    f'<h3 class="fz__name">{two_tone(name)}</h3>' + (f'<p class="fz__txt">{line}</p>' if line else '') + '</li>')
        sets += f'\n        <ul class="fz__set{" is-on" if si == 0 else ""}" data-fz-set="{si}">{lis}</ul>'
    path = f"""
  <!-- ============================================ v509 every feature, out of the room -->
  <section class="section fz" id="all-features" data-tone="moss" aria-labelledby="fg-title" data-acf="features" data-fz>
    <div class="fz__pin">
      <div class="fz__art" data-acf="features_illustration">{fz_objects.room(lang)}</div>
      <div class="fz__arch" aria-hidden="true"></div>
      <header class="fz__head"><p class="label">{t["ft_label"]}</p><h2 id="fg-title" class="fz__h2" data-acf="features_title">{t["ft_title"]}</h2><p class="hm-lead" data-acf="features_subtitle">{t["ft_lead"]}</p>
        <p class="fz__count" aria-hidden="true"><b data-fz-n>01</b> / {len(STEPS):02d}</p></header>
      <div class="fz__sets">{sets}
      </div>
    </div>
  </section>"""
    # 5 · questions as a chat (two26 FAQ): one answer open at a time
    qa = ''.join(f'''
          <li class="qa__item">
            <h3 class="qa__q"><button type="button" class="qa__btn" aria-expanded="{"true" if i == 0 else "false"}" aria-controls="qa-{lang}-{i}" id="qa-{lang}-{i}-b">{q}</button></h3>
            <div class="qa__a" id="qa-{lang}-{i}" role="region" aria-labelledby="qa-{lang}-{i}-b"{"" if i == 0 else " hidden"}><p class="qa__bubble">{a}</p><span class="qa__av" aria-hidden="true">R</span></div>
          </li>''' for i, (q, a) in enumerate(t['qa']))
    chat = f'''
  <!-- ============================================ v327 good to know (chat-style questions) -->
  <section class="section qa" id="good-to-know" data-tone="paper" aria-labelledby="qa-title" data-acf="space_faq">
    <div class="container qa__grid">
      <header class="qa__head"><p class="label">{t["qa_label"]}</p><h2 id="qa-title" class="qa__title" data-acf="questions_title">{t["qa_title"]}</h2><p class="hm-lead" data-acf="questions_subtitle">{t["qa_lead"]}</p>
        <a class="link qa__more" href="https://wa.me/351932034939" rel="noopener">{t["qa_more"]}{ARROW}</a></header>
      <ul class="qa__list" data-qa>{qa}
      </ul>
    </div>
  </section>'''
    return statement + works + path   # v437: no ribbon · v339: no questions block — the docs keep FAQs on Private offices and Memberships


# ---------------------------------------------------------------- about
AB = {   # v345 About, after wearebulletproof.com/us: stacked hero + stamp, letter-split word, stacked panels, places ticker.
         # Every line is the site's own copy (PAGE about, HOME about / values / ab_*), only rearranged.
 'en': dict(h=[("It’s all", 'a'), ('about the', 'b'), ('people.', 'c')], h_label='It’s all about the people.',
            stamp='Resvés Cowork • Since 2019 • Campo de Ourique • Lisboa • ', cue='Scroll',
            claim='A locally-owned coworking space for those who value collaboration, authenticity and creativity.',
            pre='Natural light, thoughtful details &amp; a', word='Community',
            panels=[('Light', 'plant-wall-art', 0, ['Natural light', 'Quirky artwork', 'Small details in every corner']),
                    ('Work', 'private-office-wood-door', 1, ['Desks for one', 'Desks for companies', 'Four private offices', 'A central base in Lisbon']),
                    ('People', 'kitchen-coffee-corner', 2, ['Collaboration', 'Respect', 'Honesty', 'Creativity', 'Growth', 'A good laugh'])],
            stats=[('2019', 'Open since', 0), ('4.9', 'Google rating', 1), ('84', 'Desks', 0), ('4', 'Private offices', 0)], stats_label='Resvés in numbers',
            pn_label='What we offer', places=['Campo de Ourique', 'Rato', 'Jardim da Estrela', 'Lisboa', 'Since 2019']),
 'pt': dict(h=[('É tudo', 'a'), ('sobre as', 'b'), ('pessoas.', 'c')], h_label='É tudo sobre as pessoas.',
            stamp='Resvés Cowork • Desde 2019 • Campo de Ourique • Lisboa • ', cue='Scroll',
            claim='Um coworking gerido localmente, para quem valoriza a colaboração, autenticidade e criatividade.',
            pre='Luz natural, detalhes pensados &amp; uma', word='Comunidade',
            panels=[('Luz', 'plant-wall-art', 0, ['Luz natural', 'Arte original', 'Pequenos detalhes em cada canto']),
                    ('Trabalho', 'private-office-wood-door', 1, ['Secretárias individuais', 'Secretárias para empresas', 'Quatro escritórios privados', 'Uma base central em Lisboa']),
                    ('Pessoas', 'kitchen-coffee-corner', 2, ['Colaboração', 'Respeito', 'Honestidade', 'Criatividade', 'Crescimento', 'Boa disposição'])],
            stats=[('2019', 'Abertos desde', 0), ('4,9', 'No Google', 1), ('84', 'Lugares', 0), ('4', 'Escritórios privados', 0)], stats_label='O Resvés em números',
            pn_label='O que oferecemos', places=['Campo de Ourique', 'Rato', 'Jardim da Estrela', 'Lisboa', 'Desde 2019']),
}


def _letters(txt, start=0):
    """letter spans for the staggered reveal (screen readers get the word from the parent's aria-label)"""
    out, i = [], start
    for ch in txt:
        if ch == ' ': out.append(' '); continue
        out.append(f'<span class="lt" style="--i:{i}">{ch}</span>'); i += 1
    return ''.join(out), i


def _stamp(t, lang):
    from features import ICONS
    paths = ''.join(f'<path pathLength="1" style="--pj:{j}" d="{d}"/>' for j, d in enumerate(ICONS['wi-smile']))
    return (f'<div class="ast" aria-hidden="true"><svg class="ast__ring" viewBox="0 0 200 200"><defs><path id="ast-c-{lang}" d="M100 100 m-78 0 a78 78 0 1 1 156 0 a78 78 0 1 1 -156 0"/></defs>'
            f'<text><textPath href="#ast-c-{lang}" textLength="486">{t["stamp"]}</textPath></text></svg>'
            f'<svg class="ast__ic" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{paths}</svg></div>')


AHS = {'en': [('lounge-window-plants', 'Lounge'), ('community-coworking', 'Main floor'), ('focus-desk-headphones', 'Focus desks'),
               ('members-at-desk-art', 'Shared desks'), ('reception-team', 'Reception')],   # v654: the warmest photos (people, light), they also land in the arch
       'pt': [('lounge-window-plants', 'Sala de estar'), ('community-coworking', 'Piso principal'), ('focus-desk-headphones', 'Secretárias'),
               ('members-at-desk-art', 'Mesas partilhadas'), ('reception-team', 'Receção')]}


def about_hero(lang, p, visit):
    """v528: after leftcoast.refractweb.com — a photo slider in a box as wide as the content, the copy left and centred
    on it (pill label, title, line, calls), the count with a progress line and the slide cards bottom right. On scroll
    the photo in view shrinks, takes the arch and lands in the next section (Who we are), as on the home/offices pages."""
    en = lang == 'en'
    sub = re.sub(r'<br>|</?mark[^>]*>', ' ', p['sub']).replace('  ', ' ').strip()
    h1_label = 'It’s all about the people.' if en else 'É tudo sobre as pessoas.'
    h1 = ('It’s all about the <span class="ahs__acc">people.</span>' if en else 'É tudo sobre as <span class="ahs__acc">pessoas.</span>')
    sl = AHS[lang]; n = len(sl); where = 'Campo de Ourique, Lisboa'
    slides = ''.join(f'\n        <figure class="ahs__slide{" is-on" if k == 0 else ""}" data-k="{k}">{img(name, lang, "(min-width: 1440px) 1380px, 96vw", lazy=k > 0)}</figure>'
                     for k, (name, _) in enumerate(sl))
    # v652: the photo cards are gone (on request) — one quiet bar of segments, each a button to its photo
    segs = ''.join(f'<li><button class="ahs__seg{" is-on" if k == 0 else ""}" type="button" data-k="{k}" aria-label="{t} ({k + 1} / {n})"{" aria-current=\"true\"" if k == 0 else ""}><i></i></button></li>'
                   for k, (name, t) in enumerate(sl))
    return f"""<section class="ahs" id="top" data-tone="paper" aria-labelledby="hero-title" data-acf="hero" data-ahs>
    <div class="container ahs__wrap">
      <div class="ahs__box">
        <div class="ahs__slides" data-acf="hero_slides">{slides}
        </div>
        <div class="ahs__shade" aria-hidden="true"></div>
        <div class="ahs__copy">
          <p class="ahs__kicker" data-acf="hero_kicker">{p["kicker"]}</p>
          <h1 id="hero-title" class="ahs__title" aria-label="{h1_label}" data-acf="hero_title">{h1}</h1>
          <p class="ahs__sub" data-acf="hero_subtitle">{sub}</p>
          <div class="ahs__actions">{visit}<a class="btn btn--outline ahs__ghost" href="{p["b2"][1]}">{p["b2"][0]}{ARROW}</a></div>
        </div>
        <div class="ahs__nav">
          <p class="ahs__count" aria-hidden="true"><span class="ahs__now">01</span><span class="ahs__of">/ {n:02d}</span></p>
          <ol class="ahs__segs" aria-label="{"Photos of the space" if en else "Fotografias do espaço"}">{segs}</ol>
        </div>
      </div>
    </div>
  </section>"""


def AW_U(text):
    """v584: the three values in the Who we are title, each with a hand-drawn underline (k = its colour / order)"""
    for k, w in enumerate(('collaboration', 'authenticity', 'creativity', 'colaboração', 'autenticidade', 'criatividade')):
        text = re.sub(rf'\b({w})\b([,.]?)', rf'<span class="aw__nw"><span class="aw__u aw__u--{k % 3}">\1</span>\2</span>', text, count=1)
    return text


def AW_SPLIT(text):
    """v777 Who we are: the long claim in two voices — the opening as a lead line, the three values as an index
    (01 · 02 · 03), one per line, at title size. Same words, same order; the h2 still reads as one sentence."""
    m = re.search(r'\b(collaboration|colaboração)\b,\s*(\S+)\s+(and|e)\s+(\S+?)\.\s*$', text)
    if not m:
        return AW_U(text)
    lede = text[:m.start()].strip()
    a, b, conj, c = m.group(1), m.group(2), m.group(3), m.group(4)
    v = lambda k, inner: f'<span class="aw__v aw__v--{k}"><i class="aw__n" aria-hidden="true">{k + 1:02d}</i><span class="aw__vt">{inner}</span></span>'
    return (f'<span class="aw__lede">{lede}</span> <span class="aw__vals">'
            + v(0, f'<span class="aw__u aw__u--0">{a}</span>,') + ' '
            + v(1, f'<span class="aw__u aw__u--1">{b}</span>') + ' '
            + v(2, f'<span class="aw__and">{conj}</span> <span class="aw__u aw__u--2">{c}</span>.') + '</span>')


def about(lang, c, community):
    en = lang == 'en'; t = AB[lang]; v = c['values']; ab = c['about']
    # 1 · v497 one screen: who we are + our purpose, the big word filled with a photo of the space (letters rise one by
    #   one as the section comes in, the photo drifts slowly inside them), and the numbers (count up) as its footing
    word, _ = _letters(t['word'].upper())
    from features import ICONS as _IC   # v586: each number on its own card with the offices' drawn icon
    def _ic(key):
        paths = ''.join(f'<path pathLength="1" style="--pj:{j}" d="{d}"/>' for j, d in enumerate(_IC[key]))
        return (f'<span class="ax__ic" aria-hidden="true"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5" '
                f'stroke-linecap="round" stroke-linejoin="round" focusable="false">{paths}</svg></span>')
    stars = '<span class="ax__stars" aria-hidden="true">' + '<svg><use href="#i-star"/></svg>' * 5 + '</span>'
    # v697: four drawings of their own, thin, each with a slanted colour block behind its main shape (the client's icon
    #   motif): a calendar with a starred day · a speech bubble with a star · a desk with chair and laptop · an office door
    AX = [   # v729: workplace drawings (the Seats desk kept)
        ('0,0 0,0 0,0', ['M3 42h42', 'M7 21v21h34V21', 'M4 16h40M4 16c0 4 5 4 5 0c0 4 5 4 5 0c0 4 5 4 5 0c0 4 5 4 5 0c0 4 5 4 5 0c0 4 5 4 5 0c0 4 5 4 5 0c0 4 5 4 5 0',
                         'M17 6h14v6H17z', 'M20 42V29h8v13', 'M10 27h6v7h-6zM32 27h6v7h-6z']),                               # the coworking's shopfront
        ('0,0 0,0 0,0', ['M9 11h30v21H9z', 'M4 36h40l-3 4H7z', 'M24 15l2.1 4.3 4.7.7-3.4 3.3.8 4.7-4.2-2.2-4.2 2.2.8-4.7-3.4-3.3 4.7-.7z']),   # a laptop with a review star
        ('0,0 0,0 0,0', ['M3 42h42', 'M3 27h27M7 27v15M26 27v15', 'M11 27l2.4-9h11l-2.4 9', 'M6 27v-3h4v3M8 24c-2-4-1-7 1.5-8 .8 2.6-.2 5.6-1.5 8',
                         'M34 13.5a3 3 0 0 1 3-3h4a3 3 0 0 1 3 3V25H34z', 'M32 28h14M39 28v6M33 42l6-8 6 8']),                   # a desk, a chair
        ('0,0 0,0 0,0', ['M3 43h42', 'M12 43V6h20v37', 'M32 6l9 4v29l-9 4', 'M37.5 23v5', 'M16.5 11h11v8h-11z', 'M23.5 12.5l-3.5 4h5M23.5 12.5v5.5']),   # an office door with its plate
    ]
    def _ic2(k):
        blk, ds = AX[k]
        paths = ''.join(f'<path pathLength="1" style="--pj:{j}" d="{d}"/>' for j, d in enumerate(ds))
        return (f'<span class="ax__ic ax__ic--v2" aria-hidden="true"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.6" '
                f'stroke-linecap="round" stroke-linejoin="round" focusable="false"><polygon class="ax__blk" stroke="none" points="{blk}"/>{paths}</svg></span>')
    nums = ''.join(f'<li class="ax__stat" style="--k:{k}">{_ic2(k)}'
                   f'<span class="ax__n anum__n" data-count="{n}" data-dec="{d}">{n}</span><span class="ax__l">{l}</span>{stars if k == 1 else ""}</li>'
                   for k, (n, l, d) in enumerate(t['stats']))
    # v526 two sections: (a) who we are — label, the claim as the title, our purpose as its line, a photo in an arch;
    #   (b) the space — label, the photo-filled word as the title, one line, the numbers (count up) as its footing
    W = {'en': ('The space', 'Since 2019 in Campo de Ourique: a few numbers about the place.'),
         'pt': ('O espaço', 'Desde 2019 em Campo de Ourique: alguns números sobre o espaço.')}[lang]
    intro = f'''
  <!-- ============================================ v526 who we are -->
  <section class="section aw" id="intro" data-tone="paper" aria-labelledby="aw-title" data-acf="about_intro">
    <div class="container aw__wrap">
      <div class="aw__copy">
        <p class="label aw__lab">{"Who we are" if en else "Quem somos"}</p>
        <h2 id="aw-title" class="aw__title aw__title--split hm" data-hm data-m-words data-acf="intro_claim">{AW_SPLIT(t["claim"])}</h2>
        <div class="aw__purpose"><p class="aw__sub"><i class="aw__sun" aria-hidden="true"></i>{"Our purpose" if en else "O nosso objetivo"}</p>
          <p class="aw__text" data-acf="intro_text">{v[0]}</p></div>
      </div>
      <figure class="aw__pic">{img("lounge-window-plants", lang, "(min-width: 900px) 40vw, 100vw")}</figure>
    </div>
  </section>
  <!-- ============================================ v497/v526 the space: the photo word · numbers -->
  <section class="section ax" id="the-space" data-tone="sage" aria-labelledby="ai-title" data-acf="about_space" data-ax>
    <div class="container ax__wrap">
      <p class="label ax__lab">{W[0]}</p>
      <h2 id="ai-title" class="ax__title" aria-label="{re.sub("&amp;", "&", t["pre"])} {t["word"].lower()}."><span class="ax__pre" aria-hidden="true">{t["pre"]}</span>
        <span class="ax__word" aria-hidden="true" data-ax-word style="--img:url(/img/community-coworking-1600.webp)">{word}</span></h2>
      <p class="ax__lead">{W[1]}</p>
      <ul class="ax__stats" aria-label="{t["stats_label"]}" data-acf="about_numbers">{nums}</ul>
    </div>
  </section>'''
    # 2 · three stacked panels (bulletproof's "What we deliver"): each sticks, the next slides over it
    tag = {0: ab[0], 1: ab[1], 2: v[1]}
    n = len(t['panels']); cards = []
    # v384: each panel carries the offices' drawn icon for its subject (strokes draw in, then a small loop)
    from features import ICONS
    keys = ['wi-window', 'wi-desk', 'wi-users']
    def ic(k):   # v531: the panels' icons drawn as the Features objects (colour, ink line, small loops)
        import fz_scene
        return f'<span class="apn__ic apn__ic--fz" data-ic="{keys[k]}" aria-hidden="true">{fz_scene.svg(("window", "desk", "together")[k], 6)}</span>'
    def scene(k):   # v772 desktop: a three-object scene under the title (phones keep the icon)
        import fz_scene
        return fz_scene.vignette(('light', 'work', 'people')[k])
    close = f'<p class="apn__note" data-acf="values_close">{v[2]}</p>'   # v384: the values line closes the People panel
    for k, (name, pic, ti, items) in enumerate(t['panels']):
        h, _ = _letters(name.upper())
        lis = ''.join(f'<li>{x}</li>' for x in items)
        cards.append(f'''
      <article class="apn__card apn__card--{k}" style="--k:{k}" aria-labelledby="apn-{k}">
        <div class="apn__copy">
          <div class="apn__head">{ic(k)}<p class="label apn__count"><span>{k + 1:02d}</span> / {n:02d} · {t["pn_label"]}</p></div>
          <h3 id="apn-{k}" class="apn__title" aria-label="{name}"><span aria-hidden="true">{h}</span></h3>
          <p class="apn__tag">{tag[ti]}</p>
          <ul class="apn__list">{lis}</ul>{close if k == n - 1 else ""}
          <span class="apn__ic--fz apn__scene" aria-hidden="true">{scene(k)}</span>
        </div>
        <figure class="apn__pic">{img(pic, lang, "(min-width: 900px) 45vw, 100vw")}<span class="apn__big" aria-hidden="true">{k + 1:02d}</span></figure>
      </article>''')
    panels = f'''
  <!-- ============================================ v345 stacked panels -->
  <section class="section apn" id="values" data-tone="paper" aria-label="{t["pn_label"]}" data-acf="about_panels" data-apx>
    <div class="container apn__stack">{"".join(cards)}
    </div>
  </section>'''
    # 3 · community: the reviews carousel, with its own title (offices treatment)
    cm = community
    cm = re.sub(r'class="section tm[^"]*"', 'class="section tm tm--dark tm--light"', cm, count=1)   # v359: the offices page's reviews layout
    cm = re.sub(r'id="community" data-tone="[a-z]+"', 'id="community" data-tone="sage"', cm, count=1)
    # v499: title and lead as on the offices page — a photo slot inside a two-line title, one short line under it
    slot = ('<span class="tm__slot" data-tm-slot aria-hidden="true"><img src="img/kitchen-coffee-corner-800.webp" srcset="img/kitchen-coffee-corner-800.webp 800w, '
            'img/kitchen-coffee-corner-1600.webp 1600w" sizes="12rem" width="1600" height="1067" alt="" loading="lazy" decoding="async"></span>')
    cm = re.sub(r'<h2 id="community-title".*?</h2>', (
        '<h2 id="community-title" class="tm__title" data-acf="community_title"><span class="sx__l1"><span>' + ('Our ' if en else 'Os nossos ') + slot +
        ('members,' if en else 'membros,') + '</span></span> <span class="sx__l2"><span><small class="heading-aside">' + ('in their' if en else 'nas suas') +
        '</small> <span class="tw-hl">' + ('words.' if en else 'palavras.') + '</span></span></span></h2>'), cm, flags=re.S)
    cm = re.sub(r'(<div class="tm__intro[^>]*>).*?(</div>)', r'\g<1>' + (
        '<p>' + ('Members tell us the energy here feels special. We say it’s the people.' if en else
                 'Os membros dizem-nos que a energia do espaço é especial. Nós dizemos que são as pessoas.') + '</p>') + r'\g<2>', cm, count=1, flags=re.S)
    # 4 · the places ticker (bulletproof's studio cities)
    pics = ['lounge-window-plants', 'community-coworking', 'kitchen-coffee-corner', 'plant-wall-art', 'meeting-room']
    run = ''.join(f'<span class="amq__w{" amq__w--o" if k % 2 else ""}">{x}</span><span class="amq__pic"><img src="/img/{pics[k % len(pics)]}-800.webp" width="800" height="533" alt="" loading="lazy" decoding="async"></span>'
                  for k, x in enumerate(t['places']))
    ticker = f'''
  <div class="amq" aria-hidden="true"><div class="amq__track">{run * 3}</div><div class="amq__track">{run * 3}</div></div>'''
    return intro + panels + '\n  ' + cm   # v367: no places ticker (decorative, not in the docs)



WALK = {'en': dict(label='How to get here', lead='Come by for a coffee and we’ll show you around. Visits Monday to Friday, 10:00–17:00.',
                   list_label='Walks from Resvés', hint='Pick one to see the way'),
        'pt': dict(label='Como chegar', lead='Passe por cá para um café e mostramos-lhe o espaço. Visitas de segunda a sexta, das 10h00 às 17h00.',
                   list_label='A pé desde o Resvés', hint='Escolha um para ver o caminho')}
WALK_IC = {'rato': 'wi-metro', 'estrela': 'wi-leaf', 'market': 'wi-pin'}


def walk_contact(after, lang, lead=None):
    """v335 Features: the contact + map block, after the offices' Location section but its own — no photo; the three
    walks (Rato, Estrela, the market) are a list with the drawn icons, and each draws its route on the map."""
    from features import ICONS
    t = WALK[lang]
    i = after.index('<section class="section ct"'); j = after.index('</section>', i)
    ct = after[i:j]
    lms = re.findall(r'data-lm="([a-z]+)"[^>]*aria-label="([^",]+), ([^"]+)"', ct)
    order = ['rato', 'estrela', 'market']
    lms = sorted(lms, key=lambda x: order.index(x[0]))
    def ic(key):
        paths = ''.join(f'<path pathLength="1" style="--pj:{j}" d="{d}"/>' for j, d in enumerate(ICONS[key]))
        return (f'<span class="wl__icon" data-ic="{key}" aria-hidden="true"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5" '
                f'stroke-linecap="round" stroke-linejoin="round" focusable="false">{paths}</svg></span>')
    rows = ''.join(f'\n          <li style="--k:{k}"><button type="button" class="wl__row" data-walk="{lm}" aria-pressed="false">{ic(WALK_IC[lm])}'
                   f'<span class="wl__name">{name}</span><span class="wl__time">{time}</span></button></li>' for k, (lm, name, time) in enumerate(lms))
    walk = (f'\n        <div class="wl" data-acf="walks"><p class="label wl__label">{t["list_label"]} <span class="wl__hint">· {t["hint"]}</span></p>'
            f'\n        <ul class="wl__list" data-walks>{rows}\n        </ul></div>')
    ct = ct.replace('<section class="section ct"', '<section class="section ct ct--walk"', 1)
    ct = re.sub(r'\s*<address class="ct__addr">.*?</address>', '', ct, count=1, flags=re.S)   # v337: the map's card already gives the address
    ct = re.sub(r'(<div class="ct__copy">\s*<p class="label">)[^<]*', lambda m: m.group(1) + t['label'], ct, count=1)
    ct = re.sub(r'<p class="ct__lead">.*?</p>', f'<p class="ct__lead hm-lead" data-acf="contact_subtitle">{lead or t["lead"]}</p>' + walk, ct, count=1, flags=re.S)
    return after[:i] + ct + after[j:]



def visit_close(after, lang):
    """v349: the docs (PAGE_UX_SPECIFICATIONS: "shared on every page") ask only for the closing visit block — Book a visit,
    WhatsApp, phone, email. The map and the walks are the Contact page's (and the homepage's), so the inner pages close
    with the block alone: no map, no walk list, no address card."""
    t = WALK[lang]
    i = after.index('<section class="section ct"'); j = after.index('</section>', i) + len('</section>')
    ct = after[i:j]
    title = re.search(r'<h2 id="ct-title".*?</h2>', ct, flags=re.S).group(0).replace('class="ct__title">', 'class="ct__title" data-acf="contact_title">', 1)
    hours = re.search(r'<p class="ct__hours">.*?</p>', ct, flags=re.S)
    alt = re.search(r'<ul class="qm__alt">.*?</ul>', ct, flags=re.S)
    act = re.search(r'<div class="ct__actions">.*?</div>', ct, flags=re.S)
    label = 'Book a visit' if lang == 'en' else 'Marcar visita'
    block = f'''<section class="section ct ct--close" id="contact" data-tone="linen" aria-labelledby="ct-title">
    <div class="container ct__close">
      <p class="label">{label}</p>
      {title}
      <p class="ct__lead hm-lead" data-acf="contact_subtitle">{t["lead"]}</p>
      {alt.group(0) if alt else ""}
      {hours.group(0) if hours else ""}
      {act.group(0) if act else ""}
    </div>
  </section>'''
    return after[:i] + block + after[j:]



def merge_close(after, lang):
    """v354: inner pages (Features, About, Memberships) end with ONE closing block — the footer's final CTA. The separate
    "Get in touch" section is folded into it: the visit line, WhatsApp / phone / email, team hours and Book a visit
    (docs: the shared visit block = Book a visit + WhatsApp + phone/email). #contact now points at the final CTA."""
    t = WALK[lang]; en = lang == 'en'
    i = after.index('<section class="section ct"'); j = after.index('</section>', i) + len('</section>')
    ct = after[i:j]
    alt = re.search(r'<ul class="qm__alt">.*?</ul>', ct, flags=re.S)
    hours = re.search(r'<p class="ct__hours">(.*?)</p>', ct, flags=re.S)
    after = after[:i] + after[j:]
    after = after.replace('<div class="fe__invite">', '<div class="fe__invite" id="contact">', 1)
    lead = t['lead']
    extra = f'\n      <p class="fe__desc fe__desc--visit" data-acf="contact_subtitle">{lead}</p>'   # v356: contacts + team hours already sit in the footer below
    after = re.sub(r'<p class="fe__desc">.*?</p>', lambda m: extra.lstrip('\n'), after, count=1, flags=re.S)
    # Book a visit leads here (the visit is the page's goal), the quote is the second button
    after = re.sub(r'(<div class="fe__actions">\s*)(<a class="btn btn--primary" href="[^"]*#quote">.*?</a>)(\s*)<a class="btn btn--on-dark"( href="[^"]*" data-open-dialog="visit"[^>]*>.*?</a>)',
                   lambda m: m.group(1) + '<a class="btn btn--primary"' + m.group(4) + m.group(3) + m.group(2).replace('btn btn--primary', 'btn btn--on-dark', 1), after, count=1, flags=re.S)
    return after


# ---------------------------------------------------------------- contact (v325)
CT = {
 'en': dict(label='Book a visit', title='Pick <small class="heading-aside">a</small> <span class="tw-hl">day</span>',
   lead='Tell us when suits you and what you’re looking for.', text='We will confirm your visit by email. For anything quick, WhatsApp, a call or an email works too.',
   sign='See you soon in Campo de Ourique.', alt_label='Other ways to reach us',
   f=dict(name='Name', name_e='Please add your name.', email='Email', email_e='Please add an email we can reply to.',
          need='What are you looking for?', need_e='Please choose one.', size='How many people?', size_opt='(optional)', choose='Choose one', choose_n='Choose',
          day='Preferred day', day_e='Please pick a day.', time='Preferred time', time_e='Please choose morning or afternoon.',
          am='Morning · 10:00–13:00', pm='Afternoon · 14:00–17:00', msg='Anything we should know?', opt='(optional)',
          ph_email='name@company.com', ph_msg='Questions, dates, what you have in mind…',
          agree='I agree to the <a href="/privacy-policy/">privacy policy</a>.', agree_e='Please accept to send.', send='Book my visit',
          done='Thank you. We will confirm your visit by email.', weekday='Visits Monday to Friday.'),
   needs=[('private-office', 'Private office'), ('dedicated-desk', 'Dedicated desk'), ('hot-desk', 'Monthly hot desk'), ('day-pass', 'Day pass'),
          ('team-space', 'Team space'), ('virtual-office', 'Virtual office'), ('meeting-room', 'Meeting room or event'), ('not-sure', 'Not sure yet')],
   find_title='Find <small class="heading-aside">us</small> <span class="tw-hl">here</span>',
   find_lead='A 5-minute walk from Rato metro, with Jardim da Estrela round the corner. Parking options nearby.',
   directions='Get directions'),
 'pt': dict(label='Marcar visita', title='Escolha <small class="heading-aside">um</small> <span class="tw-hl">dia</span>',
   lead='Diga-nos quando lhe dá jeito e o que procura.', text='Confirmamos a sua visita por email. Para algo rápido, também pode falar connosco por WhatsApp, telefone ou email.',
   sign='Até breve em Campo de Ourique.', alt_label='Outras formas de nos contactar',
   f=dict(name='Nome', name_e='Indique o seu nome.', email='Email', email_e='Indique um email para lhe respondermos.',
          need='O que procura?', need_e='Escolha uma opção.', size='Quantas pessoas?', size_opt='(opcional)', choose='Escolha uma opção', choose_n='Escolha',
          day='Dia preferido', day_e='Escolha um dia.', time='Hora preferida', time_e='Escolha manhã ou tarde.',
          am='Manhã · 10h00–13h00', pm='Tarde · 14h00–17h00', msg='Algo que devamos saber?', opt='(opcional)',
          ph_email='nome@empresa.pt', ph_msg='Perguntas, datas, o que tem em mente…',
          agree='Aceito a <a href="/pt/politica-de-privacidade/">política de privacidade</a>.', agree_e='Aceite para enviar.', send='Marcar a minha visita',
          done='Obrigado. Confirmamos a sua visita por email.', weekday='Visitas de segunda a sexta.'),
   needs=[('private-office', 'Escritório privado'), ('dedicated-desk', 'Secretária dedicada'), ('hot-desk', 'Hot desk mensal'), ('day-pass', 'Passe diário'),
          ('team-space', 'Espaço para equipas'), ('virtual-office', 'Escritório virtual'), ('meeting-room', 'Sala de reunião ou evento'), ('not-sure', 'Ainda não sei')],
   find_title='Onde <small class="heading-aside">nos</small> <span class="tw-hl">encontrar</span>',
   find_lead='A 5 minutos a pé do metro do Rato, com o Jardim da Estrela ao virar da esquina. Opções de estacionamento nas imediações.',
   directions='Como chegar'),
}


FU = {   # v414 Contact "find us" screen, after sondertattoolondon.com/find-the-shop — only facts already on the site
 'en': dict(kicker='Contact · Campo de Ourique, Lisbon', lead='We’ll show you around. Visits Monday to Friday, 10:00–17:00.',
            now='Team on site now · until 18:00', off='Team on site Monday to Friday, 9:00–18:00',
            addr='<span class="fu__street">Rua Saraiva de Carvalho, <b>1C</b></span>', addr_plain='Rua Saraiva de Carvalho, 1C, 1250-240 Lisboa',
            book='Book a visit', dirs='Get directions', copy='Copy address', copied='Address copied',
            rows=[('On foot', 'Pick one to see the way on the map.'), ('By metro', 'Rato, on the yellow line, is a 5-minute walk.'), ('By car', 'Parking options nearby.')],
            how='Getting here', more=('Not sure yet? See the <a href="/membership/">memberships</a> or the <a href="/private-offices/">private offices</a>.'), wa_line='Message us', call='Call', view='View', map='Map', shop='Shopfront', shop_alt='The entrance of Resvés at Rua Saraiva de Carvalho 1C, Campo de Ourique'),
 'pt': dict(kicker='Contacto · Campo de Ourique, Lisboa', lead='Mostramos-lhe o espaço. Visitas de segunda a sexta, das 10h00 às 17h00.',
            now='Equipa no local agora · até às 18h00', off='Equipa no local de segunda a sexta, das 9h00 às 18h00',
            addr='<span class="fu__street">Rua Saraiva de Carvalho, <b>1C</b></span>', addr_plain='Rua Saraiva de Carvalho, 1C, 1250-240 Lisboa',
            book='Marcar visita', dirs='Como chegar', copy='Copiar morada', copied='Morada copiada',
            rows=[('A pé', 'Escolha um para ver o caminho no mapa.'), ('De metro', 'O Rato, na linha amarela, fica a 5 minutos a pé.'), ('De carro', 'Opções de estacionamento nas imediações.')],
            how='Como chegar', more=('Ainda não sabe? Veja os <a href="/pt/planos/">planos</a> ou os <a href="/pt/escritorios-privados/">escritórios privados</a>.'), wa_line='Envie-nos uma mensagem', call='Ligar', view='Ver', map='Mapa', shop='Fachada', shop_alt='A entrada do Resvés na Rua Saraiva de Carvalho 1C, em Campo de Ourique'),
}


def find_us(after, lang):
    """v414: the map section becomes the page's first screen — map (or the shopfront) on the left, everything needed
    to get here on the right: title, a line, live team status, address + directions / copy, how to get here, contacts."""
    t = FU[lang]; h = CH[lang]
    i = after.index('<section class="section ct ct--walk"'); j = after.index('</section>', i) + len('</section>')
    sec = after[i:j]
    walks = re.search(r'<ul class="wl__list" data-walks>.*?</ul>', sec, flags=re.S).group(0)
    m0 = sec.index('<div class="ct__map">')
    end = sec.rindex('</div>', 0, sec.rindex('</section>'))          # closes .ct__grid
    mapblock = sec[m0:end].rstrip()
    tog = (f'<div class="fu__tog" role="group" aria-label="{t["view"]}"><button type="button" class="fu__tab" data-fu-view="map" aria-pressed="true">{t["map"]}</button>'
           f'<button type="button" class="fu__tab" data-fu-view="shop" aria-pressed="false">{t["shop"]}</button></div>')
    shop = (f'<figure class="fu__shop" hidden><img src="/img/hero/hero-entrance.webp" width="1280" height="720" alt="{t["shop_alt"]}" decoding="async"></figure>')
    mapblock = mapblock.replace('<div class="ct__map">', '<div class="ct__map fu__media" data-fu>', 1)   # v416: map only (no switch)
    mapblock = mapblock.replace('/img/map-campo-de-ourique.svg', '/img/map-campo-de-ourique-strong.svg', 1)   # v418: clearer streets on Contact
    rows = ''
    from features import ICONS
    keys = ['wi-pin', 'wi-metro', 'wi-parking']   # v422: the offices Location list's drawn icons (on foot, metro, car)
    for k, (lab, txt) in enumerate(t['rows']):
        extra = walks.replace('class="wl__list"', 'class="wl__list fu__chips"') if k == 0 else ''
        paths = ''.join(f'<path pathLength="1" style="--pj:{j}" d="{d}"/>' for j, d in enumerate(ICONS[keys[k]]))
        icon = (f'<span class="fu__ic" data-ic="{keys[k]}" aria-hidden="true"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.6" '
                f'stroke-linecap="round" stroke-linejoin="round" focusable="false">{paths}</svg></span>')
        rows += f'\n          <div class="fu__row">{icon}<dt>{lab}</dt><dd><p>{txt}</p>{extra}</dd></div>'
    wa = '<svg aria-hidden="true"><use href="#i-wa"/></svg>'
    _ic = lambda k: ('<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
                     + ''.join(f'<path d="{d}"/>' for d in ICONS[k]) + '</svg>')
    copy = (f'\n      <div class="fu__copy">'
            f'\n        <p class="label fu__kicker">{t["kicker"]}</p>'
            f'\n        <h1 id="hero-title" class="fu__title" data-acf="hero_title"><span>{h["l1"]}</span> <span>{h["l2"]}</span></h1>'
            f'\n        <p class="fu__lead" data-acf="hero_subtitle">{t["lead"]}</p>'
            f'\n        <p class="fu__status" data-fu-status><i aria-hidden="true"></i><span data-on hidden>{t["now"]}</span><span data-off>{t["off"]}</span></p>'
            f'\n        <address class="fu__addr">{t["addr"]}</address>'
            f'\n        <div class="fu__actions"><a class="btn btn--primary" href="#book">{t["book"]}{ARROW}</a>'
            f'<a class="fu__link" href="https://maps.google.com/?q=Rua+Saraiva+de+Carvalho+1C,+1250-240+Lisboa" rel="noopener">{t["dirs"]}<svg aria-hidden="true"><use href="#i-arrow"/></svg></a>'
            f'<button type="button" class="fu__link fu__copybtn" data-copy="{t["addr_plain"]}" data-done="{t["copied"]}"><span>{t["copy"]}</span></button></div>'
            f'\n        <dl class="fu__how" aria-label="{t["how"]}">{rows}\n        </dl>'
            f'\n        <ul class="fu__foot" data-acf="options.contact"><li><a class="fu__chan fu__chan--wa" href="https://wa.me/351932034939" rel="noopener"><span class="fu__chi">{wa}</span><span><small>WhatsApp</small>{t["wa_line"]}</span></a></li>'
            f'<li><a class="fu__chan" href="tel:+351932034939"><span class="fu__chi">{_ic("wi-phone")}</span><span><small>{t["call"]}</small>+351 932 034 939</span></a></li>'
            f'<li><a class="fu__chan" href="mailto:hello@resvescowork.pt"><span class="fu__chi">{_ic("wi-mail")}</span><span><small>Email</small>hello@resvescowork.pt</span></a></li></ul>'
            f'\n      </div>')
    hero = (f'<section class="section ct ct--walk fu" id="contact" data-tone="paper" aria-labelledby="hero-title" data-acf="find_us">\n    <span id="location" aria-hidden="true"></span>'
            f'\n    <div class="fu__grid">\n      {mapblock}{copy}\n    </div>\n  </section>')
    return hero, after[:i] + after[j:]


def need_size_selects(t, f, x):
    """v650: "What are you looking for?" and "How many people?" as two dropdowns side by side (were pill rows)."""
    opts = ''.join(f'<option value="{v}">{l}</option>' for v, l in t['needs'])
    sz = ''.join(f'<option value="{v}">{v}</option>' for v in ['1–2', '3–5', '6–10', '11–20', '20+'])
    return (f'<div class="field field--select"><label class="field__label" for="{x}-need">{f["need"]}</label>'
            f'<span class="sel"><select class="field__input" id="{x}-need" name="need" required aria-describedby="{x}-need-e"><option value="" disabled selected>{f["choose"]}</option>{opts}</select></span>'
            f'<span class="field__error" id="{x}-need-e">{f["need_e"]}</span></div>\n'
            f'        <div class="field field--select"><label class="field__label" for="{x}-size">{f["size"]} <span class="opt">{f["size_opt"]}</span></label>'
            f'<span class="sel"><select class="field__input" id="{x}-size" name="team_size"><option value="" selected>{f["choose_n"]}</option>{sz}</select></span></div>')

def contact(lang, c):
    """The visit form as the page's own section, in the offices quote form's design (.qm): copy + the ways to reach
    us on the left, the form on the right. Fields per BOOKING_ARCHITECTURE §3 (visit form); the plan is prefilled
    from ?plan= (landing.js v325)."""
    t = CT[lang]; f = t['f']
    pill = lambda name, v, label, req, k: (f'<label class="pill"><input type="radio" name="{name}" value="{v}"{" required" if req and k == 0 else ""}'
                                          f' aria-describedby="b-{name}-e"><span>{label}</span></label>')
    needs = ''.join(pill('need', v, l, True, k) for k, (v, l) in enumerate(t['needs']))
    sizes = ''.join(pill('team_size', v, v, False, k) for k, v in enumerate(['1–2', '3–5', '6–10', '11–20', '20+']))
    times = ''.join(pill('time', v, l, True, k) for k, (v, l) in enumerate([('morning', f['am']), ('afternoon', f['pm'])]))
    wa = '<svg aria-hidden="true"><use href="#i-wa"/></svg>'
    # v368: no ribbon on Contact
    # v414: no statement — the find-us screen above says it
    return f'''
  <!-- ============================================ Book a visit (v325: the page's form, in the offices quote form's design) -->
  <section class="section qm ct-book" id="book" data-tone="paper" aria-labelledby="book-title" data-acf="contact_book">
    <div class="container">
      <div class="qm__grid">
        <div class="qm__copy">
          <p class="label qm__label" data-acf="book_label">{t["label"]}</p>
          <h2 id="book-title" class="qm__title" data-acf="book_title">{t["title"]}</h2>
          <p class="qm__lead" data-acf="book_subtitle">{t["lead"]}</p>
          <p class="qm__sign" data-acf="book_sign">{t["sign"]}</p>
        </div>
        <div class="qm__form">
          <form class="form" data-validate novalidate action="{"/thank-you/visit/" if lang == "en" else "/pt/obrigado/visita/"}" data-acf="visit_form" data-visit-form>
            <input type="hidden" name="service" value="visit">
            <div class="form-grid">
              <div class="field"><label class="field__label" for="b-name">{f["name"]}</label><input class="field__input" id="b-name" name="name" autocomplete="name" required aria-describedby="b-name-e"><span class="field__error" id="b-name-e">{f["name_e"]}</span></div>
              <div class="field"><label class="field__label" for="b-email">{f["email"]}</label><input class="field__input" id="b-email" name="email" type="email" autocomplete="email" spellcheck="false" placeholder="{f["ph_email"]}" required aria-describedby="b-email-e"><span class="field__error" id="b-email-e">{f["email_e"]}</span></div>
              {need_size_selects(t, f, "b")}
              <div class="field"><label class="field__label" for="b-date">{f["day"]}</label><input class="field__input" id="b-date" name="date" type="date" data-min-today data-weekdays required aria-describedby="b-date-e b-date-h"><span class="field__hint" id="b-date-h">{f["weekday"]}</span><span class="field__error" id="b-date-e">{f["day_e"]}</span></div>
              <fieldset class="field field--pills"><legend class="field__label">{f["time"]}</legend><div class="pills" role="presentation">{times}</div><span class="field__error" id="b-time-e">{f["time_e"]}</span></fieldset>
              <div class="field span-2"><label class="field__label" for="b-msg">{f["msg"]} <span class="opt">{f["opt"]}</span></label><textarea class="field__input" id="b-msg" name="message" rows="2" placeholder="{f["ph_msg"]}"></textarea></div>
            </div>
            <label class="check"><input type="checkbox" name="privacy" required aria-describedby="b-pr-e"><span>{f["agree"]}</span><span class="field__error" id="b-pr-e">{f["agree_e"]}</span></label>
            <div class="form__foot"><button class="btn btn--primary" type="submit">{f["send"]}{ARROW}</button></div>
            <p class="form__status" role="status" tabindex="-1" hidden>{f["done"]}</p>
          </form>
        </div>
      </div>
    </div>
  </section>'''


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
    # v399: each page shares its own picture (was the private offices photo everywhere)
    og = {'features': ('og-features.jpg', 'The lounge by the shop window at Resvés Cowork, Campo de Ourique, Lisbon', 'A sala lounge junto à montra do Resvés Cowork, em Campo de Ourique, Lisboa'),
          'memberships': ('og-memberships.jpg', 'Members working at the shared desks at Resvés Cowork, Lisbon', 'Membros a trabalhar nas secretárias partilhadas do Resvés Cowork, em Lisboa')}.get(key)
    if og:
        head = re.sub(r'(<meta property="og:image" content=")[^"]*', lambda m: m.group(1) + SITE + '/img/' + og[0], head)
        head = re.sub(r'(<meta (?:property|name)="(?:og|twitter):image:alt" content=")[^"]*', lambda m: m.group(1) + (og[1] if en else og[2]), head)
        head = re.sub(r'(<meta (?:property|name)="twitter:image" content=")[^"]*', lambda m: m.group(1) + SITE + '/img/' + og[0], head)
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
    hero = un_two_columns(hero)   # v162: the intro in two columns, like the homepage (fixes the overlaps)
    # body: page sections, then the shared visit block (contact + map)
    after = rest[hero_j:]
    ct_i = after.index('<!-- ============================================ 07 · Contact')
    cm_i = after.index('<section class="section tm'); cm_j = after.index('</section>', cm_i) + len('</section>')
    community = after[cm_i:cm_j]
    body = {'memberships': lambda: memberships(lang, c), 'features': lambda: features(lang, c), 'about': lambda: about(lang, c, community),
            'contact': lambda: contact(lang, c)}[key]()
    if key == 'contact':   # v325: the shared contact block becomes "Find us here": no second form button — directions instead
        t = CT[lang]; ct = after[ct_i:]
        ct = re.sub(r'(<h2 id="ct-title" class="ct__title">).*?(</h2>)', lambda m: m.group(1) + t['find_title'] + m.group(2), ct, count=1, flags=re.S)
        ct = re.sub(r'(<p class="ct__lead">).*?(</p>)', lambda m: m.group(1) + t['find_lead'] + m.group(2), ct, count=1, flags=re.S)
        ct = re.sub(r'<div class="ct__actions">.*?</div>', lambda m: f'<div class="ct__actions"><a class="btn btn--primary" href="https://maps.google.com/?q=Rua+Saraiva+de+Carvalho+1C,+1250-240+Lisboa" rel="noopener">{t["directions"]}{ARROW}</a></div>', ct, count=1, flags=re.S)
        ct = re.sub(r'\s*<ul class="qm__alt">.*?</ul>', '', ct, count=1, flags=re.S)   # the ways to reach us already sit by the form
        after = after[:ct_i] + ct
        after = walk_contact(after, lang, lead=t['find_lead'])   # v344: the Features map section (walk list drives the map)
        after = after.replace('<h2 id="ct-title" class="ct__title">', '<h2 id="ct-title" class="ct__title" data-acf="contact_title">', 1)
    if key == 'about': body += '\n' + partners_html(c, 'paper').replace('id="lgs-title"', 'id="lgs-title" data-acf="partners_title"', 1)   # v357: offices title style   # v162: the logos on About too
    if key in ('features', 'contact', 'about', 'memberships'):   # v332: no preloader on this page (the scroll lock is never switched on; the markup is gone)
        head = head.replace("if (!reduce && (force || !seen)) {", "if (false) {   /* v332: no intro on the Features / Contact pages */", 1)
        pre = r'<div class="preloader" aria-hidden="true">.*?<span class="preloader__ring"></span>\s*</div>\n?'
        head = re.sub(pre, '', head, count=1, flags=re.S); rest = re.sub(pre, '', rest, count=1, flags=re.S)
        head = re.sub(r'<link rel="preload" as="image" href="/img/hero/[^"]*">\n?', '', head)
    if key in ('features', 'about', 'memberships'):   # v354: the visit block folded into the footer's final CTA
        after = merge_close(after, lang)
    if key == 'features':   # v328: its own hero (two26-style title + drawn scene) in place of the shared photo hero
        vb = re.search(r'<a class="btn btn--primary"[^>]*data-open-dialog="visit"[^>]*>.*?</a>', hero, flags=re.S)
        hero = features_hero(lang, p, vb.group(0) if vb else '')
        hero = re.sub(r'<span class="fh__stk[^"]*" aria-hidden="true">.*?</span>', '', hero)   # v450: no stickers on the Features hero
        hero = re.sub(r'\s*<p class="visually-hidden">[^<]*</p>', '', hero, count=1)
    if key == 'memberships':   # v348: its own hero, after studiomodular.be
        hero = memberships_hero(lang, p, '<a class="btn btn--primary" href="' + c['contact'] + '" data-open-dialog="visit" data-plan="coworking">' + c['cta'] + ARROW + '</a>')
    if key == 'about':   # v345: its own hero, after wearebulletproof.com/us
        hero = about_hero(lang, p, '<a class="btn btn--primary" href="' + c['contact'] + '" data-open-dialog="visit" data-plan="coworking">' + c['cta'] + ARROW + '</a>')
    if key == 'contact':   # v414: the find-us screen (map / shopfront + how to get here) is the page's first screen
        hero, after = find_us(after, lang)
        # v416: the form moves into the right column, under the ways to reach us; the map holds on the left all the way
        t = CT[lang]
        form = re.search(r'<div class="qm__form">.*?</form>\s*</div>', body, flags=re.S).group(0)
        book = (f'\n        <div class="qm ct-book fu__book" id="book" aria-labelledby="book-title" data-acf="contact_book">'
                f'<p class="label fu__blabel" data-acf="book_label">{t["label"]}</p>'
                f'<h2 id="book-title" class="fu__btitle" data-acf="book_title">{t["title"]}</h2>'
                f'<p class="fu__blead" data-acf="book_subtitle">{t["lead"]}</p>{form}</div>')
        k = hero.rindex('</ul>') + len('</ul>')
        hero = hero[:k] + book + f'\n        <p class="fu__more" data-acf="contact_more">{FU[lang]["more"]}</p>' + hero[k:]   # v478: the spec's internal links
        body = ''
    html = head + rest[:hero_i] + hero + '\n' + body + '\n\n  ' + after[ct_i:]
    if key == 'contact':   # v325: the form is on this page — every "Book a visit" scrolls to it instead of opening the dialog
        html = re.sub(r'href="[^"]*#contact" data-open-dialog="visit" data-plan="[^"]*"', 'href="#book"', html)
    out = PAGES / (f'{key}.html' if en else f'pt/{key}.html')
    out.write_text(html)
    return out


ROUTES = {f'{u.strip("/")}/index.html': (f'{k}.html' if u == URLS[k][0] else f'pt/{k}.html') for k in URLS for u in URLS[k]}

HF = {'en': dict(label='Contact us', t1='Get in', t2='touch', lead='Come by for a coffee and we’ll show you around. Visits Monday to Friday, 10:00–17:00.',
                 more='Questions first? See <a href="/contact/">all the ways to reach us</a>.'),
      'pt': dict(label='Contacto', t1='Entre em', t2='contacto', lead='Passe por cá para um café e mostramos-lhe o espaço. Visitas de segunda a sexta, das 10h00 às 17h00.',
                 more='Tem perguntas? Veja <a href="/pt/contacto/">todas as formas de nos contactar</a>.')}


def home_find_us(lang):
    """v503 homepage: the contact section in the Contact page's new design (v414+: map on the left, how to get here on
    the right — live status, address with directions / copy, on foot · metro · car, the channels) — no form: Book a
    visit opens the visit dialog. Rewrites the built home page (make_home.py writes it first)."""
    path = PAGES / ('home.html' if lang == 'en' else 'pt/home.html')
    html = path.read_text()
    if 'class="section ct ct--walk fu' in html:
        return path
    t = HF[lang]
    old = re.search(r'<section class="section ct" id="contact".*?</section>', html, flags=re.S).group(0)
    # v574: the homepage has no contact section any more — the footer carries the address, hours, directions and
    #   Book a visit (an empty #contact anchor stays for the old /#contact links)
    path.write_text(html.replace(old, '<span id="contact" class="anchor-only" aria-hidden="true"></span>', 1))
    return path
    act = re.search(r'<a class="btn btn--primary"[^>]*data-open-dialog="visit"[^>]*>.*?</a>', old, flags=re.S).group(0)
    sec, _ = find_us(walk_contact(old, lang), lang)
    sec = sec.replace('aria-labelledby="hero-title" data-acf="find_us"', 'aria-labelledby="ct-title" data-acf="find_us"', 1).replace('data-tone="paper"', 'data-tone="linen"', 1)
    sec = re.sub(r'<p class="label fu__kicker">[^<]*</p>', f'<p class="label fu__kicker">{t["label"]}</p>', sec, count=1)
    sec = re.sub(r'<h1 id="hero-title" class="fu__title"[^>]*>.*?</h1>',
                 f'<h2 id="ct-title" class="fu__title" data-acf="contact_heading">{t["t1"]} <span class="tw-hl">{t["t2"]}</span></h2>', sec, count=1, flags=re.S)
    sec = re.sub(r'<p class="fu__lead"[^>]*>.*?</p>', f'<p class="fu__lead" data-acf="contact_subtitle">{t["lead"]}</p>', sec, count=1, flags=re.S)
    sec = re.sub(r'<a class="btn btn--primary" href="#book">.*?</a>', act, sec, count=1, flags=re.S)
    sec = re.sub(r'\s*<ul class="fu__foot".*?</ul>', '', sec, count=1, flags=re.S)   # v505: the channels are in the footer (and the WhatsApp button) already
    sec = sec.replace('<section class="section ct ct--walk fu"', '<section class="section ct ct--walk fu fu--home"', 1)
    # v571: no photo; the map takes the room. The copy trimmed to the essentials: label, title, line, live status,
    #   address, Book a visit + directions, and the three walks (they drive the map) — no copy-address, metro or car rows
    sec = re.sub(r'\s*<button type="button" class="fu__link fu__copybtn".*?</button>', '', sec, count=1, flags=re.S)
    sec = re.sub(r'\s*<div class="fu__row"><span class="fu__ic" data-ic="wi-(?:metro|parking)".*?</div>', '', sec, flags=re.S)
    sec = re.sub(r'<span class="fu__ic" data-ic="wi-pin" aria-hidden="true">.*?</span><dt>.*?</dt><dd><p>.*?</p>', '<dt class="visually-hidden">' + ('On foot' if lang == 'en' else 'A pé') + '</dt><dd>', sec, count=1, flags=re.S)
    sec = sec.replace('<section class="section ct ct--walk fu fu--home"', '<section class="section ct ct--walk fu fu--home fu--lean"', 1)
    path.write_text(html.replace(old, sec, 1))
    return path


if __name__ == '__main__':
    for k in URLS:
        for l in ('en', 'pt'):
            print('wrote', build(k, l).relative_to(ROOT))
    for l in ('en', 'pt'):
        print('wrote', home_find_us(l).relative_to(ROOT))


# Client feedback (Dec 2026, §9): on the offices campaign landing the visit form asks only about the offices —
# which space, team size, move-in date and contact details (no day pass / virtual office / desk options).
CAMPAIGN = {
    'en': dict(space='Which space are you interested in?', space_e='Please choose a space.', choose='Choose one',
               size='How many people?', size_e='Please add your team size.', move='When would you like to move in?', move_e='Please pick a date.',
               spaces=[('Office 1', 'Office 1 · 17 m² · 6 people'), ('Office 3', 'Office 3 · 30 m² · 8 people'), ('Office 4', 'Office 4 · 40 m² · 12 people'),
                       ('Offices 3 + 4', 'Offices 3 + 4 · 70 m² · 20 people'), ('Premium Team Space', 'Premium Team Space · 90 m² · 24 people'), ('not-sure', 'Not sure yet')]),
    'pt': dict(space='Que espaço lhe interessa?', space_e='Escolha um espaço.', choose='Escolha uma opção',
               size='Quantas pessoas?', size_e='Indique o número de pessoas da sua equipa.', move='Quando gostaria de iniciar a utilização do escritório?', move_e='Escolha uma data.',
               spaces=[('Escritório 1', 'Escritório 1 · 17 m² · 6 pessoas'), ('Escritório 3', 'Escritório 3 · 30 m² · 8 pessoas'), ('Escritório 4', 'Escritório 4 · 40 m² · 12 pessoas'),
                       ('Escritórios 3 + 4', 'Escritórios 3 + 4 · 70 m² · 20 pessoas'), ('Premium Team Space', 'Premium Team Space · 90 m² · 24 pessoas'), ('not-sure', 'Ainda não sei')]),
}


def campaign_selects(lang, x):
    c = CAMPAIGN[lang]
    opts = ''.join(f'<option value="{v}">{l}</option>' for v, l in c['spaces'])
    sz = ''.join(f'<option value="{v}">{v}</option>' for v in ['1–2', '3–5', '6–10', '11–20', '20+'])
    return (f'<div class="field field--select"><label class="field__label" for="{x}-need">{c["space"]}</label>'
            f'<span class="sel"><select class="field__input" id="{x}-need" name="office" required aria-describedby="{x}-need-e"><option value="" disabled selected>{c["choose"]}</option>{opts}</select></span>'
            f'<span class="field__error" id="{x}-need-e">{c["space_e"]}</span></div>\n'
            f'        <div class="field field--select"><label class="field__label" for="{x}-size">{c["size"]}</label>'
            f'<span class="sel"><select class="field__input" id="{x}-size" name="team_size" required aria-describedby="{x}-size-e"><option value="" disabled selected>{c["choose"]}</option>{sz}</select></span>'
            f'<span class="field__error" id="{x}-size-e">{c["size_e"]}</span></div>\n'
            f'        <div class="field span-2"><label class="field__label" for="{x}-move">{c["move"]}</label><input class="field__input" id="{x}-move" name="move_in" type="date" data-min-today required aria-describedby="{x}-move-e"><span class="field__error" id="{x}-move-e">{c["move_e"]}</span></div>')


def visit_fields(lang, x='v', campaign=False):
    """v578: the visit pop-up's form = the Contact page form (BOOKING_ARCHITECTURE: same fields): name, email, what you
    are looking for, team size, a weekday, morning / afternoon, a message, privacy; same labels and messages."""
    t = CT[lang]; f = t['f']
    pill = lambda name, v, label, req, k: (f'<label class="pill"><input type="radio" name="{name}" value="{v}"{" required" if req and k == 0 else ""}'
                                          f' aria-describedby="{x}-{name}-e"><span>{label}</span></label>')
    needs = ''.join(pill('need', v, l, True, k) for k, (v, l) in enumerate(t['needs']))
    sizes = ''.join(pill('team_size', v, v, False, k) for k, v in enumerate(['1–2', '3–5', '6–10', '11–20', '20+']))
    times = ''.join(pill('time', v, l, True, k) for k, (v, l) in enumerate([('morning', f['am']), ('afternoon', f['pm'])]))
    return (f'''<input type="hidden" name="service" value="visit">
      <div class="form-grid">
        <div class="field"><label class="field__label" for="{x}-name">{f["name"]}</label><input class="field__input" id="{x}-name" name="name" autocomplete="name" required aria-describedby="{x}-name-e"><span class="field__error" id="{x}-name-e">{f["name_e"]}</span></div>
        <div class="field"><label class="field__label" for="{x}-email">{f["email"]}</label><input class="field__input" id="{x}-email" name="email" type="email" autocomplete="email" spellcheck="false" placeholder="{f["ph_email"]}" required aria-describedby="{x}-email-e"><span class="field__error" id="{x}-email-e">{f["email_e"]}</span></div>
        {campaign_selects(lang, x) if campaign else need_size_selects(t, f, x)}
        <div class="field"><label class="field__label" for="{x}-date">{f["day"]}</label><input class="field__input" id="{x}-date" name="date" type="date" data-min-today data-weekdays required aria-describedby="{x}-date-e {x}-date-h"><span class="field__hint" id="{x}-date-h">{f["weekday"]}</span><span class="field__error" id="{x}-date-e">{f["day_e"]}</span></div>
        <fieldset class="field field--pills"><legend class="field__label">{f["time"]}</legend><div class="pills" role="presentation">{times}</div><span class="field__error" id="{x}-time-e">{f["time_e"]}</span></fieldset>
        <div class="field span-2"><label class="field__label" for="{x}-msg">{f["msg"]} <span class="opt">{f["opt"]}</span></label><textarea class="field__input" id="{x}-msg" name="message" rows="2" placeholder="{f["ph_msg"]}"></textarea></div>
      </div>
      <label class="check"><input type="checkbox" name="privacy" required aria-describedby="{x}-pr-e"><span>{f["agree"]}</span><span class="field__error" id="{x}-pr-e">{f["agree_e"]}</span></label>
      <div class="form__foot"><button class="btn btn--primary" type="submit">{f["send"]}{ARROW}</button><button class="link" type="button" data-close>{"Cancel" if lang == "en" else "Cancelar"}</button></div>
      <p class="form__status" role="status" tabindex="-1" hidden>{f["done"]}</p>''')
