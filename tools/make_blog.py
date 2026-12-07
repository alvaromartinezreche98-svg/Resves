"""v593 Blog — /blog/ + /pt/blog/ and posts at /blog/<post>/ + /pt/blog/<artigo>/ (PROPOSED_SITEMAP §3,
PAGE_UX_SPECIFICATIONS §7): stories about the space, the neighbourhood and events; "Book a visit" at the end of each
post; kept out of the menus and `noindex, follow` until at least three real posts are published (D8, SEO_ARCHITECTURE).

The three posts below are SAMPLES (marked on the page): written only from confirmed facts in
docs/SERVICES_AND_CONTENT.md (address, Rato 5 min, Estrela and the market "close by", two floors, 84 seats, the plans
and their prices + VAT). They show the templates and get replaced by the client's own posts.
Run after make_pages (uses its page shell): python3 tools/make_blog.py"""
import pathlib, re, html as H
import make_pages as mp
import lost_scene

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ROOT / 'pages'
ARROW = mp.ARROW
# v627 meta icons in the footer/contact icon style (line + a clay accent stroke): a calendar for the date, the clock for reading time
CAL = ('<svg class="bl__mi" viewBox="0 0 48 48" aria-hidden="true"><path d="M27 41l9-31h8L35 41z" style="fill:var(--bi-acc, var(--clay-300));stroke:none"/>'
       '<g fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><rect x="7" y="10" width="34" height="31" rx="5"/>'
       '<path d="M7 19h34M16 6v8M32 6v8"/><path d="M15 27h4M22 27h4M15 33h4"/></g></svg>')
CLK = '<svg class="bl__mi" viewBox="0 0 48 48" aria-hidden="true"><use href="#bi-clock"/></svg>'

IMG = lambda n, sizes, alt='', lazy=True: (f'<img src="/img/{n}-1600.webp" srcset="/img/{n}-800.webp 800w, /img/{n}-1600.webp 1600w" sizes="{sizes}" '
                                          f'width="1600" height="1067" alt="{alt}"{" loading=\"lazy\"" if lazy else ""} decoding="async">')

