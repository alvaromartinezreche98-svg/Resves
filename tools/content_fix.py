"""v577 content + SEO pass for the five main pages (home, memberships, features, about, contact; EN + PT), from the
2026-12-02 audit against docs/SERVICES_AND_CONTENT.md, PAGE_UX_SPECIFICATIONS.md and SEO_ARCHITECTURE.md.

early(html, dest): visible copy — fixes (facts that the docs don't back, PT grammar / formality, EN–PT mismatches,
    duplicated lines) and shorter headings / descriptions built only from the client's own wording. Runs right after
    absolutise, before the motion / heading passes split words into spans.
late(html, dest): the head — one og:title = <title>, page meta descriptions within 155 characters, a share image per
    page, and JSON-LD cleaned (no invented schema type, office offers only on Private offices, the real price range,
    the PT url, Instagram as sameAs).
Every replacement that finds nothing is reported, so a copy change upstream can't silently undo a fix."""
import json, re, sys

PAGES = {'index.html': 'home', 'pt/index.html': 'home', 'membership/index.html': 'mb', 'pt/planos/index.html': 'mb',
         'the-space/index.html': 'ft', 'pt/o-espaco/index.html': 'ft', 'about/index.html': 'ab', 'pt/sobre-nos/index.html': 'ab',
         'contact/index.html': 'ct', 'pt/contacto/index.html': 'ct'}

