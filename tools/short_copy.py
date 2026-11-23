"""v227 Private offices — short copy (on request, 2026-11-23).

The client's copy stays word for word in the page sources (pages/private-offices.html, tools/make_pt.py), as the docs
require (PHASE_02_DECISIONS C3). This file swaps in a shorter version at build (tools/stage.py) for the offices page
only. Set SHORT = False to go back to the client's text — nothing else needs to change.

Rules kept: only true claims (nothing added, no new numbers); unconfirmed items keep their .tbc mark; H1, SEO title
and meta description, prices, office names/areas/desks, review quotes and form text are untouched; the FAQ JSON-LD
answers change together with the visible ones (each pair replaces every occurrence in the page). EN British, PT
European with the formal form (o seu), as in the client's offices copy.
"""

SHORT = True

PAGES = {'private-offices/index.html': 'en', 'pt/escritorios-privados/index.html': 'pt'}

# the duplicate label above the intro copy (the hero already carries it)
DROP = ['<p class="label un__eyebrow eyebrow" data-acf="intro_label"><span class="eyebrow__title">Private Offices · Lisbon</span></p>',
        '<p class="label un__eyebrow eyebrow" data-acf="intro_label"><span class="eyebrow__title">Escritórios Privados · Lisboa</span></p>']

EN = [
    # hero / intro
    ('>Explore our office options and find the right fit for your team.<', '>Find the right office for your team.<'),
    # v248 section 02 title: "Private offices in the heart of Lisbon." (what's included follows right after)
    ('<span class="un__t1"><span class="w" style="--w:0">Discover</span> <span class="w" style="--w:1">fully</span> <span class="w" style="--w:2">equipped</span></span> <span class="un__t2"><span class="tw-hl"><span class="w" style="--w:3">private</span> <span class="w" style="--w:4">offices</span></span></span>',
     '<span class="un__t1"><span class="w" style="--w:0">Private</span></span> <span class="un__t2"><span class="tw-hl"><span class="w" style="--w:1">offices</span></span></span>'),
    ('<small class="heading-aside w" style="--w:5">in the heart of</small> <span class="w" style="--w:6">Lisbon.</span>',
     '<small class="heading-aside w" style="--w:2">in the heart of</small> <span class="w" style="--w:3">Lisbon.</span>'),
    ('>Move in, make yourself at home and get straight to work, with the flexibility of a coworking space and a community that brings people together.<',
     '>Move in and get straight to work, with the flexibility of coworking and a community around you.<'),
    # what's included: card titles, plain and short
    ('<small class="heading-aside">Your</small> office, <small class="heading-aside">fully</small> equipped</h3>', 'Your office</h3>'),
    ('Everything <small class="heading-aside">beyond your</small> office</h3>', 'Beyond your office</h3>'),
    ('<small class="heading-aside">A</small> community <small class="heading-aside">to be part of</small></h3>', 'Community</h3>'),
    ('<small class="heading-aside">A</small> location <small class="heading-aside">that makes life</small> easier</h3>', 'Location</h3>'),
    ('All-inclusive · Ready from day one · No hidden hassles', 'All-inclusive · Ready from day one'),
    ('>Everything you need to work, grow and feel at home.<', '>Everything you need to work and grow.<'),
    ('>Forget the hassle of setting up and managing an office. Our private spaces come with the essentials already in place, so you can focus on your business while we handle the workspace.<',
     '>The essentials are already in place, so you can focus on your business.<'),
    ("Flexible layout — make the space your own and arrange it to suit your team's needs.", 'Flexible layout for your team.'),
    ('Fully equipped shared kitchen with complimentary coffee, tea, fruit and other essentials.', 'Shared kitchen with free coffee, tea and fruit.'),
    ('>Access to shared coworking areas.<', '>Shared coworking areas.<'),
    ('Virtual office services, including a professional business address and mail handling.', 'Business address and mail handling.'),
    ('Invitations to workshops, events and community gatherings.', 'Workshops, events and community gatherings.'),
    ('Opportunities to connect with an international network of entrepreneurs, tech professionals, artists and creatives.', 'An international network of entrepreneurs and creatives.'),
    ('Exclusive perks and discounts from our trusted local partners, including restaurants.', 'Perks and discounts from local partners.'),
    ('Central Lisbon location, just a 5-minute walk from Rato metro station.', '5-minute walk from Rato metro.'),
    ('Close to cafés, restaurants, Campo de Ourique Market and Jardim da Estrela.', 'Near cafés, Campo de Ourique Market and Jardim da Estrela.'),
    ('>Parking options available nearby.<', '>Parking nearby.<'),
    # offices
    ('Find your fit · Different sizes · Competitive pricing', 'Find your fit · Different sizes'),
    ('>A comfortable private office for a small team.<', '>For a small team.<'),
    ('>More room for your team and everyday collaboration.<', '>More room to work together.<'),
    ('>A spacious environment for larger teams.<', '>For larger teams.<'),
    ('>A combined space for teams that need room to grow together.<', '>Room to grow together.<'),
    # location
    ('Central Lisbon · Easy access · Local lifestyle', 'Central Lisbon · Easy access'),
    (">Set in one of Lisbon's most welcoming neighbourhoods, Resvés gives your team the convenience of a central location with the charm of a local community.<",
     ">One of Lisbon's most welcoming neighbourhoods: central, with local charm.<"),
    ('>Everything you need is just around the corner, from cafés and restaurants to green spaces and everyday essentials.<',
     '>Cafés, restaurants and green spaces are just around the corner.<'),
    ('>Steps away from local cafés and restaurants.<', '>Steps from cafés and restaurants.<'),
    # community
    ('More than an office · A place to connect', 'More than an office'),
    ('<p>Enjoy the privacy and focus of your own office while staying connected to everything happening around you.</p>',
     '<p>Your own office, with an international community around you.</p>'),
    ("<p>At Resvés, you'll find more than a place to work. You'll become part of an international community of people sharing ideas, experiences and opportunities.</p>",
     ''),
    # FAQ (visible answers and the FAQPage JSON-LD)
    ('A few things you might be wondering before making <mark class="mk">your move</mark>.', 'Quick answers before <mark class="mk">your move</mark>.'),
    ('We offer private offices in sizes from 17 m² to 70 m², suitable for teams with different space needs.', 'From 17 m² to 70 m², for teams of different sizes.'),
    ('Our offices are furnished and include high-speed internet, <span class="tbc" title="To confirm with the client: utilities and cleaning">utilities, daily cleaning</span> and 24/7 building access. You also benefit from access to shared spaces, meeting rooms, phone booths and our coworking community.',
     'Furniture, high-speed internet, <span class="tbc" title="To confirm with the client: utilities and cleaning">utilities, daily cleaning</span> and 24/7 access, plus shared spaces, meeting rooms and phone booths.'),
    ('Your team has 24/7 access to the building, so you can work whenever it suits you.', 'Your team has 24/7 access to the building.'),
    ("Availability depends on the office you're interested in. Get in touch and we'll let you know which spaces are ready for your team.",
     "It depends on the office. Get in touch and we'll tell you what's available."),
    ("Absolutely! We'd be happy to show you around, introduce you to the space and help you find the right office for your team.",
     "Absolutely! We'd be happy to show you around."),
    # pinned bar: one line on phones (the cards say "/ month + VAT" too)
    ('quote-bar__price">From <b>€1,100</b> / office / month + VAT<', 'quote-bar__price">From <b>€1,100</b> / month + VAT<'),
    # quote
    (">Tell us a little about your team and what you're looking for. We'll get back to you with the best available options and a tailored quote.<",
     ">Tell us about your team. We'll reply with the best options and a tailored quote.<"),
    # v250 What's included cards: one short line each
    ('>Furnished office, ready to move in.<', '>Furnished, ready to move in.<'),
    ('>Flexible layout for your team.<', '>Flexible layout.<'),
    ('>Water and electricity included.<', '>Water and electricity.<'),
    ('>24/7 building access.<', '>24/7 access.<'),
    ('>Shared kitchen with free coffee, tea and fruit.<', '>Kitchen with coffee, tea and fruit.<'),
    ('>Shared coworking areas.<', '>Coworking areas.<'),
    ('>Printer and scanner credits.<', '>Print and scan credits.<'),
    ('>On-site team support.<', '>On-site support.<'),
    ('>Business address and mail handling.<', '>Business address and mail.<'),
    ('>Workshops, events and community gatherings.<', '>Workshops and events.<'),
    ('>An international network of entrepreneurs and creatives.<', '>An international network.<'),
    ('>Perks and discounts from local partners.<', '>Local partner perks.<'),
    ('>5-minute walk from Rato metro.<', '>5 min from Rato metro.<'),
    ('>Near cafés, Campo de Ourique Market and Jardim da Estrela.<', '>Near the market and Jardim da Estrela.<'),
]