# ---- the posts (EN, PT side by side) — blocks: ('p', text) ('h2', text) ('quote', text) ('img', name, alt) ('list', [items])
POSTS = [
 dict(slug=('campo-de-ourique-five-minutes-from-rato', 'campo-de-ourique-a-cinco-minutos-do-rato'),
      cat=('Neighbourhood', 'Bairro'), date=('December 2026', 'Dezembro de 2026'), cover='lounge-window-plants',
      cover_alt=('The lounge by the street window at Resvés, Campo de Ourique', 'A sala junto à montra do Resvés, em Campo de Ourique'),
      title=('Campo de Ourique, five minutes from Rato', 'Campo de Ourique, a cinco minutos do Rato'),
      dek=('A quiet street, a garden round the corner and a market down the road: the neighbourhood around Resvés.',
           'Uma rua calma, um jardim ao virar da esquina e um mercado logo ali: o bairro à volta do Resvés.'),
      body=(
        [('p', 'Resvés sits on Rua Saraiva de Carvalho, a quiet street in Campo de Ourique. It is central without the noise: a five-minute walk from Rato metro, on the yellow line.'),
         ('h2', 'Getting here'),
         ('list', ['Rato metro (yellow line): a 5-minute walk', 'Jardim da Estrela: close by', 'Mercado de Campo de Ourique: close by']),
         ('p', 'Team on site Monday to Friday, 9:00–18:00. Members with a dedicated desk or a private office have 24/7 access.'),
         ('h2', 'Around the corner'),
         ('p', 'Jardim da Estrela is close by for a walk between calls, and the Campo de Ourique market is down the road for lunch. The street itself stays calm, which is why the space feels like a neighbourhood studio rather than a business centre.'),
         ('quote', 'It’s all about the people.'),
         ('img', 'plant-wall-art', 'The plant wall and artwork at Resvés'),
         ('p', 'Come by for a coffee and we will show you around.')],
        [('p', 'O Resvés fica na Rua Saraiva de Carvalho, uma rua calma em Campo de Ourique. Central, sem o ruído: a cinco minutos a pé do metro do Rato, na linha amarela.'),
         ('h2', 'Como chegar'),
         ('list', ['Metro do Rato (linha amarela): 5 minutos a pé', 'Jardim da Estrela: muito perto', 'Mercado de Campo de Ourique: muito perto']),
         ('p', 'Equipa no local de segunda a sexta, das 9h00 às 18h00. Os membros com secretária dedicada ou escritório privado têm acesso 24/7.'),
         ('h2', 'Ao virar da esquina'),
         ('p', 'O Jardim da Estrela fica perto para uma pausa entre chamadas, e o Mercado de Campo de Ourique está logo ali para o almoço. A rua mantém-se calma, por isso o espaço parece um estúdio de bairro e não um centro de negócios.'),
         ('quote', 'É tudo sobre as pessoas.'),
         ('img', 'plant-wall-art', 'A parede de plantas e as obras de arte no Resvés'),
         ('p', 'Passe por cá para um café e mostramos-lhe o espaço.')])),
 dict(slug=('inside-resves-two-floors', 'por-dentro-do-resves-dois-pisos'),
      cat=('The space', 'O espaço'), date=('December 2026', 'Dezembro de 2026'), cover='community-coworking',
      cover_alt=('Members at the shared desks of Resvés, under the plant wall', 'Membros nas secretárias partilhadas do Resvés, sob a parede de plantas'),
      title=('Inside Resvés: two floors, 84 seats', 'Por dentro do Resvés: dois pisos, 84 lugares'),
      dek=('Shared desks and lounges on the ground floor, four private offices one floor down, and natural light throughout.',
           'Secretárias partilhadas e lounges no piso térreo, quatro escritórios privados um piso abaixo e luz natural em todo o espaço.'),
      body=(
        [('p', 'Resvés opened in February 2019 as a locally-owned coworking space for people who value collaboration, authenticity and creativity. Today it has 84 seats over two floors.'),
         ('h2', 'The ground floor'),
         ('p', 'Shared desks, lounge areas and phone booths, with a fully-equipped kitchen where coffee and tea are free. The design is simple and lets the natural light and the artwork do the work.'),
         ('img', 'kitchen-coffee-corner', 'The kitchen corner with the coffee station'),
         ('h2', 'One floor down'),
         ('p', 'Four private offices for teams, furnished and ready, from six to twenty people (offices 3 and 4 can be joined). Meeting room hours are included.'),
         ('quote', 'Work independently, not alone.'),
         ('list', ['Meeting room and phone booths', 'Printer and mail services', 'Pet-friendly', '24/7 access with a dedicated desk or office'])],
        [('p', 'O Resvés abriu em fevereiro de 2019, um espaço de coworking local para quem valoriza a colaboração, a autenticidade e a criatividade. Hoje tem 84 lugares em dois pisos.'),
         ('h2', 'O piso térreo'),
         ('p', 'Secretárias partilhadas, zonas de lounge e phone booths, com uma cozinha totalmente equipada onde o café e o chá são gratuitos. O design é simples e deixa a luz natural e a arte falarem por si.'),
         ('img', 'kitchen-coffee-corner', 'O canto da cozinha com a estação de café'),
         ('h2', 'Um piso abaixo'),
         ('p', 'Quatro escritórios privados para equipas, mobilados e prontos, de seis a vinte pessoas (os escritórios 3 e 4 podem ser unidos). As horas de sala de reuniões estão incluídas.'),
         ('quote', 'Trabalhe de forma independente, mas não sozinho.'),
         ('list', ['Sala de reuniões e phone booths', 'Impressora e serviço de correio', 'Pet-friendly', 'Acesso 24/7 com secretária dedicada ou escritório'])])),
 dict(slug=('day-pass-hot-desk-or-your-own-desk', 'passe-diario-hot-desk-ou-secretaria-propria'),
      cat=('Memberships', 'Planos'), date=('December 2026', 'Dezembro de 2026'), cover='meeting-room',
      cover_alt=('The meeting room at Resvés', 'A sala de reuniões do Resvés'),
      title=('Day pass, hot desk or your own desk?', 'Passe diário, hot desk ou secretária própria?'),
      dek=('A short guide to the plans at Resvés and who each one suits. All prices are without VAT.',
           'Um guia rápido aos planos do Resvés e a quem se adequa cada um. Todos os preços sem IVA.'),
      body=(
        [('p', 'Here is how the plans compare, so you can pick the one that fits the way you work.'),
         ('h2', 'A few days a month'),
         ('p', 'Passes work for flexible weeks: a day pass is 25€, four days 88€ and eight days 150€ (Monday to Friday, 9:00–18:00, except national holidays).'),
         ('h2', 'Every day, any desk'),
         ('p', 'The monthly hot desk (205€) gives you the shared desks, the lounges and the phone booths during the team’s hours.'),
         ('h2', 'Your own desk'),
         ('p', 'A dedicated desk is yours, with an ergonomic chair and 24/7 access: Cosy at 255€ a month or Sunny at 295€. Bring your monitor or rent one.'),
         ('quote', 'Coworking is all about flexibility.'),
         ('list', ['Teams: private offices from 1,100€ a month', 'A company address: the virtual office, 540€ a year', 'Meeting room for non-members: 20€ an hour'])],
        [('p', 'Veja como se comparam os planos e escolha o que se adequa à sua forma de trabalhar.'),
         ('h2', 'Alguns dias por mês'),
         ('p', 'Os passes servem semanas flexíveis: o passe diário custa 25€, quatro dias 88€ e oito dias 150€ (de segunda a sexta, das 9h00 às 18h00, exceto feriados nacionais).'),
         ('h2', 'Todos os dias, qualquer secretária'),
         ('p', 'O hot desk mensal (205€) dá-lhe as secretárias partilhadas, as zonas de lounge e as phone booths durante o horário da equipa.'),
         ('h2', 'A sua própria secretária'),
         ('p', 'A secretária dedicada é só sua, com cadeira ergonómica e acesso 24/7: Cosy por 255€ por mês ou Sunny por 295€. Traga o seu monitor ou alugue um.'),
         ('quote', 'Coworking é tudo sobre flexibilidade.'),
         ('list', ['Equipas: escritórios privados desde 1.100€ por mês', 'Uma morada para a empresa: o escritório virtual, 540€ por ano', 'Sala de reuniões para não membros: 20€ por hora'])])),
]