# (page keys or '*', old, new, optional) — EN and PT side by side; optional = no warning when absent on a page
EN = [
    # ---- shared (wherever the block appears)
    ('home mb', 'Host your workshop with Resvés. The space comes equipped with a whiteboard, coffee, water, wifi and a projector.',
     'Host your workshop at Resvés: whiteboard, coffee, water, wifi and a projector.'),
    ('home mb', 'Receive your mail &amp; packages, and have your company registered at our desirable address.',
     'Register your company at our address and receive your mail and parcels.'),
    ('home mb', '>Book Now<', '>Book now<', 1), ('home mb', '>Contact Us<', '>Contact us<', 1), ('home mb', '>Request Proposal<', '>Request a proposal<', 1),
    ('*', 'Rua Saraiva de Carvalho, 1C', 'Rua Saraiva de Carvalho 1C', 1),
    # ---- home
    ('home', 'We are centrally located on a quiet street of Campo de Ourique, just a 5-minute walk from the buzzing Rato, the beautiful Estrela Park and various great restaurants.',
     'A quiet street in Campo de Ourique, a 5-minute walk from Rato, Estrela Park and great restaurants.'),
    ('home', 'The desks can be rented individually or as a group for companies, making it the ideal workspace for creative startups and professionals. Additionally, the four private offices are perfect for teams looking for privacy and a central location for their base in Lisbon.',
     'Desks for one or for your whole company, plus four private offices for teams who want a central base in Lisbon.'),
    ('home', 'The space is designed with a simplistic design that celebrates the natural light and quirky artwork, where each corner is filled with small details to promote productivity and a sense of community.',
     'A simple design that celebrates natural light and quirky artwork, with small details that promote focus and community.'),
    ('home', 'Our members have access to phone booths, various lounge areas, an outdoor terrace and a fully-equipped kitchen with free coffee, tea, and ',
     'Phone booths, lounge areas, an outdoor terrace and a fully-equipped kitchen with free coffee, tea and '),
    ('home', '<p>Members tell us the energy here feels special. We say it’s the people.</p>', '', 1),   # the concept's 3rd step says it already
    ('home', '<p class="mb__price"><span>Day Pass</span> <b>25€</b>', '<p class="mb__price"><span>From</span> <b>25€</b>'),
    ('home', 'Furnished offices with the meeting room, phone booths, events and coffee &amp; tea.', 'Furnished, with the meeting room, phone booths, events and coffee &amp; tea.', 1),
    ('home', 'Elegant solutions to support your business and', 'Solutions for your business and'),
    ('home', 'Solutions for your business and <span class="tw-hl">personal growth.</span>', 'Solutions for your business <span class="tw-hl">&amp; growth.</span>', 1),   # v643 shorter
    ('home', '(20€ / hour)', '(20€ + VAT / hour)', 1),
    ('home', '84 desks', '84 seats', 1),
    # ---- memberships
    ('mb', 'Choose a membership that best fits your needs and if you don’t find what you’re looking for, contact us.', 'Choose the plan that fits you. Can’t find it? Contact us.', 1),
    ('mb', "Choose a membership that best fits your needs and if you don't find what you're looking for, contact us.", 'Choose the plan that fits you. Can’t find it? Contact us.', 1),
    ('mb', 'Every plan, from a single day to a year.', 'Compare the plans', 1),
    ('mb', 'Passes and a monthly hot desk for flexible weeks, a desk of your own, space for visiting teams and an address for your company. Private offices have their own page.',
     'Passes, a monthly hot desk, your own desk, team space and a company address. Private offices have their own page.', 1),
    ('mb', 'Tailored space for remote or hybrid teams spending a few days or weeks in Lisbon.', 'For remote or hybrid teams, for a few days or weeks.', 1),
    ('mb', 'The meeting room can also be booked by the hour if you are not a member.', 'Book it by the hour, no membership needed.', 1),
    ('mb', 'Other Solutions', 'Other solutions', 1),
    ('mb', 'data-t="day pass">day pass<', 'data-t="passes">passes<'),   # "from a day / day pass" read twice
    # ---- features
    ('ft', 'Fast, reliable wifi for calls and uploads.', 'Fibre internet, included.'),
    ('ft', 'Moments for body and mind at work.', 'Ask us what’s on this month.'),
    ('ft', 'On every desk. Bring a monitor or rent one.', 'With a dedicated desk or office. Bring or rent a monitor.'),
    ('ft', '24/7 with a desk or office. Hot desks 9h–18h.', '24/7 with a dedicated desk or office. Hot desks 9:00–18:00.'),
    ('ft', 'For members, or 20€ / hour for non-members.', 'For members, or 20€ + VAT / hour for non-members.'),
    ('ft', 'A quiet street, 5 minutes from Rato.', 'A quiet street, a 5-minute walk from Rato metro.'),
    ('ft', 'The four private offices, furnished and ready for teams of up to 20 people.', 'Four furnished offices for teams of up to 20.'),
    ('ft', 'The shared desks, the lounge areas, the kitchen and the outdoor terrace.', 'Shared desks, lounges, the kitchen and the terrace.'),
    ('ft', 'Hover to play', 'Hover or tap to play', 1),
    # ---- about
    ('ab', 'Since 2019 in Campo de Ourique: a few numbers about the place.', 'A few numbers about the place.'),
    ('ab', 'Our purpose is to create a space in which our people feel embraced and safe, giving them the foundation to produce, create, inspire and grow.',
     'To create a space where our people feel embraced and safe, with the foundation to produce, create, inspire and grow.', 1),
    ('ab', 'The space is designed with a simplistic design that celebrates the natural light and quirky artwork, where each corner is filled with small details to promote productivity and a sense of community.',
     'A simple design that celebrates natural light and quirky artwork, with small details in every corner for focus and community.', 1),
    ('ab', 'The desks can be rented individually or as a group for companies, making it the ideal workspace for creative startups and professionals. Additionally, the four private offices are perfect for teams looking for privacy and a central location for their base in Lisbon.',
     'Rent a desk for one, or a group of desks for your company. Teams who want privacy can take one of four private offices.', 1),
    ('ab', 'We do this by designing a clean but warm environment, by curating activities that bring people together in meaningful ways, and by simply being good and doing good.',
     'A clean but warm space, activities that bring people together in meaningful ways, and simply being good and doing good.', 1),
    ('ab', ' We often hear from our members that the energy here feels special. We say it’s because of the people.', '', 1),
    ('ab', 'If you value collaboration, respect, honesty, creativity, growth, and a good laugh — you will be welcomed here!', 'If these are your values, you will be welcomed here!', 1),
    ('ab', '<span>Campo de Ourique, Lisboa</span>', '<span>Campo de Ourique, Lisbon</span>', 1),
    ('ab', '84</span><span class="ax__l">Desks', '84</span><span class="ax__l">Seats', 1),
    # ---- contact
    ('ct', 'Pick one to see the way on the map.', 'Tap a place to see the route.', 1),
    ('ct', 'Rato, on the yellow line, is a 5-minute walk.', 'Rato (yellow line), 5 minutes on foot.', 1),
    ('ct', 'Tell us when suits you and what you’re looking for.', 'Choose a day and tell us what you need.', 1),
    ('ct', 'Please add an email.', 'Please add an email we can reply to.', 1),
    ('ct', '<img src="/img/map-campo-de-ourique-strong.svg" width="600" height="900" alt=""',
     '<img src="/img/map-campo-de-ourique-strong.svg" width="600" height="900" alt="Map of Campo de Ourique: Resvés Cowork, Rato metro, Jardim da Estrela and Campo de Ourique Market"', 1),
]
PT = [
    ('home mb', 'Se pretende organizar um workshop ou evento, o nosso Hall pode ser adaptado para vos receber. Disponibilizamos quadro branco, café, água, wifi e projetor.',
     'Organize o seu workshop ou evento no Resvés: quadro branco, café, água, wifi e projetor.'),
    ('home mb', 'Registe a sua empresa numa morada de prestígio no centro de Lisboa e receba o seu correio e encomendas.',
     'Registe a sua empresa na nossa morada e receba o seu correio e encomendas.'),
    ('home mb', '>Reserve Aqui<', '>Reserve aqui<', 1), ('home mb', '>Pedir Proposta<', '>Peça uma proposta<', 1), 
    ('home mb', 'Sob Pedido', 'Sob pedido', 1),
    ('home mb', 'uma desk flexível', 'uma secretária flexível', 1), ('home mb', 'Uma desk só sua', 'Uma secretária só sua', 1),
    ('home mb', '>Dedicated Desk<', '>Secretária Dedicada<', 1), ('home mb', '>Team Spaces<', '>Espaços de Equipa<', 1),
    ('home mb', 'Escolha uma membership', 'Escolha um plano', 1), ('home mb', 'Ainda sem membership?', 'Ainda sem plano?', 1),
    ('home mb', 'Privada, até 20', 'Privado, até 20', 1), ('home mb', 'Mesas partilhadas', 'Secretárias partilhadas', 1),
    ('*', 'Rua Saraiva de Carvalho, 1C', 'Rua Saraiva de Carvalho 1C', 1),
    ('*', 'inspirarem-se e crescerem', 'inspirar-se e crescer', 1),
    ('*', 'onde as pessoas <mark class="mk">se sentem acolhidas</mark>, onde lhes é dada uma boa base', 'onde as pessoas <mark class="mk">se sintam acolhidas e seguras</mark>, com uma boa base', 1),
    ('*', 'onde as pessoas se sentem acolhidas, onde lhes é dada uma boa base', 'onde as pessoas se sintam acolhidas e seguras, com uma boa base', 1),
    ('*', 'As nossas desks podem ser alugadas', 'As nossas secretárias podem ser alugadas', 1),
    # ---- home
    ('home', 'href="#memberships">Memberships<', 'href="#memberships">Planos<', 1),
    ('home', 'Encontramo-nos no centro de Lisboa, numa zona calma em Campo de Ourique, apenas a 5 minutos do Largo do Rato, do belíssimo Jardim da Estrela e de diversos locais de interesse.',
     'Numa rua calma de Campo de Ourique, a 5 minutos do Largo do Rato, do Jardim da Estrela e de bons restaurantes.'),
    ('home', 'As nossas secretárias podem ser alugadas tanto de forma individual, como em grupo para empresas, proporcionando assim um espaço de trabalho ideal e flexível para profissionais e startups. Para além disso, os nossos quatro escritórios privados são perfeitos para equipas que procuram privacidade e uma base para desenvolverem o seu trabalho no centro de Lisboa.',
     'Secretárias individuais ou para toda a empresa, e quatro escritórios privados para equipas que procuram uma base no centro de Lisboa.'),
    ('home', 'Com um design simples que salienta a luz natural de Lisboa, com tons de amarelo e a presença de peças de arte originais, cada canto do espaço do nosso coworking está preenchido com pequenos detalhes que incentivam a produtividade e realçam o sentido de partilha e comunidade.',
     'Um design simples que salienta a luz natural e a arte original, com pequenos detalhes que incentivam a produtividade e a comunidade.'),
    ('home', 'Os nossos membros têm acesso a phone booths, zonas de lounge, uma zona exterior de esplanada e uma cozinha totalmente equipada com oferta de café, chá ',
     'Phone booths, zonas de lounge, esplanada exterior e cozinha equipada com café, chá '),
    ('home', '<p>Os membros dizem-nos que a energia do espaço é especial. Nós dizemos que são as pessoas.</p>', '', 1),
    ('home', '<p class="mb__price"><span>Passe Diário</span> <b>25€</b>', '<p class="mb__price"><span>Desde</span> <b>25€</b>', 1),
    ('home', 'Soluções personalizadas para apoiar o seu crescimento e da', 'Soluções para o seu negócio e', 1),
    ('home', '<span class="tw-hl">sua equipa.</span>', '<span class="tw-hl">crescimento pessoal.</span>', 1),
    ('home', 'Soluções para o seu negócio e <span class="tw-hl">crescimento pessoal.</span>', 'Soluções para o seu negócio <span class="tw-hl">e crescimento.</span>', 1),   # v643 shorter
    ('home', '(20€ / hora)', '(20€ + IVA / hora)', 1),
    # ---- memberships
    ('mb', 'Outras Soluções', 'Outras soluções', 1),
    ('mb', 'data-t="passe diário">passe diário<', 'data-t="passes">passes<'),
    # ---- features
    ('ft', 'Wi-Fi rápido e estável para chamadas.', 'Internet por fibra, incluída.'),
    ('ft', 'Momentos para o corpo e a mente.', 'Pergunte-nos o que está previsto este mês.'),
    ('ft', 'Em cada secretária. Traga ou alugue um monitor.', 'Com secretária dedicada ou escritório. Traga ou alugue um monitor.'),
    ('ft', '24/7 com secretária ou escritório. Hot desk 9h–18h.', '24/7 com secretária dedicada ou escritório. Hot desk 9h00–18h00.'),
    ('ft', 'Para membros, ou 20€ / hora para não membros.', 'Para membros, ou 20€ + IVA / hora para não membros.'),
    ('ft', 'Uma rua calma, a 5 minutos do Rato.', 'Uma rua calma, a 5 minutos a pé do metro do Rato.'),
    ('ft', 'Os quatro escritórios privados, mobilados e prontos para equipas até 20 pessoas.', 'Quatro escritórios mobilados para equipas até 20 pessoas.'),
    ('ft', 'As secretárias partilhadas, as zonas lounge, a cozinha e a esplanada.', 'Secretárias partilhadas, lounges, a cozinha e a esplanada.'),
    ('ft', 'Secretárias e zonas comuns sempre limpas.', 'Secretárias e zonas comuns mantidas limpas.', 1),
    ('ft', 'Passe o rato', 'Passe o rato ou toque', 1),
    # ---- about
    ('ab', 'Um coworking gerido localmente', 'Um espaço de coworking local', 1),
    ('ab', 'Desde 2019 em Campo de Ourique: alguns números sobre o espaço.', 'Alguns números sobre o espaço.'),
    ('ab', 'O nosso objetivo é criar um espaço onde as pessoas se sintam acolhidas e seguras, com uma boa base para produzir, criar, inspirar-se e crescer.',
     'Criar um espaço onde as pessoas se sintam acolhidas e seguras, com uma boa base para produzir, criar, inspirar-se e crescer.', 1),
    ('ab', 'Com um design simples que salienta a luz natural de Lisboa, com tons de amarelo e a presença de peças de arte originais, cada canto do espaço do nosso coworking está preenchido com pequenos detalhes que incentivam a produtividade e realçam o sentido de partilha e comunidade.',
     'Um design simples que valoriza a luz natural e a arte original, com pequenos detalhes em cada canto que incentivam a produtividade e a comunidade.', 1),
    ('ab', 'As nossas secretárias podem ser alugadas tanto de forma individual, como em grupo para empresas, proporcionando assim um espaço de trabalho ideal e flexível para profissionais e startups. Para além disso, os nossos quatro escritórios privados são perfeitos para equipas que procuram privacidade e uma base para desenvolverem o seu trabalho no centro de Lisboa.',
     'Alugue uma secretária individual ou várias para a sua empresa. As equipas que procuram privacidade podem escolher um dos quatro escritórios privados.', 1),
    ('ab', ' Ouvimos bastantes vezes dos nossos membros que a energia do espaço é especial. E nós respondemos sempre - é por causa das pessoas.', '', 1),
    ('ab', 'Se para si colaboração, respeito, honestidade, criatividade, crescimento e uma boa gargalhada são coisas valiosas - será muito bem-vindo aqui!',
     'Se estes também são os seus valores, será muito bem-vindo!', 1),
    ('ab', 'Sala de reunião com mesa comprida', 'Sala de reuniões com mesa comprida', 1),
    ('ab', '4,9</span><span class="ax__l">No Google', '4,9</span><span class="ax__l">Avaliação no Google', 1),
    # ---- contact
    ('ct', 'Aceita para enviar.', 'Aceite para enviar.', 1),
    ('ct', 'Obrigado. Confirmamos a sua visita por email.', 'Obrigado. Vamos confirmar a sua visita por email.', 1),
    ('ct', 'Indique um email.', 'Indique um email para lhe respondermos.', 1),
    ('ct', '>Marcar visita<', '>Marque uma visita<', 1),
    ('ct', 'Escolha um para ver o caminho no mapa.', 'Toque num local para ver o percurso.', 1),
    ('ct', 'O Rato, na linha amarela, fica a 5 minutos a pé.', 'Rato (linha amarela), a 5 minutos a pé.', 1),
    ('ct', 'Diga-nos quando lhe dá jeito e o que procura.', 'Escolha um dia e diga-nos o que procura.', 1),
    ('ct', '<img src="/img/map-campo-de-ourique-strong.svg" width="600" height="900" alt=""',
     '<img src="/img/map-campo-de-ourique-strong.svg" width="600" height="900" alt="Mapa de Campo de Ourique: Resvés Cowork, metro do Rato, Jardim da Estrela e Mercado de Campo de Ourique"', 1),
]

