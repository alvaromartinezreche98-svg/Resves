"""2026-12-24 client answers (email from Resvés to Hossey, reply to docs/CLIENT_QUESTIONS.md 2026-12-22).

Runs after content_audit. Every rule must match at least once in a full build, or the build stops.
  3 notice: dedicated desks 30 days; private offices 90 days' notice for non-renewal, negotiable
  4 bills: electricity + water, fibre + Ethernet, weekly cleaning, shared facilities, portable heater
  5 meeting room: included, shared with dedicated desk members, subject to availability, no daily limit
  6 Premium Team Space: €6,000 + VAT confirmed; ground floor by the entrance, natural light
  7 office personalities: the client's own titles and descriptions (light / floor not stressed)
"""
import pathlib, sys

OFF_EN = lambda p: p.startswith('private-offices/')
OFF_PT = lambda p: p.startswith('pt/escritorios-privados/')
HOME_EN = lambda p: p == 'index.html'
HOME_PT = lambda p: p == 'pt/index.html'
MB_EN = lambda p: p.startswith('membership/')
MB_PT = lambda p: p.startswith('pt/planos/')

D = lambda tag, body='': f'<p class="ofx__desc"><b class="ofx__tagline">{tag}</b>' + (f' {body}' if body else '') + '</p>'

HUBS_EN = [
    ('A private office for a small team.', 'A cosy home for your team',
     'An intimate and welcoming private office for small teams who value focus, comfort and connection. With a generous shared desk, ergonomic seating and a whiteboard for brainstorming, it’s a lovely space to bring ideas to life and grow together.'),
    ('More room to work side by side.', 'A space to focus and connect',
     'A comfortable, thoughtfully arranged private workspace for close-knit teams. It balances focused individual work with everyday collaboration: the privacy of your own office and all the benefits of the Resvés community.'),
    ('Plenty of space for a growing team.', 'Room for your team to grow',
     'A welcoming, spacious private office for growing teams. Its collaborative layout creates a comfortable place where ideas flow, connections develop and your team can make the space its own.'),
    ('Two offices joined, for teams of up to 20.', 'More space, more possibilities',
     'A generous, versatile private workspace that brings larger teams together under one roof. With two large communal desks and comfortable ergonomic seating, it gives you the independence of a private office with the warmth and energy of a coworking community.'),
]
HUBS_PT = [
    ('Um escritório privado para uma equipa pequena.', 'Uma casa acolhedora para a tua equipa',
     'Um escritório privado intimista e acolhedor, para equipas pequenas que valorizam o foco, o conforto e a ligação. Com uma mesa partilhada generosa, cadeiras ergonómicas e um quadro branco para o brainstorming, é o sítio ideal para dar vida às ideias e crescerem juntos.'),
    ('Mais espaço para trabalharem lado a lado.', 'Um espaço para focar e ligar',
     'Um escritório privado confortável e bem pensado para equipas próximas. Equilibra o trabalho individual concentrado com a colaboração do dia a dia: a privacidade do vosso escritório e todas as vantagens da comunidade Resvés.'),
    ('Espaço de sobra para uma equipa a crescer.', 'Espaço para a tua equipa crescer',
     'Um escritório privado acolhedor e espaçoso, para equipas em crescimento. A disposição colaborativa cria um ambiente confortável onde as ideias fluem, as ligações crescem e a equipa faz do espaço o seu.'),
    ('Dois escritórios juntos, para equipas até 20 pessoas.', 'Mais espaço, mais possibilidades',
     'Um espaço de trabalho privado, amplo e versátil, que junta equipas maiores sob o mesmo teto. Com duas grandes mesas comuns e cadeiras ergonómicas confortáveis, dá-te a independência de um escritório privado com o calor e a energia de uma comunidade de coworking.'),
]

RULES = []
for old, tag, body in HUBS_EN:
    RULES.append((OFF_EN, f'<p class="ofx__desc">{old}</p>', D(tag, body)))
    RULES.append((HOME_EN, f'>{old}<', f'>{tag}.<'))
