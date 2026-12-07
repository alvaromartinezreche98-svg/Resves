"""Builds the homepage (pages/home.html EN, pages/pt/home.html PT) on the offices landing's system.

Shell (head, preloader, icon sprite, header, hero film, footer, visit dialog) is taken from the
offices page of the same language, so both languages share one chrome and one stylesheet.
Copy: resvescowork.pt homepage, word for word (EN and PT, PT keeps the site's "tu"), with the facts
the client corrected in the questionnaires (prices, team size, event capacity). Old member quotes
are replaced by the three Google reviews (client answer Q29); client logos stay off (Q29).
usage: python3 tools/make_pt.py && python3 tools/make_home.py
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ROOT / 'pages'
PORTAL = 'https://portal.resvescowork.pt/home?&amp;v=latest'
ARROW = '<svg class="btn__icon btn__icon--arrow" aria-hidden="true"><use href="#i-arrow"/></svg>'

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
 'pt': {'table-chair': 'Em todas as secretárias dedicadas. Traga o seu monitor ou alugue um connosco.',
        'meeting-room': 'Para membros e, à hora, para quem não é membro (20€ / hora).',
        'coffee': 'Café e chá numa cozinha totalmente equipada.',
        'lounge': 'Zonas de lounge e uma esplanada exterior.',
        'art-culture': 'Peças de arte originais e pequenos detalhes em cada canto.',
        'location': 'Numa rua calma, a 5 minutos do Largo do Rato e do Jardim da Estrela.',
        'hours': 'A qualquer hora com secretária dedicada ou escritório privado. Hot desk: segunda a sexta, 9h–18h.',
        'staff': 'No local de segunda a sexta, das 9h00 às 18h00.',
        'community': 'Atividades que aproximam as pessoas.'},
}

C = {
 'en': dict(
  lang='en', up='', home='/', other='/pt/', plans_page='/membership/', features_page='/the-space/', about_page='/about/', offices='/private-offices/', contact='/contact/',
  title='Coworking Space in Lisbon, Campo de Ourique | Resvés Cowork',
  desc='A locally-owned coworking space in Campo de Ourique, a 5-minute walk from Rato. Hot desks, dedicated desks and private offices for teams. Book a visit.',
  og_title='Your best coworking space in Lisbon | Resvés Cowork', og_alt='Resvés Cowork, coworking space in Campo de Ourique, Lisbon',
  nav=[('/private-offices/', 'Private offices'), ('/membership/', 'Memberships'), ('/the-space/', 'The space'), ('/about/', 'About')],   # v578: the header as in PROPOSED_SITEMAP §2
  foot_nav=[('/', 'Home'), ('/private-offices/', 'Private offices'), ('/membership/', 'Memberships'), ('/the-space/', 'The space'), ('/about/', 'About and community'), ('/contact/', 'Contact')],
  more_about='More about us', all_plans='Compare all plans', all_features='All features',
  nav_label='Main', cta='Book a visit',
  kicker='Coworking · Campo de Ourique, Lisbon',
  h1_a='Coworking', h1_b='<small class="heading-aside">in</small> <span class="uh__hl">Lisbon</span>',   # v534: shorter hero title (on request)
  sub='Work independently,<br><mark class="uh__mark">not alone.</mark>',
  hero_sub='Desks and offices in Campo de Ourique.<br>Five minutes from Rato.',
  facts=['<b>4.9</b> on Google', 'Opened <b>2019</b>', '<b>84</b> desks', '<b>5 min</b> from Rato'],
  hero_b2='Memberships',   # v540: one word (on request)
  hd_title='For those <small class="heading-aside">who value</small> collaboration, authenticity <small class="heading-aside">and</small> <span class="tw-hl">creativity.</span>',
  intro_words=['Resvés', 'is', 'a', 'locally-owned', 'coworking space', 'for those who value collaboration, authenticity', 'and creativity.'],
  intro_short=('Locally-owned', 'coworking', 'in', 'Lisbon.'), intro_sub='For those who value collaboration, authenticity and creativity.',
  intro_text='We are centrally located on a quiet street of Campo de Ourique, just a 5-minute walk from the buzzing Rato, the beautiful Estrela Park and various great restaurants.',
  intro_caption='About Resvés',
  hd_alts={'meeting-room': 'Meeting room with a long table and chairs, where workshops and gatherings take place', 'private-office-wood-door': 'Private office with a wooden door, a shared worktable and black task chairs'},
  intro_b2='Private offices',
  about_label='About', about_title='About',
  ab_eyebrow='The concept · About Resvés',
  ab_statement='Natural light, <small class="heading-aside">thoughtful</small> details <small class="heading-aside">&amp; a</small> <span class="tw-hl">community.</span>',
  ab_scroll='Scroll',
  ab_steps=('Natural light', 'Details', 'Community'),
  ab_p1_title='Natural light <small class="heading-aside">&amp;</small> <span class="tw-hl">quirky artwork</span>',
  ab_title='Small details <small class="heading-aside">in</small> <span class="tw-hl">every corner.</span>',
  about=[
   'The space is designed with a simplistic design that celebrates the natural light and quirky artwork, where each corner is filled with small details to promote productivity and a sense of community.',
   'The desks can be rented individually or as a group for companies, making it the ideal workspace for creative startups and professionals. Additionally, the four private offices are perfect for teams looking for privacy and a central location for their base in Lisbon.',
   'Our members have access to phone booths, various lounge areas, an outdoor terrace and a fully-equipped kitchen with free coffee, tea, and fresh fruits.'],
  about_alts=['White wall with hanging plants and small framed prints above a desk', 'Lounge by the street window in Campo de Ourique, with plants, a grey sofa and yellow cushions', 'Kitchen corner with a coffee station, yellow chairs and a wall of postcards'],
  about_link='See the features', fruit_tbc='To confirm with the client: answer B says coffee and tea only',
  mb_label='Memberships', mb_title='Coworking <small class="heading-aside">is all about</small><br><span class="tw-hl">flexibility.</span>',
  mb_lead='Choose a membership that <mark class="mk">best fits your needs</mark> and if you don’t find what you’re looking for, contact us.',
  mb_lead_short='Pick the membership that fits you. Looking for something else? Contact us.',
  mb_short=[dict(line='For individuals who need a flexible desk.', text='Shared desks, lounge areas and phone booths.', note='Mon–Fri, 9h–18h, except holidays'),
            dict(line='Your own desk, for stability &amp; community.', text='Ergonomic chair included. Bring a monitor or rent one.', note='24/7 access'),
            dict(line='For teams working on a project together.', text='Tailored space for remote or hybrid teams.', note='For a few days or weeks'),
            dict(line='Fewer distractions, more collaboration.', text='Furnished offices with the meeting room, phone booths, events and coffee &amp; tea.', note='24/7 access · Up to 20 people')],
  vat='(Prices do not include taxes)',
  plans=[
   dict(name='Hot Desk', line='Ideal for individuals who need a flexible desk.', text='Access to the shared hot desks, lounge areas and phone booths.',
        note='Monday – Friday 9h–18h<br>(except on national holidays)', from_='Day Pass', price='25€', per='/ day',
        rows=[('Day Pass', '25€'), ('4-Day Pass', '88€'), ('8-Day Pass', '150€'), ('Monthly Hot Desk', '205€')], cta=('Book Now', PORTAL, 'ext')),
   dict(name='Dedicated Desk', line='Perfect for individuals ready for stability &amp; community.', text='A premium desk with an ergonomic chair to make it your own! Bring your monitor or rent one from us.',
        note='24/7 access', from_='From', price='255€', per='/ month', rows=[('Cosy Dedicated Desk', '255€'), ('Sunny Dedicated Desk', '295€')], cta=('Book a visit', '#visit', 'visit')),
   dict(name='Team Spaces', line='Ideal for a team collaborating on a project together.', text='Tailored solutions for remote or hybrid teams looking to spend a few days or weeks in sunny Lisbon.',
        note='Your team will enjoy the comfort and amenities ideal for collaboration &amp; productivity.', from_='', price='Upon request', per='', rows=[], cta=('Contact Us', '#contact', 'anchor')),
   dict(name='Private Offices', line='Fewer distractions, more collaboration.', text='Bring your team together in a private space where your ideas will become real and your business goals will be achieved. All private hubs are equipped with ergonomic chairs, premium worktables, access to a meeting room, phone booths, community events, coffee &amp; tea, and more.',
        note='24/7 access · Up to 20 people.', from_='From', price='1,100€', per='/ month', rows=[], cta=('Request Proposal', '/private-offices/', 'page'), featured=True),
  ],
  other_label='Other Solutions', other_title='Elegant solutions <small class="heading-aside">to support your</small> business <small class="heading-aside">and</small> <span class="tw-hl">personal growth.</span>',
  others=[
   dict(name='Virtual Office', text='Receive your mail &amp; packages, and have your company registered at our desirable address.', price='540€', per='/ year', note='One time payment (valid for 12 months)', cta=('Contact Us', '#contact')),
   dict(name='Workshops &amp; Events', text='Host your workshop with Resvés. The space comes equipped with a whiteboard, coffee, water, wifi and a projector.', price='Upon request', per='', note='Up to 20 people.', cta=('Contact Us', '#contact')),
  ],
  ft_label='Features', ft_title='Everything <small class="heading-aside">you</small> <span class="tw-hl">need.</span>',
  features=[('location', 'Central Location'), ('hours', '24/7 Access'), ('meeting-room', 'Meeting Room &amp; Phone Booths'), ('community', 'Community'), ('pet', 'Pet-friendly'),
            ('table-chair', 'Ergonomic Chair &amp; Premium Table'), ('coffee', 'Coffee &amp; Tea'), ('lounge', 'Lounge Areas'), ('staff', 'Happy Staff'), ('print', 'Printer &amp; Mail Services'),
            ('internet', 'High Speed Internet'), ('locker', 'Locker'), ('wellbeing', 'Wellbeing Programme'), ('art-culture', 'Art &amp; Local Culture'), ('cleaning', 'Cleaning &amp; Disinfection')],
  cm_label='Community', cm_title_a='Work', cm_title_b='independently,', cm_title_c='<small class="heading-aside">not</small> <span class="tw-hl">alone.</span>',
  cm_quote='“It’s all about the people”',
  cm_title_home=('Our', 'members,', '<small class="heading-aside">in their</small> <span class="tw-hl">words</span>'),
  cx_label='Community', cx_title='Work <small class="heading-aside">independently.</small> <span class="tw-hl">Not alone.</span>',
  cx_alt='Members at the long shared desks of Resvés, under the yellow ducts and the wall of hanging plants',
  lg_label='Clients &amp; partners · As seen on', lg_title='In good <span class="tw-hl">company</span>',
  values_label='Our Values',
  values=['Our purpose is to create a space in which our people feel embraced and safe, giving them the foundation to produce, create, inspire and grow.',
          'We do this by designing a clean but warm environment, by curating activities that bring people together in meaningful ways, and by simply being good and doing good. We often hear from our members that the energy here feels special. We say it’s because of the people.',
          'If you value collaboration, respect, honesty, creativity, growth, and a good laugh — you will be welcomed here!'],
  ct_label='Contact Us', ct_title='Get <small class="heading-aside">in</small> <span class="tw-hl">touch</span>',
  ct_lead='Come by for <mark class="mk">a coffee</mark> and we’ll show you around.<br>Visits Monday to Friday, 10:00–17:00.',
  ct_addr='Rua Saraiva de Carvalho, 1C<br>Campo de Ourique, Lisbon', ct_hours='Team on site Monday to Friday, 9:00–18:00',
  map_lms=(('rato', 'metro', 'M', 'Rato', 'Rato metro', '5 min walk'), ('market', 'place', '', 'Campo de Ourique Market', 'Campo de Ourique Market', '~12 min walk'), ('estrela', 'park', '', 'Jardim da Estrela', 'Jardim da Estrela', '5 min walk')),
  map_open='Open in Google Maps', ct_find='Find us here', map_market='Campo de Ourique Market', map_walk='5 min walk', osm='© OpenStreetMap contributors',
  map_aria='Open in Google Maps: Rua Saraiva de Carvalho, 1C, Campo de Ourique, Lisbon',
  ft_cta_title='Your <small class="heading-aside">next</small> <span class="tw-hl">chapter</span> <small class="heading-aside">starts</small> here.',
  ft_tag='Work <small class="heading-aside">independently,</small> <span class="tw-hl">not alone.</span>',
  ft_b1='Request a quote', ft_b2='Book a visit', ft_wa='WhatsApp',
 ),
 'pt': dict(
  lang='pt-PT', up='../', home='/pt/', other='/', plans_page='/pt/planos/', features_page='/pt/o-espaco/', about_page='/pt/sobre-nos/', offices='/pt/escritorios-privados/', contact='/pt/contacto/',
  title='Coworking em Lisboa, Campo de Ourique | Resvés Cowork',
  desc='Espaço de coworking local em Campo de Ourique, a 5 minutos do Largo do Rato. Hot desks, secretárias dedicadas e escritórios privados. Marque uma visita.',
  og_title='O seu espaço de coworking em Lisboa | Resvés Cowork', og_alt='Resvés Cowork, espaço de coworking em Campo de Ourique, Lisboa',
  nav=[('/pt/escritorios-privados/', 'Escritórios privados'), ('/pt/planos/', 'Planos'), ('/pt/o-espaco/', 'O espaço'), ('/pt/sobre-nos/', 'Sobre nós')],   # v578
  foot_nav=[('/pt/', 'Início'), ('/pt/escritorios-privados/', 'Escritórios privados'), ('/pt/planos/', 'Planos'), ('/pt/o-espaco/', 'O espaço'), ('/pt/sobre-nos/', 'Sobre nós'), ('/pt/contacto/', 'Contacto')],
  more_about='Mais sobre nós', all_plans='Comparar todos os planos', all_features='Todas as características',
  nav_label='Principal', cta='Marque uma visita',
  kicker='Coworking · Campo de Ourique, Lisboa',
  h1_a='Coworking', h1_b='<small class="heading-aside">em</small> <span class="uh__hl">Lisboa</span>',   # v534
  sub='Trabalho independente,<br><mark class="uh__mark">não sozinho.</mark>',
  hero_sub='Secretárias e escritórios em Campo de Ourique.<br>A cinco minutos do Rato.',
  facts=['<b>4,9</b> no Google', 'Abertura <b>2019</b>', '<b>84</b> lugares', '<b>5 min</b> do Rato'],
  hero_b2='Memberships',
  hd_title='Pensado <small class="heading-aside">para quem valoriza a</small> colaboração, autenticidade <small class="heading-aside">e</small> <span class="tw-hl">criatividade.</span>',
  intro_words=['O Resvés', 'é', 'um', 'espaço de coworking', 'fundado e gerido localmente,', 'pensado para quem valoriza a colaboração, autenticidade', 'e criatividade.'],
  intro_short=('Coworking', 'local', 'em', 'Lisboa.'), intro_sub='Para quem valoriza a colaboração, a autenticidade e a criatividade.',
  intro_text='Encontramo-nos no centro de Lisboa, numa zona calma em Campo de Ourique, apenas a 5 minutos do Largo do Rato, do belíssimo Jardim da Estrela e de diversos locais de interesse.',
  intro_caption='Sobre o Resvés',
  hd_alts={'meeting-room': 'Sala de reunião com mesa comprida e cadeiras, onde decorrem workshops e encontros', 'private-office-wood-door': 'Escritório privado com porta de madeira, mesa de trabalho partilhada e cadeiras pretas'},
  intro_b2='Escritórios privados',
  about_label='Sobre nós', about_title='Sobre nós',
  ab_eyebrow='O conceito · Sobre o Resvés',
  ab_statement='Luz natural, <small class="heading-aside">pequenos</small> detalhes <small class="heading-aside">e uma</small> <span class="tw-hl">comunidade.</span>',
  ab_scroll='Deslize',
  ab_steps=('Luz natural', 'Detalhes', 'Comunidade'),
  ab_p1_title='Luz natural <small class="heading-aside">e</small> <span class="tw-hl">arte original</span>',
  ab_title='Pequenos detalhes <small class="heading-aside">em</small> <span class="tw-hl">cada canto.</span>',
  about=[
   'Com um design simples que salienta a luz natural de Lisboa, com tons de amarelo e a presença de peças de arte originais, cada canto do espaço do nosso coworking está preenchido com pequenos detalhes que incentivam a produtividade e realçam o sentido de partilha e comunidade.',
   'As nossas desks podem ser alugadas tanto de forma individual, como em grupo para empresas, proporcionando assim um espaço de trabalho ideal e flexível para profissionais e startups. Para além disso, os nossos quatro escritórios privados são perfeitos para equipas que procuram privacidade e uma base para desenvolverem o seu trabalho no centro de Lisboa.',
   'Os nossos membros têm acesso a phone booths, zonas de lounge, uma zona exterior de esplanada e uma cozinha totalmente equipada com oferta de café, chá e fruta.'],
  about_alts=['Parede branca com plantas suspensas e pequenos quadros por cima de uma secretária', 'Sala de estar junto à montra, em Campo de Ourique, com plantas, sofá cinzento e almofadas amarelas', 'Canto da cozinha com estação de café, cadeiras amarelas e uma parede de postais'],
  about_link='Ver características', fruit_tbc='To confirm with the client: answer B says coffee and tea only',
  mb_label='Memberships', mb_title='Coworking <small class="heading-aside">é</small><br><span class="tw-hl">flexibilidade</span> <small class="heading-aside">acima de tudo.</small>',
  mb_lead='Escolha uma membership que <mark class="mk">se adeque a si</mark> e, se não encontrar o que procura, fale connosco.',
  mb_lead_short='Escolha a membership que mais lhe convém. Procura outra coisa? Fale connosco.',
  mb_short=[dict(line='Para quem precisa de uma desk flexível.', text='Mesas partilhadas, zonas de lounge e phone booths.', note='Seg–Sex, 9h–18h, exceto feriados'),
            dict(line='Uma desk só sua, com estabilidade e comunidade.', text='Inclui cadeira ergonómica. Traga o seu monitor ou alugue um.', note='Acesso 24/7'),
            dict(line='Para equipas a trabalhar num projeto em conjunto.', text='Espaço à medida para equipas remotas ou híbridas.', note='Por alguns dias ou semanas'),
            dict(line='Menos distrações, mais colaboração.', text='Escritórios mobilados, com sala de reuniões, phone booths, eventos e café &amp; chá.', note='Acesso 24/7 · Até 20 pessoas')],
  vat='(Os preços não incluem IVA)',
  plans=[
   dict(name='Hot Desk', line='Ideal para profissionais individuais que precisam de uma desk flexível.', text='Acesso a uma mesa partilhada, assim como às nossas zonas de lounge e phone booths.',
        note='Segunda a sexta, das 9h às 18h<br>(exceto em feriados nacionais)', from_='Passe Diário', price='25€', per='/ dia',
        rows=[('Passe Diário', '25€'), ('Passe 4 Dias', '88€'), ('Passe 8 Dias', '150€'), ('Hot Desk Mensal', '205€')], cta=('Reserve Aqui', PORTAL, 'ext')),
   dict(name='Dedicated Desk', line='Perfeita para profissionais individuais que procuram ter estabilidade e comunidade.', text='Uma desk exclusiva, com cadeira ergonómica onde pode criar o seu setup pessoal! Traga o seu monitor ou alugue um connosco.',
        note='Acesso 24/7', from_='Desde', price='255€', per='/ mês', rows=[('Secretária Dedicada Cosy', '255€'), ('Secretária Dedicada Sunny', '295€')], cta=('Marque uma visita', '#visit', 'visit')),
   dict(name='Team Spaces', line='Ideal para equipas que estejam a trabalhar em projetos em conjunto.', text='Soluções personalizadas para equipas a trabalhar remotamente ou em sistema híbrido. Ideal para quem procura passar alguns dias ou semanas em Lisboa.',
        note='A sua equipa vai usufruir do conforto e das comodidades ideais para a colaboração e a produtividade.', from_='', price='Sob pedido', per='', rows=[], cta=('Contacte-nos', '#contact', 'anchor')),
   dict(name='Escritórios Privados', line='Menos distrações, mais colaboração.', text='Junte a sua equipa num espaço privado, onde as suas ideias se vão tornar realidade e os vossos objetivos serão alcançados. Todos os hubs privados estão equipados com cadeiras ergonómicas, mesas de trabalho premium e incluem acesso a sala de reuniões, phone booths, eventos da comunidade, café &amp; chá, e muito mais.',
        note='Acesso 24/7 · Até 20 pessoas.', from_='A partir de', price='1.100€', per='/ mês', rows=[], cta=('Pedir Proposta', '/pt/escritorios-privados/', 'page'), featured=True),
  ],
  other_label='Outras Soluções', other_title='Soluções personalizadas <small class="heading-aside">para apoiar o</small> seu crescimento <small class="heading-aside">e da</small> <span class="tw-hl">sua equipa.</span>',
  others=[
   dict(name='Escritório Virtual', text='Registe a sua empresa numa morada de prestígio no centro de Lisboa e receba o seu correio e encomendas.', price='540€', per='/ ano', note='Pagamento único (válido por 12 meses)', cta=('Contacte-nos', '#contact')),
   dict(name='Workshops &amp; Eventos', text='Se pretende organizar um workshop ou evento, o nosso Hall pode ser adaptado para vos receber. Disponibilizamos quadro branco, café, água, wifi e projetor.', price='Sob Pedido', per='', note='Até 20 pessoas.', cta=('Contacte-nos', '#contact')),
  ],
  ft_label='Características', ft_title='Tudo <small class="heading-aside">o que</small> <span class="tw-hl">precisa.</span>',
  features=[('location', 'Localização Central'), ('hours', 'Acesso 24/7'), ('meeting-room', 'Sala de Reuniões e Phone Booths'), ('community', 'Comunidade'), ('pet', 'Pet-friendly'),
            ('table-chair', 'Cadeiras Ergonómicas e Mesas Premium'), ('coffee', 'Café &amp; Chá'), ('lounge', 'Zonas Lounge'), ('staff', 'Staff Simpático'), ('print', 'Impressora e Serviços de Correio'),
            ('internet', 'Internet Rápida'), ('locker', 'Cacifos'), ('wellbeing', 'Programa de Bem-Estar'), ('art-culture', 'Arte e Cultura Local'), ('cleaning', 'Limpeza e Desinfeção')],
  cm_label='Comunidade', cm_title_a='Trabalho', cm_title_b='independente,', cm_title_c='<small class="heading-aside">não</small> <span class="tw-hl">sozinho.</span>',
  cm_quote='“É tudo sobre as pessoas”',
  cm_title_home=('Os nossos', 'membros,', '<small class="heading-aside">nas suas</small> <span class="tw-hl">palavras</span>'),
  cx_label='Comunidade', cx_title='Trabalho <small class="heading-aside">independente.</small> <span class="tw-hl">Não sozinho.</span>',
  cx_alt='Membros nas mesas partilhadas do Resvés, sob as condutas amarelas e a parede de plantas suspensas',
  lg_label='Clientes e parceiros · Na imprensa', lg_title='Em boa <span class="tw-hl">companhia</span>',
  values_label='Os Nossos Valores',
  values=['O nosso objetivo é criar um espaço onde as pessoas se sentem acolhidas, onde lhes é dada uma boa base para produzir, criar, inspirarem-se e crescerem.',
          'Proporcionamos isso ao criar um espaço de coworking clean e profissional, mas com ambiente acolhedor. Simultaneamente promovemos atividades que aproximam as pessoas, fomentando o convívio e criando relações próximas, que se refletem na energia que o espaço transmite. Ouvimos bastantes vezes dos nossos membros que a energia do espaço é especial. E nós respondemos sempre - é por causa das pessoas.',
          'Se para si colaboração, respeito, honestidade, criatividade, crescimento e uma boa gargalhada são coisas valiosas - será muito bem-vindo aqui!'],
  ct_label='Contacto', ct_title='Entre <small class="heading-aside">em</small> <span class="tw-hl">contacto</span>',
  ct_lead='Passe por cá para <mark class="mk">um café</mark> e mostramos-lhe o espaço.<br>Visitas de segunda a sexta, das 10h00 às 17h00.',
  ct_addr='Rua Saraiva de Carvalho, 1C<br>Campo de Ourique, Lisboa', ct_hours='Equipa no local de segunda a sexta, das 9h00 às 18h00',
  map_lms=(('rato', 'metro', 'M', 'Rato', 'Metro do Rato', '5 min a pé'), ('market', 'place', '', 'Mercado de Campo de Ourique', 'Mercado de Campo de Ourique', '~12 min a pé'), ('estrela', 'park', '', 'Jardim da Estrela', 'Jardim da Estrela', '5 min a pé')),
  map_open='Abrir no Google Maps', ct_find='Visite-nos', map_market='Mercado de Campo de Ourique', map_walk='5 min a pé', osm='© colaboradores do OpenStreetMap',
  map_aria='Abrir no Google Maps: Rua Saraiva de Carvalho, 1C, Campo de Ourique, Lisboa',
  ft_cta_title='O seu <small class="heading-aside">próximo</small> <span class="tw-hl">capítulo</span> <small class="heading-aside">começa</small> aqui.',
  ft_tag='Trabalho <small class="heading-aside">independente,</small> <span class="tw-hl">não sozinho.</span>',
  ft_b1='Peça uma proposta', ft_b2='Marque uma visita', ft_wa='WhatsApp',
 ),
}

LOGOS = [('creative-mornings', 'CreativeMornings', 360, 114), ('equitybee', 'EquityBee', 347, 74), ('hubble', 'Hubble', 360, 98), ('photoweb', 'Photoweb', 265, 72), ('studio-graphene', 'Studio Graphene', 360, 83), ('time-out', 'Time Out', 360, 137), ('vaimo', 'Vaimo', 360, 117), ('whisk-cafe', 'Whisk Cafe', 182, 160), ('beer-or-coffee', 'Beer or Coffee', 189, 160), ('coworker', 'Coworker', 360, 83), ('croissant', 'Croissant', 360, 74), ('espaco-de-arquitectura', 'Espaço de Arquitectura', 160, 160), ('made-of-lisboa', 'Made of Lisboa', 336, 160), ('mealpreppro', 'MealPrepPro', 360, 66), ('melon-optics', 'Melon Optics', 356, 106), ('moonpay', 'MoonPay', 360, 66), ('nit', 'NiT', 308, 160), ('sonder', 'Sonder', 160, 160), ('startup', 'Startup Guide', 250, 145), ('tedx', 'TEDx', 360, 105), ('todoist', 'Todoist', 360, 90), ('welink', 'Welink', 288, 117)]


def un_two_columns(hero):
    """v156/v162: the intro ('un') in two columns — title + line + calls in one copy block, no small photo + caption"""
    hero = re.sub(r'\s*<figure class="un__thumb".*?</figure>', '', hero, count=1, flags=re.S)
    hero = re.sub(r'\s*<a class="un__caption"[^>]*>[^<]*</a>', '', hero, count=1)
    h2 = re.search(r'<h2 id="intro-title".*?</h2>(?:\s*<p class="un__lead".*?</p>)?', hero, re.S).group(0)   # v501: with its line
    side = re.search(r'<div class="un__side.*?</div>\s*</div>', hero, re.S).group(0)
    return hero.replace(h2, '', 1).replace(side, '<div class="un__copy">\n        ' + h2 + '\n        ' + side + '\n        </div>', 1)


def partners_html(c, tone):
    """v162: the logos of the old site's "Clients & partners · As seen on" block (shown on request; which were members,
    partners or press is still Q29). Used on the homepage and on About."""
    # v215: an endless, slow marquee in two rows running opposite ways — each row's logos once (named), then the
    # same again for the seamless loop (aria-hidden, empty alts). Reduced motion: the named sets as a still grid.
    li = lambda k, n, w, h, alt: f'\n          <li><img src="/img/logos/{k}.webp" width="{w}" height="{h}" alt="{alt}" loading="lazy" decoding="async"></li>'
    def row(items, rev):
        real = ''.join(li(k, n, w, h, n) for k, n, w, h in items)
        echo = ''.join(li(k, n, w, h, '') for k, n, w, h in items)
        return f'''
    <div class="lgs__mq{' lgs__mq--rev' if rev else ''}">
      <div class="lgs__run">
        <ul class="lgs__set">{real}
        </ul>
        <ul class="lgs__set" aria-hidden="true">{echo}
        </ul>
      </div>
    </div>'''
    rows = row(LOGOS[0::2], False) + row(LOGOS[1::2], True)
    return f'''
  <section class="section lgs" id="partners" data-tone="{tone}" aria-labelledby="lgs-title">
    <div class="container">
      <header class="lgs__head"><p class="label">{c["lg_label"]}</p><h2 id="lgs-title" class="lgs__title">{c["lg_title"]}</h2></header>
    </div>
{rows}
  </section>'''


def section_between(s, start, end):
    i = s.index(start); j = s.index(end, i) + len(end); return i, j

def build(lang):
    c = C[lang]; up = c['up']
    src = (PAGES / ('private-offices.html' if lang == 'en' else 'pt/escritorios-privados.html')).read_text()
    head_end = src.index('<header class="lp-header"')
    head = src[:head_end]
    # ---------- head: title, description, canonical, hreflang, og, JSON-LD
    head = re.sub(r'<title>.*?</title>', f'<title>{c["title"]}</title>', head)
    head = re.sub(r'(<meta name="description" content=")[^"]*', r'\g<1>' + c['desc'], head)
    url = 'https://resvescowork.pt' + c['home']
    head = re.sub(r'<link rel="canonical"[^>]*>', f'<link rel="canonical" href="{url}">', head)
    head = re.sub(r'(<link rel="alternate" hreflang="en" href=")[^"]*', r'\g<1>https://resvescowork.pt/', head)
    head = re.sub(r'(<link rel="alternate" hreflang="pt-PT" href=")[^"]*', r'\g<1>https://resvescowork.pt/pt/', head)
    head = re.sub(r'(<link rel="alternate" hreflang="x-default" href=")[^"]*', r'\g<1>https://resvescowork.pt/', head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\g<1>' + c['og_title'], head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', r'\g<1>' + c['desc'], head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*', r'\g<1>' + url, head)
    head = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', r'\g<1>' + c['og_alt'], head)
    # keep the business JSON-LD (same business), drop the offices FAQ
    blocks = re.findall(r'<script type="application/ld\+json">.*?</script>\n?', head, re.S)
    for b in blocks:
        if '"FAQPage"' in b or '"BreadcrumbList"' in b: head = head.replace(b, '')
    site = {"@context": "https://schema.org", "@type": "WebSite", "name": "Resvés Cowork", "url": "https://resvescowork.pt/", "inLanguage": "en-GB" if lang == 'en' else 'pt-PT'}
    head = head.replace('</head>', '<script type="application/ld+json">\n' + json.dumps(site, ensure_ascii=False) + '\n</script>\n</head>') if '</head>' in head else head
    head = head.replace(f'href="{up}assets/landing.css', f'href="{up}assets/landing.css').replace(
        f'<link rel="stylesheet" href="{up}assets/landing.css', f'<link rel="stylesheet" href="{up}assets/home.css?v=1">\n<link rel="stylesheet" href="{up}assets/landing.css', 1)
    head = head.replace('<body class="lp has-quote-bar">', '<body class="lp hp">')
    # ---------- header
    hdr_i, hdr_j = section_between(src, '<header class="lp-header"', '</header>')
    hdr = src[hdr_i:hdr_j]
    nav = '\n'.join(f'        <li><a href="{h}">{t}</a></li>' for h, t in c['nav'])
    hdr = re.sub(r'<ul>.*?</ul>', '<ul>\n' + nav + '\n      </ul>', hdr, count=1, flags=re.S)
    hdr = re.sub(r'(<nav class="lp-nav" aria-label=")[^"]*', r'\g<1>' + c['nav_label'], hdr)
    en_cur = lang == 'en'
    hdr = re.sub(r'<nav class="lang"[^>]*>.*?</nav>', lambda m: (
        f'<nav class="lang" aria-label="{"Language" if en_cur else "Idioma"}"><a href="/" lang="en"{" aria-current=\"true\"" if en_cur else " hreflang=\"en\""}>EN</a>'
        f'<a href="/pt/" lang="pt-PT"{" aria-current=\"true\"" if not en_cur else " hreflang=\"pt-PT\""}>PT</a></nav>'), hdr, flags=re.S)
    hdr = re.sub(r'<a class="btn btn--primary btn--sm lp-header__cta"[^>]*>.*?</a>',
                 f'<a class="btn btn--primary btn--sm lp-header__cta" href="{c["contact"]}" data-open-dialog="visit" data-plan="coworking">{c["cta"]}</a>', hdr, flags=re.S)
    # ---------- hero (same film) with the homepage copy
    hero_i, hero_j = section_between(src, '<section class="sf-hero"', '</section>')
    hero = src[hero_i:hero_j]
    hero = re.sub(r'(<p class="uh__kicker[^>]*>)[^<]*', r'\g<1>' + c['kicker'], hero)
    hero = re.sub(r'<h1 id="hero-title".*?</h1>', (
        f'<h1 id="hero-title" class="uh__title"><span class="uh__l1 sf-hero__half sf-hero__half--a"><span class="ln"><span>{c["h1_a"]}</span></span></span> '
        f'<span class="uh__rule" aria-hidden="true"></span> <span class="uh__l2 sf-hero__half sf-hero__half--b"><span class="ln"><em>{c["h1_b"]}</em></span></span></h1>'), hero, flags=re.S)
    hero = re.sub(r'(<p class="uh__sub"[^>]*>).*?</p>', lambda m: m.group(1) + c['hero_sub'] + '</p>', hero, count=1, flags=re.S)   # v506: a two-line subline like the offices'
    # v123: the tagline sits under the centred headline (the offices hero keeps it in its bottom group)
    # v149: the hero speaks with its eyebrow and title only (the tagline lives in the footer's brand column)
    facts = ''.join(f'<li>{f}</li>' for f in c['facts'])
    hero = re.sub(r'\s*<p class="uh__price".*?</p>', '', hero, flags=re.S)
    hero = re.sub(r'(<div class="uh__actions">.*?</div>)', lambda m: m.group(1) + f'\n              <ul class="uh__facts">{facts}</ul>', hero, count=1, flags=re.S)   # v506: the spec's key facts, a quiet row under the calls
    hero = re.sub(r'<div class="uh__actions">.*?</div>', (
        f'<div class="uh__actions">\n                <a class="btn btn--primary" href="{c["contact"]}" data-open-dialog="visit" data-plan="coworking">{c["cta"]}{ARROW}</a>\n'
        f'                <a class="btn btn--on-dark" href="#memberships">{c["hero_b2"]}{ARROW}</a>\n              </div>'), hero, count=1, flags=re.S)
    # intro (02): the About statement in the staggered title, the location sentence lights up
    words = ''.join([])
    w = c['intro_words']
    # v501: a short three-line title like the offices' ("Private offices / in the heart of / Lisbon."), the rest of the
    #   About statement as the line under it
    a1, a2, a3, a4 = c['intro_short']
    t1 = f'<span class="w" style="--w:0">{a1}</span>'
    t2 = f'<span class="tw-hl"><span class="w" style="--w:1">{a2}</span></span>'
    t3 = f'<small class="heading-aside w" style="--w:2">{a3}</small> <span class="w" style="--w:3">{a4}</span>'
    hero = re.sub(r'<h2 id="intro-title".*?</h2>', f'<h2 id="intro-title" class="un__title hm" data-acf="intro_statement"><span class="un__t1">{t1}</span> <span class="un__t2">{t2}</span> <em class="un__t3">{t3}</em></h2>'
, hero, flags=re.S)
    hero = re.sub(r'(<div class="un__side[^"]*">)', lambda m: m.group(1) + f'\n          <p class="un__lead" data-acf="intro_sub">{c["intro_sub"]}</p>', hero, count=1)
    hero = re.sub(r'<a class="un__caption"[^>]*>[^<]*</a>', f'<a class="un__caption" href="#about">{c["intro_caption"]}</a>', hero)
    hero = re.sub(r'(<p class="un__text"[^>]*>)[^<]*', r'\g<1>' + c['intro_text'], hero)
    hero = re.sub(r'\s*<p class="lp-price">.*?</p>', '', hero, flags=re.S)
    hero = re.sub(r'<div class="actions" data-page-cta>.*?</div>', (   # v169: one call here — Book a visit is already in the header and the hero
        f'<div class="actions" data-page-cta>\n            <a class="btn btn--primary" href="{c["offices"]}">{c["intro_b2"]}{ARROW}</a>\n          </div>'), hero, count=1, flags=re.S)
    HOME_INTRO = 'offices'   # v154 (on request, for now): section 1 → 2 exactly like the offices page (pinned film flies into the arch, the 'un' intro); 'dome' brings back v116–v152
    if HOME_INTRO == 'dome':
        hero = hero.replace(' data-carry-src', '')
    # v116 (ref era-residence.com): the homepage keeps its film still (no flight into the arch — that is the
    # offices page's move); a cream dome — the brand's round-top arch — rises over it as the page scrolls.
    # The statement's first half runs along the dome's crest; the Resvés mark sits between "Campo de Ourique"
    # and "Lisbon"; a thin line leads down to the rest of the statement, the paragraph, the calls and two arched photos.
    w = c['intro_words']
    arc = ' '.join(w[:5])
    rest = c['hd_title']   # v139: the site's H2 type (key words large, linking words small)
    def pic(name, side):
        return (f'<figure class="hd__pic hd__pic--{side} hd-r"><img src="{up}img/{name}-1600.webp" srcset="{up}img/{name}-800.webp 800w, {up}img/{name}-1600.webp 1600w" '
                f'sizes="(min-width: 900px) 22vw, 70vw" width="1600" height="1067" alt="{c["hd_alts"][name]}" loading="lazy" decoding="async"></figure>')
    plans = ''.join(f'<li><a href="{c["offices"] if p is c["plans"][3] else c["plans_page"]}">{p["name"]}</a></li>' for p in c['plans'] if 'line' in p)
    dome = f"""
      <!-- 02 · The dome (v116, ref era-residence.com) -->
      <div class="sf-next hd" data-hd aria-labelledby="intro-title">
        <div class="hd__dome" aria-hidden="true"></div>
        <svg class="hd__arc" viewBox="0 0 1250 700" aria-hidden="true" focusable="false"><path class="hd__arcline" d="M 105.4 325 A 600 600 0 0 1 1144.6 325" fill="none"/></svg>
        <p class="hd__mark" aria-hidden="true"><span class="hd__lr hd__lr--1"><svg class="hd__logo" viewBox="0 0 490.9 410.6" focusable="false"><use href="#logo"/></svg></span><span class="hd__lr hd__lr--2"><svg class="hd__logo" viewBox="0 0 490.9 410.6" focusable="false"><use href="#logo"/></svg></span></p>
        <span class="hd__line" aria-hidden="true"></span>
        <!-- v119: an asymmetric editorial grid under the line — the wide arch on the left, the copy on the right -->
        <div class="hd__grid">
          {pic('meeting-room', 'l')}
          <div class="hd__body">
            <h2 id="intro-title" class="hd__title hd-r"><span class="visually-hidden">{arc} </span>{rest}</h2>
            <p class="hd__text hd-r">{c['intro_text']}</p>
            <ul class="hd__plans hd-r" aria-label="{c['mb_label']}">{plans}</ul>
            <div class="actions hd-r" data-page-cta>
              <a class="btn btn--primary" href="{c["contact"]}" data-open-dialog="visit" data-plan="coworking">{c["cta"]}{ARROW}</a>
              <a class="btn btn--outline" href="{c["offices"]}">{c["intro_b2"]}{ARROW}</a>
            </div>
            {pic('private-office-wood-door', 'r')}
          </div>
        </div>
      </div>