META = {   # (title, description) — None keeps the page's own
    'home': {'en': (None, None), 'pt': (None, None)},
    'mb': {'en': (None, None), 'pt': (None, None)},
    'ft': {'en': ('The Space: Coworking in Campo de Ourique | Resvés Cowork', 'Meeting room, phone booths, free coffee, a terrace and 24/7 access with a desk. Pet-friendly coworking in Campo de Ourique, Lisbon. Book a visit.'),
           'pt': (None, 'Sala de reuniões, phone booths, café grátis, esplanada e acesso 24/7 com secretária. Coworking pet-friendly em Campo de Ourique, Lisboa. Marque uma visita.')},
    'ab': {'en': ('About Us: Community Coworking in Lisbon | Resvés Cowork', 'Resvés is a locally-owned coworking space in Campo de Ourique, Lisbon, since 2019. Meet our community, read what members say and book a visit.'),
           'pt': ('Sobre Nós: Coworking em Campo de Ourique | Resvés Cowork', 'O Resvés é um coworking local em Campo de Ourique, Lisboa, desde 2019. Conheça a comunidade, leia o que dizem os membros e marque uma visita.')},
    'ct': {'en': (None, 'Book a visit to Resvés Cowork, Rua Saraiva de Carvalho 1C, Campo de Ourique, 5 min from Rato metro. Or call, email or WhatsApp +351 932 034 939.'),
           'pt': (None, 'Marque uma visita ao Resvés Cowork, Rua Saraiva de Carvalho 1C, Campo de Ourique, a 5 min do metro do Rato. Ligue, envie um email ou fale connosco no WhatsApp.')},
}
OG_IMG = {'home': 'og-home.jpg', 'mb': 'og-memberships.jpg', 'ft': 'og-features.jpg', 'ab': 'og-about.jpg', 'ct': 'og-contact.jpg'}