PT = [
    ('>Explore os nossos espaços e encontre a solução ideal para a sua equipa.<', '>Encontre o escritório certo para a sua equipa.<'),
    ('<span class="un__t1"><span class="w" style="--w:0">Descubra</span> <span class="w" style="--w:1">os</span> <span class="w" style="--w:2">nossos</span></span> <span class="un__t2"><span class="tw-hl"><span class="w" style="--w:3">escritórios</span> <span class="w" style="--w:4">privados,</span></span></span>',
     '<span class="un__t1"><span class="w" style="--w:0">Escritórios</span></span> <span class="un__t2"><span class="tw-hl"><span class="w" style="--w:1">privados</span></span></span>'),
    ('<small class="heading-aside w" style="--w:5">totalmente equipados e no coração de</small> <span class="w" style="--w:6">Lisboa.</span>',
     '<small class="heading-aside w" style="--w:2">no coração de</small> <span class="w" style="--w:3">Lisboa.</span>'),
    ('>Entre, sinta-se em casa e comece logo a trabalhar. Desfrute da privacidade de um escritório próprio, com a flexibilidade de um coworking e uma comunidade que aproxima pessoas e ideias.<',
     '>Entre e comece logo a trabalhar, com a flexibilidade de um coworking e uma comunidade à sua volta.<'),
    ('<small class="heading-aside">O seu</small> escritório, <small class="heading-aside">totalmente</small> equipado</h3>', 'O seu escritório</h3>'),
    ('<small class="heading-aside">Mais do que um</small> escritório</h3>', 'Além do escritório</h3>'),
    ('<small class="heading-aside">Faça parte de uma</small> comunidade</h3>', 'Comunidade</h3>'),
    ('<small class="heading-aside">Uma</small> localização <small class="heading-aside">que facilita o</small> dia a dia</h3>', 'Localização</h3>'),
    ('Tudo incluído · Pronto a utilizar · Sem complicações', 'Tudo incluído · Pronto a utilizar'),
    ('>Tudo o que precisa para trabalhar, crescer e sentir-se em casa.<', '>Tudo o que precisa para trabalhar e crescer.<'),
    ('>Esqueça as preocupações com a instalação e gestão de um escritório. Os nossos espaços privados estão equipados com tudo o que precisa para começar a trabalhar desde o primeiro dia. Concentre-se no seu negócio — nós tratamos do espaço.<',
     '>O essencial já está pronto, para que se concentre no seu negócio.<'),
    ('Layout personalizável — adapte a organização do espaço às necessidades da sua equipa.', 'Layout adaptável à sua equipa.'),
    ('Cozinha partilhada totalmente equipada, com café, chá, fruta e outros produtos de cortesia.', 'Cozinha partilhada com café, chá e fruta de cortesia.'),
    ('>Acesso às áreas comuns de coworking.<', '>Áreas comuns de coworking.<'),
    ('>Utilização de salas de reunião e cabines telefónicas.<', '>Salas de reunião e cabines telefónicas.<'),
    ('>Créditos para utilização da impressora e do scanner.<', '>Créditos de impressão e digitalização.<'),
    ('Serviços de escritório virtual, incluindo morada profissional para sede e gestão de correspondência.', 'Morada para sede e gestão de correspondência.'),
    ('Convites para workshops, eventos e encontros da comunidade.', 'Workshops, eventos e encontros da comunidade.'),
    ('Oportunidade de criar ligações com uma rede internacional de empreendedores, profissionais de tecnologia, artistas e criativos.', 'Uma rede internacional de empreendedores e criativos.'),
    ('Vantagens e descontos exclusivos junto dos nossos parceiros locais, incluindo restaurantes.', 'Vantagens e descontos em parceiros locais.'),
    ('Localização central em Lisboa, a apenas 5 minutos a pé da estação de metro do Rato.', 'A 5 minutos a pé do metro do Rato.'),
    ('Próximo de cafés, restaurantes, do Mercado de Campo de Ourique e do Jardim da Estrela.', 'Perto de cafés, do Mercado de Campo de Ourique e do Jardim da Estrela.'),
    ('>Várias opções de estacionamento nas imediações.<', '>Estacionamento nas imediações.<'),
    ('Encontre o espaço ideal · Diferentes dimensões · Preços competitivos', 'Encontre o espaço ideal · Diferentes dimensões'),
    ('>Um escritório privado e confortável, ideal para uma pequena equipa.<', '>Para uma pequena equipa.<'),
    ('>Mais espaço para a sua equipa trabalhar e colaborar no dia a dia.<', '>Mais espaço para trabalhar em conjunto.<'),
    ('>Um espaço amplo e versátil, ideal para equipas maiores.<', '>Para equipas maiores.<'),
    ('>Um espaço combinado para equipas que precisam de mais espaço para trabalhar e crescer em conjunto.<', '>Espaço para crescerem juntos.<'),
    ('Lisboa central · Fácil acesso · Vida de bairro', 'Lisboa central · Fácil acesso'),
    ('>Situado num dos bairros mais acolhedores de Lisboa, o Resvés oferece à sua equipa a conveniência de uma localização central, sem perder o charme e a tranquilidade de um verdadeiro bairro lisboeta.<',
     '>Um dos bairros mais acolhedores de Lisboa: central e com charme de bairro.<'),
    ('>Tudo o que precisa está a poucos minutos de distância: cafés, restaurantes, espaços verdes e serviços essenciais para o dia a dia.<',
     '>Cafés, restaurantes e espaços verdes a poucos minutos.<'),
    ('>A poucos passos de cafés e restaurantes locais.<', '>A poucos passos de cafés e restaurantes.<'),
    ('Mais do que um escritório · Um espaço para criar ligações', 'Mais do que um escritório'),
    ('<p>Desfrute da privacidade e tranquilidade do seu próprio escritório, sem perder a ligação a tudo o que acontece à sua volta.</p>',
     '<p>O seu próprio escritório, com uma comunidade internacional à sua volta.</p>'),
    ('<p>No Resvés, encontra muito mais do que um local de trabalho. Faz parte de uma comunidade internacional de pessoas que partilham ideias, experiências e oportunidades.</p>',
     ''),
    ('Tem dúvidas antes de escolher o seu novo escritório? <mark class="mk">Estamos aqui para ajudar.</mark>', 'Respostas rápidas antes de <mark class="mk">escolher</mark>.'),
    ('Disponibilizamos escritórios privados com áreas entre 17 m² e 70 m², adequados a equipas de diferentes dimensões e necessidades.', 'Entre 17 m² e 70 m², para equipas de diferentes dimensões.'),
    ('Os nossos escritórios são mobilados e incluem internet de alta velocidade, <span class="tbc" title="To confirm with the client: water, electricity and daily cleaning">água, eletricidade, limpeza diária</span> e acesso ao edifício 24 horas por dia, 7 dias por semana. Beneficia ainda do acesso às áreas comuns, salas de reunião, cabines telefónicas e à comunidade Resvés.',
     'Mobiliário, internet de alta velocidade, <span class="tbc" title="To confirm with the client: water, electricity and daily cleaning">água, eletricidade, limpeza diária</span> e acesso 24/7, além de áreas comuns, salas de reunião e cabines telefónicas.'),
    ('A sua equipa tem acesso ao edifício 24 horas por dia, 7 dias por semana, para que possa trabalhar com total flexibilidade, sempre que precisar.', 'A sua equipa tem acesso ao edifício 24 horas por dia, 7 dias por semana.'),
    ('A disponibilidade depende do escritório pretendido. Entre em contacto connosco e teremos todo o gosto em apresentar-lhe as opções disponíveis e as respetivas datas de entrada.',
     'Depende do escritório. Contacte-nos e indicamos o que está disponível.'),
    ('Claro! Teremos todo o gosto em recebê-lo, apresentar-lhe os nossos espaços e ajudar a encontrar a solução ideal para a sua equipa.', 'Claro! Teremos todo o gosto em mostrar-lhe o espaço.'),
    ('quote-bar__price">Desde <b>1.100 €</b> / escritório / mês + IVA<', 'quote-bar__price">Desde <b>1.100 €</b> / mês + IVA<'),
    ('>Conte-nos um pouco sobre a sua equipa e aquilo que procura. Entraremos em contacto consigo para apresentar as melhores opções disponíveis e uma proposta ajustada às suas necessidades.<',
     '>Fale-nos da sua equipa. Respondemos com as melhores opções e uma proposta à medida.<'),
    # v250
    ('>Escritório mobilado e pronto a utilizar.<', '>Mobilado, pronto a usar.<'),
    ('>Layout adaptável à sua equipa.<', '>Layout flexível.<'),
    ('>Água e eletricidade incluídas.<', '>Água e eletricidade.<'),
    ('>Acesso ao edifício 24 horas por dia, 7 dias por semana.<', '>Acesso 24/7.<'),
    ('>Cozinha partilhada com café, chá e fruta de cortesia.<', '>Cozinha com café, chá e fruta.<'),
    ('>Áreas comuns de coworking.<', '>Áreas de coworking.<'),
    ('>Apoio da nossa equipa no dia a dia.<', '>Apoio no local.<'),
    ('>Morada para sede e gestão de correspondência.<', '>Morada e correspondência.<'),
    ('>Workshops, eventos e encontros da comunidade.<', '>Workshops e eventos.<'),
    ('>Uma rede internacional de empreendedores e criativos.<', '>Uma rede internacional.<'),
    ('>Vantagens e descontos em parceiros locais.<', '>Vantagens em parceiros locais.<'),
    ('>A 5 minutos a pé do metro do Rato.<', '>A 5 min do metro do Rato.<'),
    ('>Perto de cafés, do Mercado de Campo de Ourique e do Jardim da Estrela.<', '>Perto do Mercado e do Jardim da Estrela.<'),
]