T = {'en': dict(base='/blog/', label='Blog', title='Stories from <span class="tw-hl">Campo de Ourique</span>', plain='Stories from Campo de Ourique',
                lead='The space, the neighbourhood and the people who work here.', sample='Sample post', read='min read', more='Read the story',
                all='All stories', all_s='All', stories='stories', filter='Filter by topic', none='No stories in this topic yet.', cta_t='Come and see it for yourself', cta_l='Visits Monday to Friday, 10:00–17:00. We’ll show you around.',
                cta='Book a visit', next='More stories', back='All stories', by='Resvés Cowork', home='/', desc='Stories about Resvés Cowork, the space and the neighbourhood of Campo de Ourique, Lisbon.'),
     'pt': dict(base='/pt/blog/', label='Blog', title='Histórias de <span class="tw-hl">Campo de Ourique</span>', plain='Histórias de Campo de Ourique',
                lead='O espaço, o bairro e as pessoas que trabalham aqui.', sample='Artigo de exemplo', read='min de leitura', more='Ler a história',
                all='Todas as histórias', all_s='Todas', stories='histórias', filter='Filtrar por tema', none='Ainda não há histórias neste tema.', cta_t='Venha conhecer o espaço', cta_l='Visitas de segunda a sexta, das 10h00 às 17h00. Mostramos-lhe o espaço.',
                cta='Marque uma visita', next='Mais histórias', back='Todas as histórias', by='Resvés Cowork', home='/pt/', desc='Histórias sobre o Resvés Cowork, o espaço e o bairro de Campo de Ourique, em Lisboa.')}


