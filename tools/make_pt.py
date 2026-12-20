"""Builds the Portuguese offices landing (pages/pt/escritorios-privados.html) from the English one.

Copy: the client's PT text from "Their copy draft – offices page (EN + PT).docx", word for word
(formal register, as the client wrote it; chosen 2026-11-20 over the questionnaires' "tu").
Lines the client did not write (buttons, form errors, alt text, footer, map labels) are written
in the same register, European Portuguese.

Every EN string must be found, or the script stops: when the EN page changes, update the table.
usage: python3 tools/make_pt.py
"""
import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'pages' / 'private-offices.html'
OUT = ROOT / 'pages' / 'pt' / 'escritorios-privados.html'

# (english, portuguese) — exact substrings, applied in order; every one must occur at least once
T = [
  # ---------- head
  ('<meta property="og:url" content="https://resvescowork.pt/private-offices/">', '<meta property="og:url" content="https://resvescowork.pt/pt/escritorios-privados/">'),
  ('content="Private office at Resvés Cowork, Campo de Ourique, Lisbon"', 'content="Escritório privado no Resvés Cowork, Campo de Ourique, Lisboa"'),
  ('"name": "Office 1"', '"name": "Escritório 1"'), ('"name": "Office 3"', '"name": "Escritório 3"'), ('"name": "Office 4"', '"name": "Escritório 4"'),
  ('"name": "Offices 3 + 4"', '"name": "Escritórios 3 + 4"'), ('"description": "Private office, ', '"description": "Escritório privado, '),
  ('"name": "Home", "item": "https://resvescowork.pt/"', '"name": "Início", "item": "https://resvescowork.pt/pt/"'),
  ('"name": "Private offices", "item": "https://resvescowork.pt/private-offices/"', '"name": "Escritórios privados", "item": "https://resvescowork.pt/pt/escritorios-privados/"'),
  ('"priceRange": "€1,100–€3,100 / month + VAT"', '"priceRange": "1.100 €–3.100 € / mês + IVA"'),
  ('<html lang="en">', '<html lang="pt-PT">'),
  ('<title>Private Offices in Lisbon, Campo de Ourique | Resvés Cowork</title>',
   '<title>Escritórios Privados em Lisboa, Campo de Ourique | Resvés Cowork</title>'),
  ('content="Fully equipped private offices in the heart of Lisbon, 5 minutes from Rato metro. From €1,100 / office / month + VAT, with 24/7 access. Get your quote."',
   'content="Escritórios privados totalmente equipados no coração de Lisboa, a 5 minutos a pé do metro do Rato. Desde 1.100 € / escritório / mês + IVA. Peça a sua proposta."'),
  ('<link rel="canonical" href="https://resvescowork.pt/private-offices/">', '<link rel="canonical" href="https://resvescowork.pt/pt/escritorios-privados/">'),
  ('content="Your next office in Lisbon | Resvés Cowork"', 'content="O seu próximo escritório em Lisboa | Resvés Cowork"'),
  ('content="A private space for your team. Everything else, taken care of. From €1,100 / office / month + VAT."',
   'content="Um espaço privado para a sua equipa. Tratamos de todo o resto. Desde 1.100 € / escritório / mês + IVA."'),
  ('<meta property="og:locale" content="en_GB">\n<meta property="og:locale:alternate" content="pt_PT">',
   '<meta property="og:locale" content="pt_PT">\n<meta property="og:locale:alternate" content="en_GB">'),
  ('"inLanguage": "en-GB"', '"inLanguage": "pt-PT"'),
  ('{"@type": "Question", "name": "What office sizes are available?", "acceptedAnswer": {"@type": "Answer", "text": "We offer private offices in sizes from 17 m² to 70 m², suitable for teams with different space needs."}}',
   '{"@type": "Question", "name": "Que dimensões de escritórios estão disponíveis?", "acceptedAnswer": {"@type": "Answer", "text": "Disponibilizamos escritórios privados com áreas entre 17 m² e 70 m², adequados a equipas de diferentes dimensões e necessidades."}}'),
  ('{"@type": "Question", "name": "What are the access hours?", "acceptedAnswer": {"@type": "Answer", "text": "Your team has 24/7 access to the building, so you can work whenever it suits you."}}',
   '{"@type": "Question", "name": "Qual é o horário de acesso ao espaço?", "acceptedAnswer": {"@type": "Answer", "text": "A sua equipa tem acesso ao edifício 24 horas por dia, 7 dias por semana, para que possa trabalhar com total flexibilidade, sempre que precisar."}}'),
  ('{"@type": "Question", "name": "How soon can we move in?", "acceptedAnswer": {"@type": "Answer", "text": "Availability depends on the office you\'re interested in. Get in touch and we\'ll let you know which spaces are ready for your team."}}',
   '{"@type": "Question", "name": "Quando podemos começar a utilizar o escritório?", "acceptedAnswer": {"@type": "Answer", "text": "A disponibilidade depende do escritório pretendido. Entre em contacto connosco e teremos todo o gosto em apresentar-lhe as opções disponíveis e as respetivas datas de entrada."}}'),
  ('{"@type": "Question", "name": "Can we visit the offices before deciding?", "acceptedAnswer": {"@type": "Answer", "text": "Absolutely! We\'d be happy to show you around, introduce you to the space and help you find the right office for your team."}}',
   '{"@type": "Question", "name": "É possível visitar os escritórios antes de tomar uma decisão?", "acceptedAnswer": {"@type": "Answer", "text": "Claro! Teremos todo o gosto em recebê-lo, apresentar-lhe os nossos espaços e ajudar a encontrar a solução ideal para a sua equipa."}}'),

  # ---------- header, skip link, language switch
  ('>Skip to content<', '>Saltar para o conteúdo<'),
  ('aria-label="Resvés Cowork, home"', 'aria-label="Resvés Cowork, página inicial"'),
  ('aria-label="On this page"', 'aria-label="Nesta página"'),
  ('data-acf="nav_offices">Private offices<', 'data-acf="nav_offices">Escritórios privados<'),
  ('data-acf="nav_included">What\'s included<', 'data-acf="nav_included">Serviços incluídos<'),
  ('data-acf="nav_location">Location<', 'data-acf="nav_location">Localização<'),
  ('data-acf="nav_quote">Get a quote<', 'data-acf="nav_quote">Peça uma proposta<'),
  ('<nav class="lang" aria-label="Language"><a href="/private-offices/" lang="en" aria-current="true">EN</a><a href="/pt/escritorios-privados/" lang="pt-PT" hreflang="pt-PT">PT</a></nav>',
   '<nav class="lang" aria-label="Idioma"><a href="/private-offices/" lang="en" hreflang="en">EN</a><a href="/pt/escritorios-privados/" lang="pt-PT" aria-current="true">PT</a></nav>'),
  ('<nav class="lang" aria-label="Language (footer)"><a href="/private-offices/" lang="en" aria-current="true">EN</a><a href="/pt/escritorios-privados/" lang="pt-PT" hreflang="pt-PT">PT</a></nav>',
   '<nav class="lang" aria-label="Idioma (rodapé)"><a href="/private-offices/" lang="en" hreflang="en">EN</a><a href="/pt/escritorios-privados/" lang="pt-PT" aria-current="true">PT</a></nav>'),

  # ---------- alt text (not client copy)
  ('alt="Kitchen corner with a coffee station, yellow chairs and a wall of postcards"', 'alt="Canto da cozinha com estação de café, cadeiras amarelas e uma parede de postais"'),
  ('alt="Lounge by the street window in Campo de Ourique, with plants, a grey sofa and yellow cushions"', 'alt="Sala de estar junto à montra, em Campo de Ourique, com plantas, sofá cinzento e almofadas amarelas"'),
  ('alt="White wall with hanging plants and small framed prints above a desk"', 'alt="Parede branca com plantas suspensas e pequenos quadros por cima de uma secretária"'),

  # ---------- 01 hero (client PT page 1)
  ('data-acf="hero_label">Private Offices · Lisbon<', 'data-acf="hero_label">Escritórios Privados · Lisboa<'),
  ('data-acf="intro_label">Private Offices · Lisbon<', 'data-acf="intro_label">Escritórios Privados · Lisboa<'),
  ('<span class="ln"><span>Private offices</span></span>', '<span class="ln"><span>Escritórios privados</span></span>'),
  ('<em><small class="heading-aside">in the heart of</small> <span class="uh__hl">Lisbon</span></em>', '<em><small class="heading-aside">no coração de</small> <span class="uh__hl">Lisboa</span></em>'),
  ('<li>Campo de Ourique, 5 min from Rato</li><li>Offices for up to 20 people · Team space for 24</li><li>Fully equipped, move-in ready, services included</li>',
   '<li>Campo de Ourique, a 5 min do Rato</li><li>Escritórios até 20 pessoas · Espaço de equipa para 24</li><li>Totalmente equipados, prontos a utilizar, serviços incluídos</li>'),
  ('data-acf="hero_cta_quote" href="#quote">Request a quote<', 'data-acf="hero_cta_quote" href="#quote">Peça uma proposta<'),
  ('data-acf="intro_cta_quote" href="#quote">Request a quote<', 'data-acf="intro_cta_quote" href="#quote">Peça uma proposta<'),
  ('data-acf="offices_cta_quote" href="#quote">Request a quote<', 'data-acf="offices_cta_quote" href="#quote">Peça uma proposta<'),
  ('data-acf="hero_cta">Book a visit<', 'data-acf="hero_cta">Marque uma visita<'),
  ('A <mark class="uh__mark">private</mark> space for your team.<br>Everything else, taken care of.',
   'Um espaço <mark class="uh__mark">privado</mark> para a sua equipa.<br>Tratamos de todo o resto.'),
  ('data-acf="hero_price"><span class="uh__from">From</span> <b>€1,100</b> <span class="uh__per">/ office / month + VAT</span>', 'data-acf="hero_price"><span class="uh__from">Desde</span> <b>1.100 €</b> <span class="uh__per">/ escritório / mês + IVA</span>'),
  ('<span class="visually-hidden">Pause the video</span>', '<span class="visually-hidden">Pausar o vídeo</span>'),

  # ---------- 02 intro (client PT page 1, same sentence split as EN)
  ('<span class="un__t1"><span class="w" style="--w:0">Discover</span> <span class="w" style="--w:1">fully</span> <span class="w" style="--w:2">equipped</span></span> <span class="un__t2"><span class="tw-hl"><span class="w" style="--w:3">private</span> <span class="w" style="--w:4">offices</span></span></span> <em class="un__t3"><small class="heading-aside w" style="--w:5">in the heart of</small> <span class="w" style="--w:6">Lisbon.</span></em>',
   '<span class="un__t1"><span class="w" style="--w:0">Descubra</span> <span class="w" style="--w:1">os</span> <span class="w" style="--w:2">nossos</span></span> <span class="un__t2"><span class="tw-hl"><span class="w" style="--w:3">escritórios</span> <span class="w" style="--w:4">privados,</span></span></span> <em class="un__t3"><small class="heading-aside w" style="--w:5">totalmente equipados e no coração de</small> <span class="w" style="--w:6">Lisboa.</span></em>'),
  ('alt="Private office with desks along the wall and a whiteboard"', 'alt="Escritório privado com secretárias junto à parede e um quadro branco"'),
  ('data-acf="hero_note">Explore our office options and find the right fit for your team.<', 'data-acf="hero_note">Explore os nossos espaços e encontre a solução ideal para a sua equipa.<'),
  ('data-acf="intro_text">Move in, make yourself at home and get straight to work, with the flexibility of a coworking space and a community that brings people together.<',
   'data-acf="intro_text">Entre, sinta-se em casa e comece logo a trabalhar. Desfrute da privacidade de um escritório próprio, com a flexibilidade de um coworking e uma comunidade que aproxima pessoas e ideias.<'),
  ('<span class="lp-price__from">From</span> <b>€1,100</b> <span class="lp-price__per">/ office / month + VAT</span>',
   '<span class="lp-price__from">Desde</span> <b>1.100 €</b> <span class="lp-price__per">/ escritório / mês + IVA</span>'),

  # ---------- 03 what's included (client PT page 2)
  ('All-inclusive · Ready from day one · No hidden hassles', 'Tudo incluído · Pronto a utilizar · Sem complicações'),
  ('<span><small class="heading-aside">Your</small> <span class="tw-hl">office.</span></span>', '<span><small class="heading-aside">O seu</small> <span class="tw-hl">escritório.</span></span>'),
  ('<em>Ready <small class="heading-aside">when you are.</small></em>', '<em>Pronto <small class="heading-aside">a recebê-lo.</small></em>'),
  ('Everything you need to work, grow and feel at home.', 'Tudo o que precisa para trabalhar, crescer e sentir-se em casa.'),
  ('Forget the hassle of setting up and managing an office. Our private spaces come with the essentials already in place, so you can focus on your business while we handle the workspace.',
   'Esqueça as preocupações com a instalação e gestão de um escritório. Os nossos espaços privados estão equipados com tudo o que precisa para começar a trabalhar desde o primeiro dia. Concentre-se no seu negócio — nós tratamos do espaço.'),
  ('><small class="heading-aside">Your</small> office, <small class="heading-aside">fully</small> equipped<', '><small class="heading-aside">O seu</small> escritório, <small class="heading-aside">totalmente</small> equipado<'),
  ('>Furnished office, ready to move in.<', '>Escritório mobilado e pronto a utilizar.<'),
  ('>Flexible layout — make the space your own and arrange it to suit your team\'s needs.<', '>Layout personalizável — adapte a organização do espaço às necessidades da sua equipa.<'),
  ('>High-speed internet.<', '>Internet de alta velocidade.<'),
  ('>Water and electricity included.<', '>Água e eletricidade incluídas.<'),
  ('>Daily cleaning.<', '>Limpeza diária.<'),
  ('>24/7 building access.<', '>Acesso ao edifício 24 horas por dia, 7 dias por semana.<'),
  ('>Everything <small class="heading-aside">beyond your</small> office<', '><small class="heading-aside">Mais do que um</small> escritório<'),
  ('>Fully equipped shared kitchen with complimentary coffee, tea, fruit and other essentials.<', '>Cozinha partilhada totalmente equipada, com café, chá, fruta e outros produtos de cortesia.<'),
  ('>Access to shared coworking areas.<', '>Acesso às áreas comuns de coworking.<'),
  ('>Meeting room and phone booths.<', '>Utilização de salas de reunião e cabines telefónicas.<'),
  ('>Printer and scanner credits.<', '>Créditos para utilização da impressora e do scanner.<'),
  ('>On-site team support.<', '>Apoio da nossa equipa no dia a dia.<'),
  ('>Virtual office services, including a professional business address and mail handling.<', '>Serviços de escritório virtual, incluindo morada profissional para sede e gestão de correspondência.<'),
  ('><small class="heading-aside">A</small> community <small class="heading-aside">to be part of</small><', '><small class="heading-aside">Faça parte de uma</small> comunidade<'),
  ('>Invitations to workshops, events and community gatherings.<', '>Convites para workshops, eventos e encontros da comunidade.<'),
  ('>Opportunities to connect with an international network of entrepreneurs, tech professionals, artists and creatives.<', '>Oportunidade de criar ligações com uma rede internacional de empreendedores, profissionais de tecnologia, artistas e criativos.<'),
  ('>Exclusive perks and discounts from our trusted local partners, including restaurants.<', '>Vantagens e descontos exclusivos junto dos nossos parceiros locais, incluindo restaurantes.<'),
  ('><small class="heading-aside">A</small> location <small class="heading-aside">that makes life</small> easier<', '><small class="heading-aside">Uma</small> localização <small class="heading-aside">que facilita o</small> dia a dia<'),
  ('>Central Lisbon location, just a 5-minute walk from Rato metro station.<', '>Localização central em Lisboa, a apenas 5 minutos a pé da estação de metro do Rato.<'),
  ('>Close to cafés, restaurants, Campo de Ourique Market and Jardim da Estrela.<', '>Próximo de cafés, restaurantes, do Mercado de Campo de Ourique e do Jardim da Estrela.<'),
  ('<span class="wi__t">Parking options available nearby.</span>', '<span class="wi__t">Várias opções de estacionamento nas imediações.</span>'),
  ('data-acf="included_cta">Find your office<', 'data-acf="included_cta">Encontre o seu escritório<'),

  # ---------- offices (client PT page 3)
  ('data-acf="offices_label">Find your fit · Different sizes · Competitive pricing<', 'data-acf="offices_label">Encontre o espaço ideal · Diferentes dimensões · Preços competitivos<'),
  ('<span>The right <span class="po2__slot"', '<span>O espaço <span class="po2__slot"'),
  ('</span><span class="tw-hl">space</span></span></span> <span class="sx__l2 po2__l2"><span><small class="heading-aside">for your</small> team</span></span>',
   '</span><span class="tw-hl">certo</span></span></span> <span class="sx__l2 po2__l2"><span><small class="heading-aside">para a sua</small> equipa</span></span>'),
  ('data-acf="offices_subtitle">Room to focus. <mark class="mk">Space to grow.</mark><', 'data-acf="offices_subtitle">Espaço para se concentrar. <mark class="mk">Liberdade para crescer.</mark><'),
  ('data-acf="offices_text">Whether you\'re a small team looking for a private base or a growing company in need of more room, we have different office sizes to match your needs.<',
   'data-acf="offices_text">Seja uma pequena equipa à procura de um espaço privado ou uma empresa em crescimento que precisa de mais espaço, temos diferentes soluções para responder às necessidades do seu negócio.<'),
  ('data-acf="offices_available">Free from January 2027<', 'data-acf="offices_available">Livre a partir de janeiro de 2027<'),
  ('id="po-office1">Office 1<', 'id="po-office1">Escritório 1<'),
  ('id="po-office3">Office 3<', 'id="po-office3">Escritório 3<'),
  ('id="po-office4">Office 4<', 'id="po-office4">Escritório 4<'),
  ('id="po-offices34">Offices 3 + 4<', 'id="po-offices34">Escritórios 3 + 4<'),
  ('data-office="Office 1"', 'data-office="Escritório 1"'),
  ('data-office="Office 3"', 'data-office="Escritório 3"'),
  ('data-office="Office 4"', 'data-office="Escritório 4"'),
  ('data-office="Offices 3 + 4"', 'data-office="Escritórios 3 + 4"'),
  ('<b>€1,100</b> <span>/ month + VAT</span>', '<b>1.100 €</b> <span>/ mês + IVA</span>'),
  ('<b>€1,450</b> <span>/ month + VAT</span>', '<b>1.450 €</b> <span>/ mês + IVA</span>'),
  ('<b>€1,650</b> <span>/ month + VAT</span>', '<b>1.650 €</b> <span>/ mês + IVA</span>'),
  ('<b>€3,100</b> <span>/ month + VAT</span>', '<b>3.100 €</b> <span>/ mês + IVA</span>'),
  ('>A comfortable private office for a small team.<', '>Um escritório privado e confortável, ideal para uma pequena equipa.<'),
  ('>More room for your team and everyday collaboration.<', '>Mais espaço para a sua equipa trabalhar e colaborar no dia a dia.<'),
  ('>A spacious environment for larger teams.<', '>Um espaço amplo e versátil, ideal para equipas maiores.<'),
  ('>A combined space for teams that need room to grow together.<', '>Um espaço combinado para equipas que precisam de mais espaço para trabalhar e crescer em conjunto.<'),
  ('class="po2__link link" href="#quote" data-office="Escritório 1">Request a quote<', 'class="po2__link link" href="#quote" data-office="Escritório 1">Peça uma proposta<'),
  ('class="po2__link link" href="#quote" data-office="Escritório 3">Request a quote<', 'class="po2__link link" href="#quote" data-office="Escritório 3">Peça uma proposta<'),
  ('class="po2__link link" href="#quote" data-office="Escritório 4">Request a quote<', 'class="po2__link link" href="#quote" data-office="Escritório 4">Peça uma proposta<'),
  ('class="po2__link link" href="#quote" data-office="Escritórios 3 + 4">Request a quote<', 'class="po2__link link" href="#quote" data-office="Escritórios 3 + 4">Peça uma proposta<'),
  ('data-acf="offices_cta">Let\'s find your space<', 'data-acf="offices_cta">Encontremos o espaço ideal para si<'),
  ('href="#quote">Request a quote<svg', 'href="#quote">Peça uma proposta<svg'),
  # Premium Team Space (client feedback, Dec 2026; formal register as the rest of the page)
  ('alt="Open-plan team space on the upper floor, with long shared tables and daylight from the entrance"', 'alt="Espaço de equipa em open space no piso superior, com mesas compridas partilhadas e luz natural vinda da entrada"'),
  ('>Upper floor · Open plan · Natural light<', '>Piso superior · Open space · Luz natural<'),
  ('>An open-plan area on the upper floor, near the entrance, with generous space and abundant natural light, rented as a whole to a single company or team.<',
   '>Uma área em open space no piso superior, junto à entrada, com muito espaço e luz natural abundante, arrendada na totalidade a uma única empresa ou equipa.<'),
  ('<span class="po2__unit">m² approx.</span>', '<span class="po2__unit">m² aprox.</span>'),
  ('<span class="po2__unit">people</span>', '<span class="po2__unit">pessoas</span>'),
  ('<span class="po2__unit">large eight-person tables</span>', '<span class="po2__unit">mesas grandes de oito lugares</span>'),
  ('<li>Dedicated exclusively to your team, in an independent area, without a full physical separation from the other coworking areas</li>',
   '<li>Dedicado em exclusivo à sua equipa, numa área independente, sem separação física total das restantes áreas de coworking</li>'),
  ("<li>Access to Resvés' shared amenities and facilities</li>", '<li>Acesso às comodidades e espaços partilhados do Resvés</li>'),
  ('<span class="po2__team-from">Indicative price</span> <b>€6,000</b> <span>/ month + VAT</span>', '<span class="po2__team-from">Preço indicativo</span> <b>6.000 €</b> <span>/ mês + IVA</span>'),
  ('data-plan="Premium Team Space">Book a visit<', 'data-plan="Premium Team Space">Marque uma visita<'),
  ('data-office="Premium Team Space">Request a quote<', 'data-office="Premium Team Space">Peça uma proposta<'),

  # ---------- map labels (ours)
  ('<b>Campo de Ourique Market</b>', '<b>Mercado de Campo de Ourique</b>'),
  ('<b>Rato <small>5 min walk</small></b>', '<b>Rato <small>5 min a pé</small></b>'),
  ('Map data © OpenStreetMap contributors', 'Dados do mapa © colaboradores do OpenStreetMap'),

  # ---------- location (client PT page 4)
  ('data-acf="location_label">Central Lisbon · Easy access · Local lifestyle<', 'data-acf="location_label">Lisboa central · Fácil acesso · Vida de bairro<'),
  ('data-acf="location_title"><span class="og__ln">Work <small class="heading-aside">in the</small></span> <span class="og__ln">heart <em><small class="heading-aside">of</small> <span class="tw-hl">Lisbon</span></em></span>',
   'data-acf="location_title"><span class="og__ln">Trabalhe <small class="heading-aside">no</small></span> <span class="og__ln">coração <em><small class="heading-aside">de</small> <span class="tw-hl">Lisboa</span></em></span>'),
  ('data-acf="location_subtitle">A great location makes all the difference.<', 'data-acf="location_subtitle">Uma boa localização faz toda a diferença.<'),
  ('data-acf="location_text">Set in one of Lisbon\'s most welcoming neighbourhoods, Resvés gives your team the convenience of a central location with the charm of a local community.<',
   'data-acf="location_text">Situado num dos bairros mais acolhedores de Lisboa, o Resvés oferece à sua equipa a conveniência de uma localização central, sem perder o charme e a tranquilidade de um verdadeiro bairro lisboeta.<'),
  ('<p class="og__text">Everything you need is just around the corner, from cafés and restaurants to green spaces and everyday essentials.</p>',
   '<p class="og__text">Tudo o que precisa está a poucos minutos de distância: cafés, restaurantes, espaços verdes e serviços essenciais para o dia a dia.</p>'),
  ('data-acf="location_find_title">Find us here<', 'data-acf="location_find_title">Visite-nos<'),
  ('aria-label="Open in Google Maps: Rua Saraiva de Carvalho, 1C, Campo de Ourique, Lisbon"', 'aria-label="Abrir no Google Maps: Rua Saraiva de Carvalho, 1C, Campo de Ourique, Lisboa"'),
  ('Rua Saraiva de Carvalho, 1C<br>Campo de Ourique, Lisbon', 'Rua Saraiva de Carvalho, 1C<br>Campo de Ourique, Lisboa'),
  ('<span class="og__t">5-minute walk to Rato metro station.</span>', '<span class="og__t">A 5 minutos a pé da estação de metro do Rato.</span>'),
  ('<span class="og__t">Steps away from local cafés and restaurants.</span>', '<span class="og__t">A poucos passos de cafés e restaurantes locais.</span>'),
  ('<span class="og__t">Close to Jardim da Estrela and Campo de Ourique Market.</span>', '<span class="og__t">Próximo do Jardim da Estrela e do Mercado de Campo de Ourique.</span>'),
  ('<span class="og__t">Parking options available nearby.</span>', '<span class="og__t">Várias opções de estacionamento nas imediações.</span>'),

  # ---------- community (client PT page 5; the reviews stay in English, as in the client copy)
  ('data-acf="community_label">More than an office · A place to connect<', 'data-acf="community_label">Mais do que um escritório · Um espaço para criar ligações<'),
  ('<span>Your own space,</span></span> <span class="sx__l2"><span><small class="heading-aside">a</small> <span class="tw-hl">community</span> <small class="heading-aside">around you.</small></span></span>',
   '<span>O seu espaço privado,</span></span> <span class="sx__l2"><span><small class="heading-aside">com uma</small> <span class="tw-hl">comunidade</span> <small class="heading-aside">à sua volta.</small></span></span>'),
  ('<p>Enjoy the privacy and focus of your own office while staying connected to everything happening around you.</p>',
   '<p>Desfrute da privacidade e tranquilidade do seu próprio escritório, sem perder a ligação a tudo o que acontece à sua volta.</p>'),
  ('<p>At Resvés, you\'ll find more than a place to work. You\'ll become part of an international community of people sharing ideas, experiences and opportunities.</p>',
   '<p>No Resvés, encontra muito mais do que um local de trabalho. Faz parte de uma comunidade internacional de pessoas que partilham ideias, experiências e oportunidades.</p>'),
  ('aria-label="5 out of 5 stars"', 'aria-label="5 de 5 estrelas"'),
  ('<span class="tm__since" data-acf="since">Since February 2019</span>', '<span class="tm__since" data-acf="since">Desde fevereiro de 2019</span>'),
  ('<p class="po2__desks">6 people</p>', '<p class="po2__desks">6 pessoas</p>'),
  ('<p class="po2__desks">8 people</p>', '<p class="po2__desks">8 pessoas</p>'),
  ('<p class="po2__desks">12 people</p>', '<p class="po2__desks">12 pessoas</p>'),
  ('<p class="po2__desks">20 people</p>', '<p class="po2__desks">20 pessoas</p>'),
  ('<span>Rated 4.9 out of 5 on Google</span>', '<span>Classificação de 4,9 em 5 no Google</span>'),
  ('<b>4.9</b>', '<b>4,9</b>'),
  ('aria-label="What our members say"', 'aria-label="O que dizem os nossos membros"'),
  ('data-acf="reviews_title">What our members say<', 'data-acf="reviews_title">O que dizem os nossos membros<'),
  ('<span>Google review</span>', '<span>Avaliação no Google</span>'),
  ('aria-label="1 of 3"', 'aria-label="1 de 3"'),
  ('aria-label="2 of 3"', 'aria-label="2 de 3"'),
  ('aria-label="3 of 3"', 'aria-label="3 de 3"'),
  ('<blockquote><p>', '<blockquote lang="en"><p>'),
  ('aria-label="Previous review"', 'aria-label="Avaliação anterior"'),
  ('aria-label="Next review"', 'aria-label="Avaliação seguinte"'),

  # ---------- FAQ (client PT page 6)
  ('data-acf="faq_label">Good to know<', 'data-acf="faq_label">Informações úteis<'),
  ('<span class="sx__l1"><span>Everything</span></span> <span class="sx__l2"><span><small class="heading-aside">you need to</small> <span class="tw-hl">know</span></span></span>',
   '<span class="sx__l1"><span>Tudo</span></span> <span class="sx__l2"><span><small class="heading-aside">o que precisa de</small> <span class="tw-hl">saber</span></span></span>'),
  ('data-acf="faq_intro">A few things you might be wondering before making <mark class="mk">your move</mark>.<', 'data-acf="faq_intro">Tem dúvidas antes de escolher o seu novo escritório? <mark class="mk">Estamos aqui para ajudar.</mark><'),
  ('>What office sizes are available?<', '>Que dimensões de escritórios estão disponíveis?<'),
  ('<p>We offer private offices in sizes from 17 m² to 70 m², suitable for teams with different space needs.</p>',
   '<p>Disponibilizamos escritórios privados com áreas entre 17 m² e 70 m², adequados a equipas de diferentes dimensões e necessidades.</p>'),
  ('>What\'s included in the monthly price?<', '>O que está incluído no valor mensal?<'),
  ('<p>Our offices are furnished and include high-speed internet, <span class="tbc" title="To confirm with the client: utilities and cleaning">utilities, daily cleaning</span> and 24/7 building access. You also benefit from access to shared spaces, meeting rooms, phone booths and our coworking community.</p>',
   '<p>Os nossos escritórios são mobilados e incluem internet de alta velocidade, <span class="tbc" title="To confirm with the client: water, electricity and daily cleaning">água, eletricidade, limpeza diária</span> e acesso ao edifício 24 horas por dia, 7 dias por semana. Beneficia ainda do acesso às áreas comuns, salas de reunião, cabines telefónicas e à comunidade Resvés.</p>'),
  ('>What are the access hours?<', '>Qual é o horário de acesso ao espaço?<'),
  ('<p>Your team has 24/7 access to the building, so you can work whenever it suits you.</p>',
   '<p>A sua equipa tem acesso ao edifício 24 horas por dia, 7 dias por semana, para que possa trabalhar com total flexibilidade, sempre que precisar.</p>'),
  ('>How soon can we move in?<', '>Quando podemos começar a utilizar o escritório?<'),
  ('<p>Availability depends on the office you\'re interested in. Get in touch and we\'ll let you know which spaces are ready for your team.</p>',
   '<p>A disponibilidade depende do escritório pretendido. Entre em contacto connosco e teremos todo o gosto em apresentar-lhe as opções disponíveis e as respetivas datas de entrada.</p>'),
  ('>Can we visit the offices before deciding?<', '>É possível visitar os escritórios antes de tomar uma decisão?<'),
  ('<p>Absolutely! We\'d be happy to show you around, introduce you to the space and help you find the right office for your team.</p>',
   '<p>Claro! Teremos todo o gosto em recebê-lo, apresentar-lhe os nossos espaços e ajudar a encontrar a solução ideal para a sua equipa.</p>'),

  # ---------- quote form (client PT page 7)
  ('data-acf="quote_label">Your next chapter starts here<', 'data-acf="quote_label">O seu próximo capítulo começa aqui<'),
  ('<span class="qm__l1"><span>Let\'s find your team</span></span> <span class="qm__l2"><span><small class="heading-aside">a new</small> <span class="tw-hl">home.</span></span></span>',
   '<span class="qm__l1"><span>Encontremos um novo espaço</span></span> <span class="qm__l2"><span><small class="heading-aside">para a sua</small> <span class="tw-hl">equipa.</span></span></span>'),
  ('data-acf="quote_subtitle">Your next office in Lisbon is <mark class="mk">closer than you think</mark>.<', 'data-acf="quote_subtitle">O seu próximo escritório em Lisboa está <mark class="mk">mais perto do que imagina</mark>.<'),
  ('data-acf="quote_text">Tell us a little about your team and what you\'re looking for. We\'ll get back to you with the best available options and a tailored quote.<',
   'data-acf="quote_text">Conte-nos um pouco sobre a sua equipa e aquilo que procura. Entraremos em contacto consigo para apresentar as melhores opções disponíveis e uma proposta ajustada às suas necessidades.<'),
  ('aria-label="Other ways to reach us"', 'aria-label="Outras formas de nos contactar"'),
  ('data-acf="quote_sign">Looking forward to welcoming you to Resvés.<', 'data-acf="quote_sign">Será um prazer recebê-lo no Resvés.<'),
  ('action="/thank-you/quote/"', 'action="/pt/obrigado/proposta/"'),
  ('action="/thank-you/visit/"', 'action="/pt/obrigado/visita/"'),
  ('for="q-name">Name<', 'for="q-name">Nome<'),
  ('for="v-name">Name<', 'for="v-name">Nome<'),
  ('id="q-name-e">Please add your name.<', 'id="q-name-e">Indique o seu nome.<'),
  ('id="v-name-e">Please add your name.<', 'id="v-name-e">Indique o seu nome.<'),
  ('for="q-email">Work email<', 'for="q-email">Email profissional<'),
  ('id="q-email-e">Please add an email we can reply to.<', 'id="q-email-e">Indique um email para lhe respondermos.<'),
  ('for="q-co">Company name <span class="opt">(optional)</span>', 'for="q-co">Nome da empresa <span class="opt">(opcional)</span>'),
  ('placeholder="name@company.com"', 'placeholder="nome@empresa.pt"'),
  ('placeholder="Desks, budget, anything that matters to you…"', 'placeholder="Secretárias, orçamento, tudo o que for importante para si…"'),
  ('for="q-office">Which space are you interested in?<', 'for="q-office">Que espaço lhe interessa?<'),
  ('<option value="" disabled selected>Choose one</option><option value="Office 1">Office 1 · 17 m² · 6 people</option><option value="Office 3">Office 3 · 30 m² · 8 people</option><option value="Office 4">Office 4 · 40 m² · 12 people</option><option value="Offices 3 + 4">Offices 3 + 4 · 70 m² · 20 people</option><option value="Premium Team Space">Premium Team Space · 90 m² · 24 people</option><option value="not-sure">Not sure yet</option>',
   '<option value="" disabled selected>Escolha uma opção</option><option value="Escritório 1">Escritório 1 · 17 m² · 6 pessoas</option><option value="Escritório 3">Escritório 3 · 30 m² · 8 pessoas</option><option value="Escritório 4">Escritório 4 · 40 m² · 12 pessoas</option><option value="Escritórios 3 + 4">Escritórios 3 + 4 · 70 m² · 20 pessoas</option><option value="Premium Team Space">Premium Team Space · 90 m² · 24 pessoas</option><option value="not-sure">Ainda não sei</option>'),
  ('id="q-office-e">Please choose a space.<', 'id="q-office-e">Escolha um espaço.<'),
  ('id="q-size">How many people are on your team?<', 'id="q-size">Quantas pessoas fazem parte da sua equipa?<'),
  ('id="q-size-e">Please add your team size.<', 'id="q-size-e">Indique o número de pessoas da sua equipa.<'),
  ('for="q-date">When would you like to move in?<', 'for="q-date">Quando gostaria de iniciar a utilização do escritório?<'),
  ('id="q-date-e">Please pick a date.<', 'id="q-date-e">Escolha uma data.<'),
  ('for="q-msg">Tell us more about what you\'re looking for <span class="opt">(optional)</span>', 'for="q-msg">Conte-nos um pouco mais sobre o que procura <span class="opt">(opcional)</span>'),
  ('<span>I agree to the <a href="/privacy-policy/">privacy policy</a>.</span>', '<span>Aceito a <a href="/pt/politica-de-privacidade/">política de privacidade</a>.</span>'),
  ('>Please accept to send.<', '>Aceite para poder enviar.<'),
  ('type="submit">Get my quote<', 'type="submit">Pedir a minha proposta<'),
  ('hidden>Thank you. We\'ll get back to you with the best available options and a tailored quote.<',
   'hidden>Obrigado. Entraremos em contacto consigo para apresentar as melhores opções disponíveis e uma proposta ajustada às suas necessidades.<'),

  # ---------- footer (ours; built from the client lines)
  ('>Resvés Cowork · Campo de Ourique, Lisbon<', '>Resvés Cowork · Campo de Ourique, Lisboa<'),
  ('id="ft-title">Your next <span class="tw-hl">chapter</span> <small class="heading-aside">starts</small> here.<',
   'id="ft-title">O seu próximo <span class="tw-hl">capítulo</span> <small class="heading-aside">começa</small> aqui.<'),
  ('<p class="fe__desc">Move in, make yourself at home and get straight to work, with the flexibility of a coworking space and a community that brings people together.</p>',
   '<p class="fe__desc">Entre, sinta-se em casa e comece logo a trabalhar. Desfrute da privacidade de um escritório próprio, com a flexibilidade de um coworking e uma comunidade que aproxima pessoas e ideias.</p>'),
  ('data-open-dialog="visit" data-plan="private-office">Book a visit<svg', 'data-open-dialog="visit" data-plan="private-office">Marque uma visita<svg'),
  ('aria-label="Footer"', 'aria-label="Rodapé"'),
  ('<h2 class="fe__h">Explore</h2>', '<h2 class="fe__h">Explorar</h2>'),
  ('<li><a href="/">Home</a></li>', '<li><a href="/pt/">Início</a></li>'),
  ('<li><a href="/private-offices/" aria-current="page">Private offices</a></li>', '<li><a href="/pt/escritorios-privados/" aria-current="page">Escritórios privados</a></li>'),
  ('<li><a href="/membership/">Memberships</a></li>', '<li><a href="/pt/planos/">Planos</a></li>'),
  ('<li><a href="/the-space/">The space</a></li>', '<li><a href="/pt/o-espaco/">O espaço</a></li>'),
  ('<li><a href="/about/">About &amp; community</a></li>', '<li><a href="/pt/sobre-nos/">Sobre nós</a></li>'),
  ('<h2 class="fe__h">Visit</h2>', '<h2 class="fe__h">Visite-nos</h2>'),
  ('data-acf="hours">Team on site Monday to Friday, 9:00–18:00<', 'data-acf="hours">Equipa no local de segunda a sexta, das 9h00 às 18h00<'),
  ('rel="noopener">Directions</a>', 'rel="noopener">Como chegar</a>'),
  ('<h2 class="fe__h">Contact</h2>', '<h2 class="fe__h">Contacto</h2>'),
  ('<p class="fe__sub">Phone and WhatsApp</p>', '<p class="fe__sub">Telefone e WhatsApp</p>'),
  ('data-to-top>Back to top<', 'data-to-top>Voltar ao topo<'),
  ('<li><a href="/privacy-policy/">Privacy policy</a></li>', '<li><a href="/pt/politica-de-privacidade/">Política de privacidade</a></li>'),

  # ---------- mobile quote bar, WhatsApp, visit dialog (ours)
  ('aria-label="Quick quote"', 'aria-label="Pedido rápido de proposta"'),
  ('<span class="label">Private offices</span><span class="quote-bar__price">From <b>€1,100</b> / office / month + VAT</span>',
   '<span class="label">Escritórios privados</span><span class="quote-bar__price">Desde <b>1.100 €</b> / escritório / mês + IVA</span>'),
  ('<a class="btn btn--primary btn--sm" href="#quote">Request a quote</a>', '<a class="btn btn--primary btn--sm" href="#quote">Peça uma proposta</a>'),
  ('aria-label="Ask on WhatsApp"', 'aria-label="Fale connosco no WhatsApp"'),
  ('<span class="fab-wa__label">Ask on WhatsApp</span>', '<span class="fab-wa__label">Fale connosco no WhatsApp</span>'),
  ('id="visit-title">Book a visit<', 'id="visit-title">Marque uma visita<'),
  ('aria-label="Close"', 'aria-label="Fechar"'),
  ('for="v-email">Email<', 'for="v-email">Email<'),
  ('id="v-email-e">Please add an email.<', 'id="v-email-e">Indique um email.<'),
  ('for="v-date">Preferred day<', 'for="v-date">Dia preferido<'),
  ('id="v-date-e">Pick a day.<', 'id="v-date-e">Escolha um dia.<'),
  ('for="v-time">Preferred time<', 'for="v-time">Hora preferida<'),
  ('id="v-time-e">Pick a time.<', 'id="v-time-e">Escolha uma hora.<'),
  ('for="v-msg">Message <span class="opt">(optional)</span>', 'for="v-msg">Mensagem <span class="opt">(opcional)</span>'),
  ('type="submit">Request visit<', 'type="submit">Pedir visita<'),
  ('data-close>Cancel<', 'data-close>Cancelar<'),
  ('hidden>Thank you. We will confirm your visit by email.<', 'hidden>Obrigado. Vamos confirmar a sua visita por email.<'),
  ('href="/#contact"', 'href="/pt/#contact"'),

  # ---------- paths: the PT page lives one folder down
  ('"../design-system/', '"../../design-system/'),
  ('"assets/', '"../assets/'),
]

def main():
    s = SRC.read_text()
    missing = []
    for en, pt in T:
        if en not in s:
            missing.append(en[:110])
            continue
        s = s.replace(en, pt)
    # image paths (src, srcset, poster, preload, og:image, favicons)
    import re
    s = re.sub(r'(?<=["\s,])img/', '../img/', s)
    if missing:
        sys.exit('EN strings not found (update tools/make_pt.py):\n  ' + '\n  '.join(missing))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(s)
    print('wrote', OUT.relative_to(ROOT))

if __name__ == '__main__':
    main()