# the "Find your office" call at the end of What's included: the offices section follows right after it
DROP_RE = [r'\s*<a class="btn btn--primary wi__next"[^>]*data-acf="included_cta"[^>]*>.*?</a>',
           r'\s*<p class="po2__text"[^>]*data-acf="offices_text"[^>]*>.*?</p>']   # v237: the offices head keeps one line


# v241 hero: one call, centred — "Book a visit" (client copy) as the primary; "Get your quote" stays in the header and
# the phone quote bar
REGEX = [(r'(<div class="uh__actions">)\s*<a class="btn btn--primary" href="#quote">.*?</a>\s*', r'\1\n                '),
         (r'(<div class="uh__actions">\s*<a class="btn) btn--on-dark(" href="[^"]*" data-open-dialog="visit")', r'\1 btn--primary\2'),
         (r'\s*<p class="uh__price" data-acf="hero_price">.*?</p>', '')]   # v244: the price is shown in the next section


def apply(html, dest):
    lang = PAGES.get(dest)
    if not SHORT or not lang:
        return html
    for d in DROP:
        html = html.replace('\n' + d, '').replace(d, '')
    import re
    for pat in DROP_RE:
        html, n = re.subn(pat, '', html, count=1, flags=re.S)
        if not n:
            raise SystemExit(f'short_copy: drop pattern not found on {dest}')
    for pat, rep in REGEX:
        html, n = re.subn(pat, rep, html, count=1, flags=re.S)
        if not n:
            raise SystemExit(f'short_copy: hero pattern not found on {dest}: {pat[:50]}')
    for old, new in (EN if lang == 'en' else PT):
        if old not in html:
            raise SystemExit(f'short_copy: not found on {dest}: {old[:70]}')
        html = html.replace(old, new)
    return html