def _read(body):
    words = sum(len(re.findall(r'\w+', b[1] if isinstance(b[1], str) else ' '.join(b[1]))) for b in body if b[0] != 'img')
    return max(1, round(words / 200))


def _visit(lang):
    return (f'<a class="btn btn--primary" href="{"/contact/" if lang == "en" else "/pt/contacto/"}" data-open-dialog="visit" data-plan="not-sure">{T[lang]["cta"]}{ARROW}</a>')


def _slugcat(post):
    return re.sub(r'[^a-z]+', '-', post['cat'][0].lower()).strip('-')


def card(post, lang, i, big=False):
    """v622 every story is one grounded card: the photo inset at the top (category + sample tags on it), then date and
    reading time, title, dek and a footer pinned to the card's foot (read link + round arrow)"""
    k = 0 if lang == 'en' else 1; t = T[lang]
    href = t['base'] + post['slug'][k] + '/'
    return (f'''
      <article class="bl__card{" bl__card--big" if big else ""}" style="--k:{i}" data-cat="{_slugcat(post)}">
        <a class="bl__link" href="{href}" aria-label="{H.escape(post["title"][k])}"></a>
        <figure class="bl__pic">{IMG(post["cover"], "(min-width: 900px) 50vw, 100vw" if big else "(min-width: 900px) 33vw, 100vw", "", lazy=not big)}
          <span class="bl__tags"><span class="bl__cat">{post["cat"][k]}</span><span class="bl__sample">{t["sample"]}</span></span></figure>
        <div class="bl__body">
          <p class="bl__meta"><span>{CAL}{post["date"][k]}</span><span>{CLK}{_read(post["body"][k])} {t["read"]}</span></p>
          <h2 class="bl__title">{post["title"][k]}</h2>
          <p class="bl__dek">{post["dek"][k]}</p>
          <p class="bl__foot"><span class="bl__more">{t["more"]}</span><span class="bl__go" aria-hidden="true">{ARROW}</span></p>
        </div>
      </article>''')


def index(lang):
    t = T[lang]; en = lang == 'en'
    cards = card(POSTS[0], lang, 0, True) + ''.join(card(p, lang, i + 1) for i, p in enumerate(POSTS[1:]))
    cats = []
    for p in POSTS:
        if p['cat'][0] not in [c[0] for c in cats]: cats.append((p['cat'][0], p['cat'][1 if not en else 0], _slugcat(p)))
    chips = (f'<button type="button" class="bl__chip" aria-pressed="true" data-bl-filter="all">{t["all_s"]}<b>{len(POSTS)}</b></button>'
             + ''.join(f'<button type="button" class="bl__chip" aria-pressed="false" data-bl-filter="{c[2]}">{c[1]}<b>{sum(1 for p in POSTS if _slugcat(p) == c[2])}</b></button>' for c in cats))
    main = f'''<main class="bl bl--v2" id="main">
  <header class="bl__hero" data-tone="paper">
    <div class="bl__hero-in">
      <div class="bl__art" aria-hidden="true">{lost_scene.scene_blog()}</div>
      <p class="label">Resvés Cowork · {t["label"]}</p>
      <h1 class="bl__h1">{t["title"]}</h1>
      <p class="bl__lead">{t["lead"]}</p>
    </div>
  </header>
  <section class="bl__list" data-tone="linen" aria-labelledby="bl-all">
    <div class="bl__bar">
      <h2 id="bl-all" class="bl__bar-h">{t["all"]}</h2>
      <div class="bl__chips" role="group" aria-label="{t["filter"]}">{chips}</div>
    </div>
    <div class="bl__grid">{cards}
    </div>
    <p class="bl__none" hidden>{t["none"]}</p>
  </section>
</main>
'''
    return mp.page('en' if en else 'pt-PT', 'bl-page', f'Blog | Resvés Cowork', t['desc'], t['base'], '/blog/', '/pt/blog/', main, index=False)