def _lang(dest):
    return 'pt' if dest.startswith('pt/') else 'en'


def early(html, dest):
    page = PAGES.get(dest)
    if not page:
        return html
    for row in (PT if _lang(dest) == 'pt' else EN):
        keys, old, new = row[0], row[1], row[2]
        opt = len(row) > 3
        if keys != '*' and page not in keys.split():
            continue
        if old in html:
            html = html.replace(old, new)
        elif not opt and new not in html:
            print(f'content_fix: not found on {dest}: {old[:70]!r}', file=sys.stderr)
    if page == 'home':   # the concept's 3rd step: no "More about us" link (the Community button right after has it)
        html = re.sub(r'\s*<a class="link" href="/(?:pt/sobre-nos|about)/">[^<]*(?:<svg.*?</svg>)?</a>', '', html, count=1, flags=re.S)
    return html


def _ld(html, dest, page, lang):
    def fix(m):
        try:
            data = json.loads(m.group(1))
        except ValueError:
            return m.group(0)
        def one(d):
            if not isinstance(d, dict):
                return d
            if d.get('additionalType') == 'https://schema.org/CoworkingSpace':
                d.pop('additionalType')
            if d.get('@type') == 'LocalBusiness':
                d.pop('makesOffer', None)   # office offers belong to the Private offices page
                d['priceRange'] = '€25–€3,100 + VAT' if lang == 'en' else '25 €–3.100 € + IVA'
                d.setdefault('sameAs', ['https://www.instagram.com/resvescowork/'])
                if lang == 'pt':
                    d['url'] = 'https://resvescowork.pt/pt/'
                if page in OG_IMG:
                    d['image'] = 'https://resvescowork.pt/img/' + OG_IMG[page]
            if d.get('@type') == 'WebSite' and lang == 'pt':
                d['url'] = 'https://resvescowork.pt/pt/'
            return d
        data = [one(x) for x in data] if isinstance(data, list) else one(data)
        return '<script type="application/ld+json">\n' + json.dumps(data, ensure_ascii=False) + '\n</script>'
    return re.sub(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', fix, html, flags=re.S)


def late(html, dest):
    page = PAGES.get(dest)
    html = html.replace('>Team in now<', '>Team on site now<')   # footer live status, every page
    # v608 audit fixes (docs + bugs), every page
    html = re.sub(r'\[(<a [^>]*>https://resvescowork\.pt/?</a>)\]', r'\1', html)          # privacy: template brackets
    for a, b in (('sempre - é', 'sempre — é'), ('Saraiva de Carvalho, 1C', 'Saraiva de Carvalho 1C'),   # NAP identical everywhere
                 ('Ligue, envie email ou WhatsApp.', 'Ligue, envie um email ou fale connosco no WhatsApp.'),
                 ('<b>84</b> desks', '<b>84</b> seats'), ('>fresh fruits<', '>fresh fruit<'),
                 ('<p class="mb__vat">(Prices do not include taxes)', '<p class="mb__vat">Prices are shown without VAT.'),   # PAGE_UX §3 row 11
                 ('<p class="mb__vat">(Os preços não incluem IVA)', '<p class="mb__vat">Os preços não incluem IVA.'),
                 ('href="/#contact">Contact<', 'href="/contact/">Contact<'), ('href="/pt/#contact">Contacto<', 'href="/pt/contacto/">Contacto<'),   # 404 quick links (PAGE_UX §10)
                 ('Proporcionamos isso ao criar um espaço de coworking clean e profissional, mas com ambiente acolhedor. Simultaneamente promovemos atividades que aproximam as pessoas, fomentando o convívio e criando relações próximas, que se refletem na energia que o espaço transmite.',
                  'Um espaço limpo mas acolhedor, atividades que aproximam as pessoas e, simplesmente, ser bom e fazer bem.')):   # PT = the EN line
        html = html.replace(a, b)
    if 'privac' in str(dest) and 'property="og:title"' not in html:   # SEO §5: og tags on every indexable page
        t = re.search(r'<title>(.*?)</title>', html); d = re.search(r'<meta name="description" content="([^"]*)"', html)
        c = re.search(r'<link rel="canonical" href="([^"]*)"', html); en_ = _lang(dest) == 'en'
        og = (f'\n<meta property="og:title" content="{t.group(1) if t else ""}">\n<meta property="og:description" content="{d.group(1) if d else ""}">'
              f'\n<meta property="og:locale" content="{"en_GB" if en_ else "pt_PT"}">\n<meta property="og:locale:alternate" content="{"pt_PT" if en_ else "en_GB"}">'
              f'\n<meta property="og:type" content="website">\n<meta property="og:site_name" content="Resvés Cowork">'
              + (f'\n<meta property="og:url" content="{c.group(1)}">' if c else '') + '\n<meta property="og:image" content="https://resvescowork.pt/img/og-home.jpg">')
        html = html.replace('</title>', '</title>' + og, 1)
    if 'thank-you' in str(dest) or 'obrigado' in str(dest):   # SEO_ARCHITECTURE §4
        html = html.replace('<meta name="robots" content="noindex, follow"', '<meta name="robots" content="noindex, nofollow"')
    # v607 footer Visit: the address IS the directions link (pin + address); the separate "Directions" line repeated it
    m = re.search(r'\s*<a href="(https://maps\.google\.com/[^"]*)" rel="noopener" class="fe__dir">.*?</a>', html, flags=re.S)
    if m and '<address translate="no">' in html:
        html = html[:m.start()] + html[m.end():]
        lab = 'Directions' if _lang(dest) == 'en' else 'Como chegar'
        html = re.sub(r'<address translate="no">(.*?)</address>', lambda a: (
            f'<address translate="no"><a class="fe__dir fe__addr" href="{m.group(1)}" rel="noopener" aria-label="{re.sub("<br>", ", ", a.group(1))} · {lab}">'
            '<svg class="fe__ic" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 21s-6.5-6.1-6.5-11a6.5 6.5 0 0 1 13 0c0 4.9-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.3"/></svg>'
            f'<span>{a.group(1).replace("<br>", "<span class=\"fe__sep\">,</span> <br class=\"fe__br\">", 1)}</span></a></address>'), html, count=1, flags=re.S)   # v804: comma + break (phones: one line)
    # v578: the visit pop-up asks exactly what the Contact page form asks (BOOKING_ARCHITECTURE), every page
    import make_site
    html = re.sub(r'(<dialog class="modal" id="visit".*?<form class="form"[^>]*>).*?(</form>)',
                  lambda m: m.group(1) + make_site.visit_fields(_lang(dest), campaign=str(dest) in ('private-offices/index.html', 'pt/escritorios-privados/index.html')) + m.group(2), html, count=1, flags=re.S)
    if not page:
        return html
    lang = _lang(dest)
    title, desc = META[page][lang]
    if title:
        html = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', html, count=1, flags=re.S)
    t = re.search(r'<title>(.*?)</title>', html, re.S).group(1)
    html = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + t, html, count=1)
    if desc:
        for attr in ('name="description"', 'property="og:description"'):
            html = re.sub(r'(<meta ' + attr + r' content=")[^"]*', lambda m: m.group(1) + desc, html, count=1)
    html = re.sub(r'(<meta property="og:image" content="https://resvescowork.pt/img/)[^"]*', lambda m: m.group(1) + OG_IMG[page], html, count=1)
    if page == 'mb':   # the H1's words are aria-hidden pieces: give it its sentence as real text (crawlers ignore aria-label)
        def h1(m):
            label = m.group(2)
            return m.group(1) + m.group(3) + f'<span class="visually-hidden">{label}</span>'
        html = re.sub(r'(<h1\b[^>]*?)\s+aria-label="([^"]*)"([^>]*>)', h1, html, count=1)
    return _ld(html, dest, page, lang)