"""
    if HOME_INTRO == 'offices':   # v156: two columns — the copy (title, line, calls) centred on the left, the arch wider on the right; no photo + caption
        hero = un_two_columns(hero)
    if HOME_INTRO == 'dome':
        hero = re.sub(r'\n\s*<!-- 02 · Introduction.*?<div class="oc__next sf-next un".*?\n      </div>\n', '\n', hero, count=1, flags=re.S)
        # the dome goes after the stage (the film stays put behind it); the hero no longer pins
        hero = re.sub(r'(\n    </div>\n  </section>)', lambda m: '\n    </div>' + dome + '  </section>', hero, count=1)
        hero = hero.replace('<section class="sf-hero" data-tone="paper" data-sf-hero', '<section class="sf-hero sf-hero--dome" data-tone="paper" data-sf-hero data-hero-static', 1)
    # ---------- about (v122): a static editorial section — the arch left; label, heading, the three About
    # paragraphs (client copy) and the two links right, with a small photo card. The stair is archived in
    # docs/design-ideas/about-stair-v2.
    ab = c['about']
    third = ab[2]
    fruit = 'fresh fruits' if lang == 'en' else 'e fruta'
    third = third.replace(fruit, f'<span class="tbc" title="{c["fruit_tbc"]}">{fruit}</span>')
    def img(n, alt, sizes, eager=False):
        return (f'<img src="{up}img/{n}-1600.webp" srcset="{up}img/{n}-800.webp 800w, {up}img/{n}-1600.webp 1600w" sizes="{sizes}" '
                f'width="1600" height="1067" alt="{alt}" loading="lazy" decoding="async">')
    energy = c['values'][1][c['values'][1].index('We often' if lang == 'en' else 'Ouvimos'):]
    def panel(n, pic, alt, step, title, text, link):
        return f'''
        <article class="abs__panel abs__panel--story" aria-labelledby="abs-p{n}">
          <figure class="abs__pic">{img(pic, alt, '(min-width: 900px) 52vw, 92vw')}</figure>
          <div class="abs__cap">
            <p class="abs__step"><b>{n:02d}</b> {step}</p>
            <h3 id="abs-p{n}" class="abs__h">{title}</h3>
            <p class="abs__text">{text}</p>
            {link}
          </div>
        </article>'''
    panels = (panel(1, 'lounge-window-plants', c['about_alts'][1], c['ab_steps'][0], c['ab_p1_title'], ab[0], '')
              + panel(2, 'kitchen-coffee-corner', c['about_alts'][2], c['ab_steps'][1], c['ab_title'], third, f'<a class="link" href="{c["features_page"]}">{c["about_link"]}{ARROW}</a>')
              + panel(3, 'community-coworking', c['cx_alt'], c['ab_steps'][2], c['cm_quote'], energy, f'<a class="link" href="{c["about_page"]}">{c["more_about"]}{ARROW}</a>'))
    about = f'''
  <!-- ============================================ 03 · About (v151): one pinned horizontal track of four panels — the
       manifesto, then natural light, details, community. Phones / reduced motion: the panels stack. Earlier versions:
       docs/design-ideas/about-static-v3 (static), git 4d61bd8 (v128 track), 0059a51 (v131 rows + ivies) -->
  <section class="section abs" id="about" data-tone="linen" aria-labelledby="about-title" data-abs>
    <div class="abs__run" data-abs-run>
      <div class="abs__pin">
        <div class="abs__track" data-abs-track>
          <article class="abs__panel abs__panel--intro">
            <p class="label">{c['ab_eyebrow']}</p>
            <h2 id="about-title" class="abs__title">{c['ab_statement']}</h2>
            <p class="abs__lead">{ab[1]}</p>
          </article>{panels}
        </div>
        <div class="container abs__progress" aria-hidden="true">
          <span class="abs__count"><b data-abs-now>01</b> / 04</span>
          <span class="abs__line"><i data-abs-bar></i></span>
        </div>
      </div>
    </div>
  </section>'''
    # ---------- memberships
    def plan(p):
        rows = ''.join(f'<li><span>{a}</span><b>{b}</b></li>' for a, b in p['rows'])
        rows = f'<ul class="mb__rows">{rows}</ul>' if rows else ''
        name, href, kind = p['cta']
        attrs = {'ext': f'href="{href}" rel="noopener"', 'visit': f'href="{c["contact"]}" data-open-dialog="visit" data-plan="dedicated-desk"',
                 'anchor': f'href="{href}"', 'page': f'href="{href}"'}[kind]
        cls = 'btn btn--primary' if p.get('featured') else 'btn btn--outline'
        # v216: a hairline icon leads each card's practical note (hours / access / team / size)
        ic = '<svg class="mb__ic" aria-hidden="true"><use href="#' + ('wi-clock', 'wi-clock', 'wi-desk', 'wi-users')[min([q['name'] for q in c['plans']].index(p['name']), 3)] + '"/></svg>'
        price = f'<p class="mb__price">{"<span>" + p["from_"] + "</span> " if p["from_"] else ""}<b>{p["price"]}</b>{" <span>" + p["per"] + "</span>" if p["per"] else ""}</p>'
        return (f'\n        <article class="mb__card{" mb__card--featured" if p.get("featured") else ""}">'
                f'<h3 class="mb__name">{p["name"]}</h3><p class="mb__line">{p["line"]}</p><p class="mb__text">{p["text"]}</p>'
                f'{"<p class=\"mb__note\">" + ic + "<span>" + p["note"] + "</span></p>" if p["note"] else ""}{rows}'
                f'<div class="mb__foot">{price}<a class="{cls}" {attrs}>{name}{ARROW}</a></div></article>')   # v556: price and call on one row
    cards = ''.join(plan(dict(p, **c['mb_short'][i])) for i, p in enumerate(c['plans']))   # v504: the homepage cards in short copy
    # v566: a photo slot in the title, before the accent: a line that opens into a small frame; on the way to the next
    #   section (#connection) the same photo flies and grows into that section's picture (landing.js)
    OS_SLOT = ('<span class="os__slot" data-os-slot aria-hidden="true"><img src="/img/community-coworking-800.webp" width="800" height="533" alt="" '
               'decoding="async"></span>')   # v573: not lazy (it shows the moment the frame opens)
    # v559: one index instead of two cards — each service a row on a hairline (number, big name, price); the row in
    #   focus opens: its line, note and call, and the drawn object from the Features room (mailbox · table and talk)
    import fz_scene
    def orow(n, o, art):
        per = f' <span>{o["per"]}</span>' if o['per'] else ''
        return (f'''
        <li class="osl__row" style="--k:{n}">
          <div class="osl__top"><span class="osl__n">{n + 1:02d}</span><h3 class="osl__name">{o["name"]}</h3><p class="osl__price"><b>{o["price"]}</b>{per}</p></div>
          <div class="osl__more"><div class="osl__body">
            <div class="osl__copy"><p class="osl__text">{o["text"]}</p><p class="osl__note">{o["note"]}</p>
              <a class="btn btn--outline osl__go" href="{o["cta"][1]}">{o["cta"][0]}{ARROW}</a></div>
            <span class="osl__art" aria-hidden="true">{fz_scene.svg(art, 8)}</span>
          </div></div>
        </li>''')
    os_items = f'''
        <ol class="osl" data-osl>{orow(0, c["others"][0], "mail")}{orow(1, c["others"][1], "together")}
        </ol>'''
    others = ''.join(f'\n        <article class="mb__other"><h3 class="mb__name">{o["name"]}</h3><p class="mb__text">{o["text"]}</p>'
                     f'<p class="mb__note">{o["note"]}</p><p class="mb__price"><b>{o["price"]}</b>{" <span>" + o["per"] + "</span>" if o["per"] else ""}</p>'
                     f'<a class="link" href="{o["cta"][1]}">{o["cta"][0]}{ARROW}</a></article>' for o in c['others'])
    memberships = f'''
  <!-- ============================================ 04 · Memberships & Offices (homepage copy; prices as corrected by the client) -->
  <section class="section mb mb--home" id="memberships" data-tone="soft" aria-labelledby="mb-title">
    <div class="container">
      <header class="mb__head mb__head--split">
        <div class="mb__hmain"><p class="label">{c["mb_label"]}</p>
        <h2 id="mb-title" class="mb__title">{c["mb_title"]}</h2></div>
        <div class="mb__hside"><p class="mb__lead">{c["mb_lead_short"]}</p>
        <p class="mb__vat">{c["vat"]}</p>
        <a class="link" href="{c["plans_page"]}">{c["all_plans"]}{ARROW}</a></div>
      </header>
      <div class="mb__grid">{cards}
      </div>
    </div>
  </section>
  <!-- v557: the other solutions as the things they are — the virtual office a postcard (the real address, the price as
       its stamp, a postmark that lands), workshops & events a ticket (its stub carries the price and the call) -->
  <section class="section os" id="other-solutions" data-tone="linen" aria-labelledby="os-title" data-os>
    <div class="container">
      <header class="os__head"><p class="label">{c["other_label"]}</p>
        <h2 id="os-title" class="os__title">{re.sub(r'</?small[^>]*>', '', c["other_title"])}</h2></header>
      <div class="os__desk">{os_items}
      </div>
    </div>
  </section>'''
    # ---------- features
    def ficon(k):
        if k.startswith('#'): return f'<svg class="ft-ic" aria-hidden="true"><use href="{k}"/></svg>'
        return f'<img class="ft-ic" src="{up}img/icons/{k}.webp" width="64" height="64" alt="" loading="lazy" decoding="async">'
    HOME_FEATS = ('location', 'hours', 'meeting-room', 'coffee', 'lounge', 'art-culture')   # v542: pet-friendly only on Features (no line of its own)
    # v145: a bento — Central Location large (2×2), 24/7 Access and Art & Local Culture wide (2×1), the rest single;
    # the large and wide blocks carry the client's own line about the feature (FEAT_NOTE, shared with /features/)
    # v212: an asymmetric bento (landing.css v212 places each card by its key): three photo cards — the entrance
    # (Central Location, 2×2), the meeting room (tall) and the plant wall (Art & Local Culture, wide) — under a
    # deep-green wash; the rest are paper cards. Every card with a client line shows it.
    PHOTO = {'location': ('hero/hero-entrance.webp', None, 1280, 720),
             'meeting-room': ('meeting-room-1600.webp', 'meeting-room-800.webp', 1600, 1067),
             'art-culture': ('plant-wall-art-1600.webp', 'plant-wall-art-800.webp', 1600, 1067)}
    notes = FEAT_NOTE['en' if lang == 'en' else 'pt']
    def bento(k, t):
        note = f'<p class="bn__note">{notes[k]}</p>' if k in notes else ''
        pic, cls = '', 'bn--sm'
        if k in PHOTO:
            big, small, w, h = PHOTO[k]; cls = 'bn--photo'
            ss = f' srcset="{up}img/{small} 800w, {up}img/{big} 1600w" sizes="(min-width: 900px) 50vw, 100vw"' if small else ''
            pic = f'<span class="bn__bg" aria-hidden="true"><img src="{up}img/{big}"{ss} width="{w}" height="{h}" alt="" loading="lazy" decoding="async"></span>'
        # v221: the paper cards use the client's own icon family (img/icons, as on the offices page), shown plain
        line = '' if k in PHOTO else f'<span class="bn__mark" aria-hidden="true">{ficon(k)}</span>'
        return f'\n        <li class="bn {cls} bn--{k}">{pic}{line}<div class="bn__copy"><h3 class="bn__name">{t}</h3>{note}</div></li>'
    # v541: the features in one row, each with the offices' drawn icon (line over a coloured circle), name and line;
    #   the head centred (label, title, the link to all features)
    from features import ICONS
    FIC = {'location': 'wi-pin', 'hours': 'wi-clock', 'meeting-room': 'wi-meet', 'pet': 'wi-dog', 'coffee': 'wi-coffee', 'lounge': 'wi-sofa', 'art-culture': 'wi-frame'}
    def ficon_line(k):
        paths = ''.join(f'<path pathLength="1" style="--pj:{j}" d="{d}"/>' for j, d in enumerate(ICONS[FIC[k]]))
        return (f'<span class="fr__icon" aria-hidden="true"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5" '
                f'stroke-linecap="round" stroke-linejoin="round" focusable="false">{paths}</svg></span>')
    # v638: the home row has its own one-line notes (short, scannable); /features/ keeps FEAT_NOTE
    HOME_NOTE = {
      'en': {'location': '5 minutes from Rato metro and Estrela Park.',
             'hours': 'For desk and office members. Hot desks: Mon–Fri, 9h–18h.',
             'meeting-room': 'Included for members. Non-members: <span class="fr__nw">20€ + VAT / hour</span>.',
             'coffee': 'Free, in a fully-equipped kitchen.',
             'lounge': 'Indoor lounges and an outdoor terrace.',
             'art-culture': 'Original artwork in every corner.'},
      'pt': {'location': 'A 5 minutos do metro do Rato e do Jardim da Estrela.',
             'hours': 'Para secretárias dedicadas e escritórios. Hot desk: seg–sex, 9h–18h.',
             'meeting-room': 'Incluídos para membros. Restantes: <span class="fr__nw">20€ + IVA / hora</span>.',
             'coffee': 'Grátis, numa cozinha totalmente equipada.',
             'lounge': 'Zonas de lounge e uma esplanada exterior.',
             'art-culture': 'Arte original em cada canto.'}}['en' if lang == 'en' else 'pt']
    def frow(n, k, t):
        note = f'<p class="fr__note">{HOME_NOTE.get(k) or notes[k]}</p>' if (k in HOME_NOTE or k in notes) else ''
        return f'\n        <li class="fr fr--{k}" style="--k:{n}">{ficon_line(k)}<div class="fr__copy"><h3 class="fr__name">{t}</h3>{note}</div></li>'
    order = [(k, t) for k in HOME_FEATS for kk, t in c['features'] if kk == k]
    feats = ''.join(frow(n, k, t) for n, (k, t) in enumerate(order))
    features = f'''
  <!-- ============================================ 05 · Features (v541: one row, the offices' drawn icons) -->
  <section class="section ftr ftr--row" id="features" data-tone="sage" aria-labelledby="ftr-title">
    <div class="container">
      <header class="ftr__head ftr__head--c"><p class="label">{c["ft_label"]}</p><h2 id="ftr-title" class="ftr__title">{c["ft_title"]}</h2>
        <a class="link ftr__all" href="{c["features_page"]}">{c["all_features"]}{ARROW}</a></header>
      <ul class="ftr__row" data-fr>{feats}
      </ul>
    </div>
  </section>'''
    # ---------- community (reuse the offices section: reviews carousel), with the homepage copy
    cm_i, cm_j = section_between(src, '<section class="section tm', '</section>')
    cm = src[cm_i:cm_j]
    cm = re.sub(r'(<p class="label tm__in"[^>]*>)[^<]*', r'\g<1>' + c['cm_label'], cm)
    # v133: the offices' header + floating carousel, here on the cream (light cards) — no green band on the homepage
    cm = cm.replace(' tm--dark', ' tm--dark tm--light', 1).replace('id="community" data-tone="dark"', 'id="community" data-tone="sage"', 1).replace('id="community" data-tone="paper"', 'id="community" data-tone="sage"', 1)
    cm = re.sub(r'<h2 id="community-title".*?</h2>', (
        f'<h2 id="community-title" class="tm__title"><span class="sx__l1"><span>{c["cm_title_home"][0]} {c["cm_title_home"][1]}</span></span> '
        f'<span class="sx__l2"><span>{c["cm_title_home"][2]}</span></span></h2>'), cm, flags=re.S)
    energy = c['values'][1][c['values'][1].index('We often' if lang == 'en' else 'Ouvimos'):]   # the client's own line about the people
    vals = f'<p>{energy}</p>'
    # v567: one short line, as on the offices page (the quote and the link are gone; About carries them)
    short = ('Members tell us the energy here feels special. We say it’s the people.' if lang == 'en' else
             'Os membros dizem-nos que a energia do espaço é especial. Nós dizemos que são as pessoas.')
    cm = re.sub(r'(<div class="tm__intro[^>]*>).*?(</div>)', r'\g<1>' + f'<p>{short}</p>' + r'\g<2>', cm, count=1, flags=re.S)
    # ---------- contact: visit block + the drawn map
    # v135: the map as an interactive piece — landmark buttons (tip with the walk + a dashed route to Resvés),
    # a pulsing Resvés pin, and the address card as the one link to Google Maps. Positions = % of the 600×900
    # drawing (tools/make_map.py, OSM coordinates). Walks: Rato and Estrela 5 min (the client's copy); the market
    # ~12 min (≈820 m in a straight line on the OSM coordinates, so "3 min" would not be true).
    LM_POS = {'rato': (86.24, 34.97), 'market': (13.64, 55.11), 'estrela': (60.62, 62.97)}
    ROUTES = {'rato': 'M517.4 314.7 Q470 334 407.8 388.1', 'market': 'M81.8 496 Q250 468 407.8 388.1', 'estrela': 'M363.7 566.7 Q418 478 407.8 388.1'}
    lms = ''.join(
        f'\n            <button type="button" class="nm__lm nm__lm--{kind}" data-lm="{k}" style="left:{LM_POS[k][0]}%;top:{LM_POS[k][1]}%" aria-label="{full}, {walk}">'
        f'<i aria-hidden="true">{glyph}</i><span class="nm__name" aria-hidden="true">{short}</span>'
        f'<span class="nm__tip" aria-hidden="true"><b>{full}</b><span>{walk}</span></span></button>'
        for k, kind, glyph, short, full, walk in c['map_lms'])
    routes = ''.join(f'<path class="nm__route" data-r="{k}" d="{d}"/>' for k, d in ROUTES.items())
    addr_flat = c['ct_addr'].replace('<br>', ', ')
    # v140: the map's frame is the outline of the city of Lisbon (OSM relation 5400890, Nominatim, simplified;
    # 0–1 box units, true aspect 1.0665). The drawing is clipped to it; pins and the card sit on an unclipped layer.
    mp = f'''<div class="nm" data-nm>
          <svg class="nm__defs" width="0" height="0" aria-hidden="true" focusable="false"><clipPath id="nm-lisboa" clipPathUnits="objectBoundingBox"><path d="M0.0000 0.9626 L0.0387 0.9906 L0.0745 0.9825 L0.0971 1.0000 L0.3756 0.9296 L0.3789 0.9381 L0.4639 0.9168 L0.4685 0.9080 L0.5073 0.8980 L0.4737 0.8980 L0.4919 0.8937 L0.4931 0.8860 L0.5080 0.8823 L0.5058 0.8775 L0.5144 0.8754 L0.5163 0.8838 L0.5222 0.8823 L0.5219 0.8735 L0.5613 0.8639 L0.5849 0.8723 L0.5836 0.8768 L0.6591 0.8511 L0.6611 0.8626 L0.6828 0.8537 L0.6787 0.8524 L0.6901 0.8459 L0.6801 0.8458 L0.6990 0.8350 L0.6930 0.8443 L0.7289 0.8241 L0.8357 0.6864 L0.8426 0.6892 L0.8675 0.6605 L0.8693 0.6336 L0.9209 0.5152 L0.9363 0.4402 L0.9428 0.4417 L0.9429 0.4483 L0.9443 0.4413 L0.9520 0.4438 L0.9524 0.4417 L0.9365 0.4393 L0.9423 0.4103 L0.9613 0.4060 L0.9582 0.4001 L0.9698 0.3569 L0.9597 0.2891 L0.9650 0.2768 L0.9605 0.2765 L0.9646 0.2074 L0.9693 0.2063 L0.9647 0.2046 L0.9683 0.1421 L0.9870 0.1372 L1.0000 0.0014 L0.9090 0.0000 L0.8976 0.0668 L0.9109 0.2015 L0.8584 0.2048 L0.8135 0.1552 L0.7542 0.1308 L0.7512 0.1239 L0.7246 0.1274 L0.6564 0.1071 L0.6180 0.0874 L0.6084 0.0748 L0.5905 0.0783 L0.5835 0.0215 L0.5571 0.0049 L0.5465 0.0068 L0.5368 0.0197 L0.5114 0.0236 L0.4484 0.0970 L0.4212 0.1033 L0.4153 0.1210 L0.3920 0.1369 L0.3897 0.1505 L0.3609 0.1538 L0.3256 0.1698 L0.3073 0.1968 L0.2485 0.2448 L0.2323 0.2669 L0.2183 0.2925 L0.2261 0.3063 L0.2244 0.3143 L0.2030 0.3277 L0.2230 0.3409 L0.2215 0.3554 L0.1802 0.3749 L0.1648 0.3733 L0.1448 0.3950 L0.1474 0.4099 L0.1284 0.4372 L0.1680 0.5081 L0.1724 0.5589 L0.1388 0.6314 L0.1525 0.6879 L0.0772 0.7444 L0.0526 0.7846 L0.0453 0.8221 L0.0533 0.8546 L0.0262 0.8781 L0.0166 0.9308 L0.0239 0.9411 L0.0181 0.9485 L0.0080 0.9431 L0.0000 0.9626Z"/></clipPath></svg>
          <div class="nm__shape" aria-hidden="true">
            <div class="nm__canvas nm__canvas--map">
              <img src="/img/map-campo-de-ourique.svg" width="600" height="900" alt="" decoding="async">
              <svg class="nm__routes" viewBox="0 0 600 900" preserveAspectRatio="none" aria-hidden="true" focusable="false">{routes}</svg>
            </div>
          </div>
          <svg class="nm__outline" viewBox="0 0 1 1" preserveAspectRatio="none" aria-hidden="true" focusable="false"><path d="M0.0000 0.9626 L0.0387 0.9906 L0.0745 0.9825 L0.0971 1.0000 L0.3756 0.9296 L0.3789 0.9381 L0.4639 0.9168 L0.4685 0.9080 L0.5073 0.8980 L0.4737 0.8980 L0.4919 0.8937 L0.4931 0.8860 L0.5080 0.8823 L0.5058 0.8775 L0.5144 0.8754 L0.5163 0.8838 L0.5222 0.8823 L0.5219 0.8735 L0.5613 0.8639 L0.5849 0.8723 L0.5836 0.8768 L0.6591 0.8511 L0.6611 0.8626 L0.6828 0.8537 L0.6787 0.8524 L0.6901 0.8459 L0.6801 0.8458 L0.6990 0.8350 L0.6930 0.8443 L0.7289 0.8241 L0.8357 0.6864 L0.8426 0.6892 L0.8675 0.6605 L0.8693 0.6336 L0.9209 0.5152 L0.9363 0.4402 L0.9428 0.4417 L0.9429 0.4483 L0.9443 0.4413 L0.9520 0.4438 L0.9524 0.4417 L0.9365 0.4393 L0.9423 0.4103 L0.9613 0.4060 L0.9582 0.4001 L0.9698 0.3569 L0.9597 0.2891 L0.9650 0.2768 L0.9605 0.2765 L0.9646 0.2074 L0.9693 0.2063 L0.9647 0.2046 L0.9683 0.1421 L0.9870 0.1372 L1.0000 0.0014 L0.9090 0.0000 L0.8976 0.0668 L0.9109 0.2015 L0.8584 0.2048 L0.8135 0.1552 L0.7542 0.1308 L0.7512 0.1239 L0.7246 0.1274 L0.6564 0.1071 L0.6180 0.0874 L0.6084 0.0748 L0.5905 0.0783 L0.5835 0.0215 L0.5571 0.0049 L0.5465 0.0068 L0.5368 0.0197 L0.5114 0.0236 L0.4484 0.0970 L0.4212 0.1033 L0.4153 0.1210 L0.3920 0.1369 L0.3897 0.1505 L0.3609 0.1538 L0.3256 0.1698 L0.3073 0.1968 L0.2485 0.2448 L0.2323 0.2669 L0.2183 0.2925 L0.2261 0.3063 L0.2244 0.3143 L0.2030 0.3277 L0.2230 0.3409 L0.2215 0.3554 L0.1802 0.3749 L0.1648 0.3733 L0.1448 0.3950 L0.1474 0.4099 L0.1284 0.4372 L0.1680 0.5081 L0.1724 0.5589 L0.1388 0.6314 L0.1525 0.6879 L0.0772 0.7444 L0.0526 0.7846 L0.0453 0.8221 L0.0533 0.8546 L0.0262 0.8781 L0.0166 0.9308 L0.0239 0.9411 L0.0181 0.9485 L0.0080 0.9431 L0.0000 0.9626Z"/></svg>
          <div class="nm__canvas">{lms}
            <span class="nm__home" style="left:67.97%;top:43.12%" aria-hidden="true"><i></i></span>
            <a class="og__card nm__card" style="--px:67.97%;--py:43.12%" href="https://maps.google.com/?q=Rua+Saraiva+de+Carvalho+1C,+1250-240+Lisboa" rel="noopener" aria-label="{c['map_open']}: {addr_flat}">
              <span class="og__card-brand">Resvés <small>Cowork</small></span>
              <span class="label og__find">{c['ct_find']}</span>
              <span class="og__addr">{c['ct_addr']}</span>
              <span class="og__card-go" aria-hidden="true"><svg><use href="#i-arrow"/></svg></span>
            </a>
          </div>
        </div>'''
    contact = f'''
  <!-- ============================================ 07 · Contact: visit block + the drawn map of Campo de Ourique -->
  <section class="section ct" id="contact" data-tone="linen" aria-labelledby="ct-title">
    <span id="location" aria-hidden="true"></span>
    <div class="container ct__grid">
      <div class="ct__copy">
        <p class="label">{c["ct_label"]}</p>
        <h2 id="ct-title" class="ct__title">{c["ct_title"]}</h2>
        <p class="ct__lead">{c["ct_lead"]}</p>
        <address class="ct__addr"><span class="label">{c["ct_find"]}</span>{c["ct_addr"]}</address>
        <p class="ct__hours">{c["ct_hours"]}</p>
        <ul class="qm__alt">
          <li><a href="https://wa.me/351932034939" rel="noopener"><svg aria-hidden="true"><use href="#i-wa"/></svg><span>WhatsApp</span></a></li>
          <li><a href="tel:+351932034939"><svg aria-hidden="true"><use href="#wi-phone"/></svg><span>+351 932 034 939</span></a></li>
          <li><a href="mailto:hello@resvescowork.pt"><svg aria-hidden="true"><use href="#wi-mail"/></svg><span>hello@resvescowork.pt</span></a></li>
        </ul>
        <div class="ct__actions"><a class="btn btn--primary" href="{c["contact"]}" data-open-dialog="visit" data-plan="coworking">{c["cta"]}{ARROW}</a></div>
      </div>
      <div class="ct__map">
        {mp}
      </div>
    </div>
  </section>'''
    # ---------- connection: the photo opens from a framed picture to the full width as the section pins
    # v644: Community as a second hero (on request): full-bleed, the hero's shade and centred stair title, a looping film
    # (the client's reception clip) instead of the slider. Reduced motion: the poster only. Pause / play like the hero.
    pause_l = 'Pause the video' if lang == 'en' else 'Pausar o vídeo'
    connection = f'''
  <!-- ============================================ 05b · Community (v644: hero-style, looping film; home.js [data-cv]) -->
  <section class="cv" id="connection" data-cv data-tone="paper" aria-labelledby="cv-title">
   <div class="container cv__wrap">
    <div class="cv__box">
    <div class="cv__media" aria-hidden="true">
      <video muted loop playsinline preload="none" tabindex="-1" poster="{up}img/hero/hero-reception.webp" data-src="{up}img/hero/hero-reception.mp4" data-src-sm="{up}img/hero/hero-reception-640.mp4"></video>
      <span class="cv__shade"></span>
    </div>
    <div class="cv__copy on-dark">
      <p class="label cv__kicker">{c["cx_label"]}</p>
      <h2 id="cv-title" class="cv__title">{re.sub(r"</?small[^>]*>", "", c["cx_title"])}</h2>
      <p class="cv__text">{c["values"][0]}</p>
      <div class="cv__actions"><a class="btn btn--primary" href="{c["about_page"]}">{c["more_about"]}{ARROW}</a></div>
    </div>
    <button class="cv__toggle" type="button" aria-pressed="false" data-cv-toggle>
      <svg class="i-pause" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><rect x="4" y="3" width="2.6" height="10" rx="1"/><rect x="9.4" y="3" width="2.6" height="10" rx="1"/></svg>
      <svg class="i-play" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M5 3.2v9.6a.6.6 0 0 0 .9.5l7.6-4.8a.6.6 0 0 0 0-1L5.9 2.7a.6.6 0 0 0-.9.5Z"/></svg>
      <span class="visually-hidden">{pause_l}</span>
    </button>
    </div>
   </div>
  </section>'''
    partners = partners_html(c, 'linen')   # v162: shown (on request); also on /about/

    main = (hdr + '\n<main id="main">\n  ' + hero + '\n' + about + '\n' + features + '\n' + memberships + '\n' + connection + '\n  ' + cm + '\n' + partners + '\n' + contact + '\n</main>\n')   # the contact block stays in the source (the inner pages take it); v649: stage.py drops it from the homepage
    # ---------- tail: footer + dialog + scripts (no pinned quote bar on the homepage)
    tail = src[src.index('</main>') + len('</main>\n'):]
    tail = re.sub(r'<div class="quote-bar".*?</a>\n</div>\n\n?', '', tail, count=1, flags=re.S)
    # v100: the offices footer is the compact solid one (.fe--clean, no film); the homepage keeps the film footer
    tail = tail.replace(' fe--clean', '', 1)
    tail = re.sub(r'(<footer class="fe on-dark"[^>]*>\n)', lambda m: m.group(1) + f'  <div class="fe__bg" aria-hidden="true"><video muted loop playsinline preload="none" tabindex="-1" poster="{up}img/hero/hero-office-desks.webp" data-src="{up}img/hero/hero-office-desks.mp4" data-src-sm="{up}img/hero/hero-office-desks-640.mp4" data-fe-video></video></div>\n', tail, count=1)
    # v132: the final call sits on a full-bleed photo; the footer rises over it and the photo settles into a framed strip (ref era-residence.com)
    tail = tail.replace('<div class="fe__invite">', '<div class="fe__invite">\n    <div class="fe__photo" aria-hidden="true"><img src="/img/lounge-window-plants-1600.webp" srcset="/img/lounge-window-plants-800.webp 800w, /img/lounge-window-plants-1600.webp 1600w, /img/lounge-window-plants-2400.webp 2400w" sizes="100vw" width="1600" height="1067" alt="" loading="lazy" decoding="async"></div>', 1)
    tail = re.sub(r'(<p class="fe__desc">)[^<]*', r'\g<1>' + c['intro_text'], tail)
    tail = tail.replace('name="service" value="private-office"', 'name="service" value="coworking"')
    tail = re.sub(r'(<h2 class="fe__title" id="ft-title">).*?(</h2>)', r'\g<1>' + c['ft_cta_title'] + r'\g<2>', tail, flags=re.S)
    tail = re.sub(r'<div class="fe__actions">.*?</div>', (
        f'<div class="fe__actions">\n        <a class="btn btn--primary" href="{c["offices"]}#quote">{c["ft_b1"]}{ARROW}</a>\n'
        f'        <a class="btn btn--on-dark" href="{c["contact"]}" data-open-dialog="visit" data-plan="coworking">{c["ft_b2"]}{ARROW}</a>\n      </div>'), tail, count=1, flags=re.S)
    # v130: the brand column carries the tagline; the contact column ends with two quick triggers
    tag = c['ft_tag']   # v161: the tagline in the headings' type (key words large, the linking word small)
    tail = tail.replace('</a>\n          <ul class="fe__social">', f'</a>\n          <p class="fe__tag">{tag}</p>\n          <ul class="fe__social">', 1)
    # v136: one WhatsApp trigger (here, beside phone and email; not in the brand's social row), no second Book a visit
    ICON = {'mail': '<path d="M3.5 6.5h17v11h-17z"/><path d="m3.5 7 8.5 6.5L20.5 7"/>',
            'phone': '<path d="M6.5 3.5h3l1.5 4-2 1.5a11 11 0 0 0 6 6l1.5-2 4 1.5v3a2 2 0 0 1-2 2A16.5 16.5 0 0 1 4.5 5.5a2 2 0 0 1 2-2z"/>',
            'pin': '<path d="M12 21s-6.5-6.1-6.5-11a6.5 6.5 0 0 1 13 0c0 4.9-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.3"/>'}
    ic = lambda k: f'<svg class="fe__ic" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{ICON[k]}</svg>'
    tail = re.sub(r'<a class="fe__big" href="mailto:([^"]*)">', lambda m: f'<a class="fe__big" href="mailto:{m.group(1)}">{ic("mail")}', tail, count=1)
    tail = re.sub(r'(<a class="fe__big" href="tel:[^"]*">)([^<]*</a>)', lambda m: m.group(1) + ic('phone') + m.group(2) + (
        f'\n          <div class="fe__pills"><a class="fe__wa" href="https://wa.me/351932034939" rel="noopener"><svg aria-hidden="true"><use href="#i-wa"/></svg>{c["ft_wa"]}</a>'
        f'<a class="fe__wa fe__ig" href="https://www.instagram.com/resvescowork/" rel="noopener"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r="0.6" fill="currentColor"/></svg>Instagram</a></div>'), tail, count=1)
    tail = re.sub(r'\s*<ul class="fe__social">.*?</ul>', '', tail, count=1, flags=re.S)   # v147: Instagram joins WhatsApp in Contact
    tail = re.sub(r'\s*<li><a href="https://wa.me/[^"]*" rel="noopener" aria-label="WhatsApp">.*?</li>', '', tail, count=1, flags=re.S)
    tail = re.sub(r'(<a href="https://maps.google.com/[^"]*" rel="noopener")>([^<]*)</a>', lambda m: m.group(1) + ' class="fe__dir">' + ic('pin') + m.group(2) + '</a>', tail, count=1)
    nav_ft = ''.join(f'\n            <li><a href="{h}"><span>{t}</span><svg class="fe__go" aria-hidden="true" focusable="false"><use href="#i-arrow"/></svg></a></li>' for h, t in c['foot_nav'])
    tail = re.sub(r'(<nav class="fe__col"[^>]*>\s*<h2 class="fe__h">[^<]*</h2>\s*<ul>).*?(\s*</ul>)', r'\g<1>' + nav_ft + r'\g<2>', tail, count=1, flags=re.S)
    tail = re.sub(r'<nav class="lang" aria-label="([^"]*)">.*?</nav>', lambda m: (
        f'<nav class="lang" aria-label="{m.group(1)}"><a href="/" lang="en"{" aria-current=\"true\"" if en_cur else " hreflang=\"en\""}>EN</a>'
        f'<a href="/pt/" lang="pt-PT"{" aria-current=\"true\"" if not en_cur else " hreflang=\"pt-PT\""}>PT</a></nav>'), tail, flags=re.S)
    tail = tail.replace(f'<script src="{up}assets/landing.js', f'<script src="{up}assets/home.js?v=1"></script>\n<script src="{up}assets/landing.js', 1)
    html = head + main + tail
    html = re.sub(r'\s*<p class="label un__eyebrow"[^>]*>[^<]*</p>', '', html, count=1)   # v103: the intro label is the offices page's own
    # the offices FAQ JSON-LD is gone; make sure nothing points at offices-only anchors
    for gone in ('href="#quote"', 'href="#offices"', 'href="#included"', 'href="#faq"'):
        html = html.replace(gone, f'href="{c["contact"]}"' if gone == 'href="#quote"' else 'href="#memberships"')
    html = html.replace('href="#contact"', f'href="{c["contact"]}"').replace('href="/#contact"', f'href="{c["contact"]}"').replace('href="/pt/#contact"', f'href="{c["contact"]}"')   # v649
    out = PAGES / ('home.html' if lang == 'en' else 'pt/home.html')
    out.write_text(html)
    print('wrote', out.relative_to(ROOT))

if __name__ == '__main__':
    for l in ('en', 'pt'): build(l)