for old, tag, body in HUBS_PT:
    RULES.append((OFF_PT, f'<p class="ofx__desc">{old}</p>', D(tag, body)))
    RULES.append((HOME_PT, f'>{old}<', f'>{tag}.<'))

RULES += [
    # 6 · Premium Team Space: ground floor, by the entrance, natural light; price confirmed
    (OFF_EN, 'An open-plan area on the upper floor, by the entrance, with plenty of natural light. Rented as a whole to one company or team.',
             '<b class="ofx__tagline">Your team’s own home at Resvés.</b> A welcoming workspace filled with natural light, on the ground floor by the entrance. For companies looking for more than a traditional office: comfort, flexibility and character, a working environment your team makes its own, still connected to the whole Resvés community.'),
    (OFF_PT, 'Uma área em open space no piso de cima, junto à entrada, com muita luz natural. Arrenda-se inteira a uma só empresa ou equipa.',
             '<b class="ofx__tagline">A casa da tua equipa no Resvés.</b> Um espaço de trabalho acolhedor e cheio de luz natural, no rés-do-chão, junto à entrada. Para empresas que procuram mais do que um escritório tradicional: conforto, flexibilidade e carácter, um ambiente de trabalho que a tua equipa faz seu, sempre ligada a toda a comunidade Resvés.'),
    (HOME_EN, 'An open-plan area on the upper floor, by the entrance, with plenty of natural light.', 'Your team’s own home at Resvés: on the ground floor, by the entrance, filled with natural light.'),
    (HOME_PT, 'Uma área em open space no piso de cima, junto à entrada, com muita luz natural.', 'A casa da tua equipa no Resvés: no rés-do-chão, junto à entrada, cheia de luz natural.'),
    (OFF_EN, ' · Upper floor', ' · Ground floor'),
    (OFF_PT, ' · Piso de cima', ' · Rés-do-chão'),
    (OFF_EN, 'Indicative price', 'Monthly price'),
    (OFF_PT, 'Preço indicativo', 'Preço mensal'),
    # 4 · what's included in an office
    (OFF_EN, '>High-speed internet.<', '>Fibre internet and Ethernet.<'),
    (OFF_PT, '>Internet rápida.<', '>Internet por fibra e Ethernet.<'),
    (OFF_EN, '>Cleaning.<', '>Weekly cleaning.<'),
    (OFF_PT, '>Limpeza.<', '>Limpeza semanal.<'),
    (OFF_EN, 'fibre internet, cleaning, coffee and tea,', 'fibre internet and Ethernet, weekly cleaning, electricity and water, a portable heater, coffee and tea,'),
    (OFF_PT, 'internet por fibra, limpeza, café e chá,', 'internet por fibra e Ethernet, limpeza semanal, eletricidade e água, um aquecedor portátil, café e chá,'),
    # 5 · meeting room: no daily limit
    (OFF_EN, 'Yes. Each office includes up to 3 hours a day in the meeting room, subject to availability.',
             'Yes. Meeting room access is included: you share it with our dedicated desk members and book it subject to availability.'),
    (OFF_PT, 'Sim. Cada escritório inclui até 3 horas por dia na sala de reuniões, conforme a disponibilidade.',
             'Sim. O acesso à sala de reuniões está incluído: partilhas a sala com os membros de secretária dedicada e reservas conforme a disponibilidade.'),
    # 3 · notice: offices 90 days (negotiable), dedicated desks 30 days
    (OFF_EN, 'What are the contract terms, minimum stay and deposit?', 'What are the contract terms: minimum stay, notice and deposit?'),
    (OFF_PT, 'Como funciona o contrato: permanência mínima e caução?', 'Como funciona o contrato: permanência mínima, pré-aviso e caução?'),
    (OFF_EN, 'A deposit of two months’ rent is paid at the start.',
             'A deposit of two months’ rent is paid at the start. To leave, give 90 days’ notice before your agreement renews; we’re happy to adapt this to your company’s needs. (Dedicated desks: 30 days’ notice.)'),
    (OFF_PT, 'No início pagas uma caução de dois meses de renda.',
             'No início pagas uma caução de dois meses de renda. Para saíres, avisa com 90 dias de antecedência antes da renovação; podemos ajustar este prazo às necessidades da tua empresa. (Secretárias dedicadas: 30 dias de pré-aviso.)'),
    (MB_EN, 'Ergonomic chair included. Bring your monitor or rent one.', 'Ergonomic chair included. Bring your monitor or rent one. 30 days’ notice to leave.'),
    (MB_PT, 'Cadeira ergonómica incluída. Traz o teu monitor ou aluga um.', 'Cadeira ergonómica incluída. Traz o teu monitor ou aluga um. Pré-aviso de 30 dias para saíres.'),
    (MB_EN, 'plus the meeting room, phone booths, events, coffee and tea.', 'plus the meeting room, phone booths, events, coffee and tea. 90 days’ notice, adaptable to your team.'),
    (MB_PT, 'e ainda a sala de reuniões, phone booths, eventos, café e chá.', 'e ainda a sala de reuniões, phone booths, eventos, café e chá. Pré-aviso de 90 dias, ajustável à tua equipa.'),
    # 6 · €6,000 confirmed → the structured data (Google) gets it too: price ranges + the Team Space offer
    (lambda p: True, '"priceRange": "€25–€3,100 + VAT"', '"priceRange": "€25–€6,000 + VAT"'),
    (lambda p: True, '"priceRange": "25 €–3.100 € + IVA"', '"priceRange": "25 €–6.000 € + IVA"'),
    (OFF_EN, '"priceRange": "€1,100–€3,100 / month + VAT"', '"priceRange": "€1,100–€6,000 / month + VAT"'),
    (OFF_PT, '"priceRange": "1.100 €–3.100 € / mês + IVA"', '"priceRange": "1.100 €–6.000 € / mês + IVA"'),
    (OFF_EN, '"description": "Private office, 70 m²"}}]}', '"description": "Private office, 70 m²"}}, {"@type": "Offer", "name": "Premium Team Space", "priceSpecification": {"@type": "UnitPriceSpecification", "price": 6000, "priceCurrency": "EUR", "unitText": "MONTH", "valueAddedTaxIncluded": false}, "itemOffered": {"@type": "Service", "name": "Premium Team Space", "description": "Team space for up to 24 people, approx. 90 m², ground floor"}}]}'),
    (OFF_PT, '"description": "Escritório privado, 70 m²"}}]}', '"description": "Escritório privado, 70 m²"}}, {"@type": "Offer", "name": "Premium Team Space", "priceSpecification": {"@type": "UnitPriceSpecification", "price": 6000, "priceCurrency": "EUR", "unitText": "MONTH", "valueAddedTaxIncluded": false}, "itemOffered": {"@type": "Service", "name": "Premium Team Space", "description": "Espaço de equipa até 24 pessoas, cerca de 90 m², rés-do-chão"}}]}'),
]


def apply(out, strict=True):
    out = pathlib.Path(out)
    hits = [0] * len(RULES)
    for f in sorted(out.rglob('*.html')):
        rel = f.relative_to(out).as_posix()
        if '-v1' in rel or '-v2' in rel:
            continue
        html = new = f.read_text()
        for i, (where, old, rep) in enumerate(RULES):
            if where(rel) and old in new:
                hits[i] += new.count(old)
                new = new.replace(old, rep)
        if new != html:
            f.write_text(new)
    missed = [RULES[i][1][:90] for i, n in enumerate(hits) if not n]
    if missed and strict:
        sys.exit('client_answers: rule(s) matched nothing:\n  ' + '\n  '.join(missed))
    print(f'client_answers: {sum(hits)} replacements')