def post_page(post, lang):
    t = T[lang]; en = lang == 'en'; k = 0 if en else 1
    url = t['base'] + post['slug'][k] + '/'
    out = []
    for b in post['body'][k]:
        if b[0] == 'p': out.append(f'<p>{b[1]}</p>')
        elif b[0] == 'h2': out.append(f'<h2>{b[1]}</h2>')
        elif b[0] == 'quote': out.append(f'<blockquote class="bp__quote"><p>{b[1]}</p></blockquote>')
        elif b[0] == 'img': out.append(f'<figure class="bp__fig">{IMG(b[1], "(min-width: 900px) 46rem, 100vw", b[2])}<figcaption>{b[2]}</figcaption></figure>')
        elif b[0] == 'list': out.append('<ul class="bp__list">' + ''.join(f'<li>{x}</li>' for x in b[1]) + '</ul>')
    others = [p for p in POSTS if p is not post]
    more = ''.join(card(p, lang, i) for i, p in enumerate(others))
    main = f'''<main class="bp" id="main">
  <header class="bp__hero" data-tone="paper">
    <p class="bp__crumb"><a href="{t["base"]}">{t["back"]}</a></p>
    <p class="bl__meta"><span class="bl__cat">{post["cat"][k]}</span><span>{CAL}{post["date"][k]}</span><span>{CLK}{_read(post["body"][k])} {t["read"]}</span><span class="bl__sample">{t["sample"]}</span></p>
    <h1 class="bp__h1">{post["title"][k]}</h1>
    <p class="bp__dek">{post["dek"][k]}</p>
    <figure class="bp__cover">{IMG(post["cover"], "(min-width: 1200px) 72rem, 100vw", post["cover_alt"][k], lazy=False)}</figure>
  </header>
  <article class="bp__text" data-tone="paper">
    {chr(10).join("    " + x for x in out).strip()}
    <aside class="bp__cta">
      <div><p class="bp__cta-t">{t["cta_t"]}</p><p class="bp__cta-l">{t["cta_l"]}</p></div>
      {_visit(lang)}
    </aside>
  </article>
  <section class="bl__grid bl__grid--more" data-tone="paper" aria-labelledby="bp-more">
    <h2 id="bp-more" class="bl__more-h">{t["next"]}</h2>{more}
  </section>
</main>
'''
    return mp.page('en' if en else 'pt-PT', 'bl-page bp-page', f'{H.escape(post["title"][k])} | Resvés Cowork', H.escape(post['dek'][k]), url,
                   '/blog/' + post['slug'][0] + '/', '/pt/blog/' + post['slug'][1] + '/', main, index=False)


OUT, ROUTES = {}, {}
for lang in ('en', 'pt'):
    pre = '' if lang == 'en' else 'pt/'
    OUT[f'{pre}blog.html'] = index(lang); ROUTES[f'{pre}blog/index.html'] = f'{pre}blog.html'
    for p in POSTS:
        s = p['slug'][0 if lang == 'en' else 1]
        OUT[f'{pre}blog-{s}.html'] = post_page(p, lang); ROUTES[f'{pre}blog/{s}/index.html'] = f'{pre}blog-{s}.html'

if __name__ == '__main__':
    for name, h in OUT.items():
        (PAGES / name).parent.mkdir(parents=True, exist_ok=True)
        (PAGES / name).write_text(h)
        print('wrote', name)
