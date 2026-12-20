"""Site copy, EN + PT (user + client point 10, 2026-12-18): more concise, natural and the same in both languages.

One late build step (after pt_tu) that edits the copy of every page in one place:
  · formats: EN prices "€25", PT prices "25 €" (European Portuguese), hours "9:00–18:00" / "9h00–18h00",
    PT "Desde" (not "A partir de"), PT labels in Portuguese ("Planos", "Comodidades");
  · amenity card titles in sentence case, like the offices page ("Central location", "Coffee & tea");
  · long or repeated lines shortened and made to say the same thing in EN and PT.
Only wording changes: no new claims, no facts added or removed. Phrases are replaced whole (longest first).
The offices landing's own copy lives in copy_v3.py and is not touched here.
"""
import re

EN = {
    # home · about: the same thought, said once and the same way
    'Desks for one or for your whole company, plus four private offices for teams who want a central base in Lisbon.':
        'Desks for one or for your whole team, and four private offices in central Lisbon.',
    'A simple design that celebrates natural light and quirky artwork, with small details that promote focus and community.':
        'Simple design, natural light and quirky art, with small details that help you focus.',
    'A simple design that celebrates natural light and quirky artwork, with small details in every corner for focus and community.':
        'Simple design, natural light and quirky art, with small details that help you focus.',
    'We often hear from our members that the energy here feels special. We say it’s because of the people.':
        'Members tell us the energy here feels special. We say it’s the people.',
    'Our purpose is to create a space in which our people feel embraced and safe, giving them the foundation to produce, create, inspire and grow.':
        'A space where people feel welcome and safe, with what they need to work, create and grow.',
    'To create a space where our people feel embraced and safe, with the foundation to produce, create, inspire and grow.':
        'A space where people feel welcome and safe, with what they need to work, create and grow.',
    'A clean but warm space, activities that bring people together in meaningful ways, and simply being good and doing good.':
        'A clean, warm space, activities that bring people together, and simply doing good.',
    # plans
    'Pick the membership that fits you. Looking for something else? Contact us.': 'Pick the plan that fits you. Need something else? Talk to us.',
    'Choose the plan that fits you. Can’t find it? Contact us.': 'Choose the plan that fits you. Can’t find it? Talk to us.',
    'An ergonomic chair comes with it. Bring your monitor or rent one from us.': 'Ergonomic chair included. Bring your monitor or rent one.',
    'Ergonomic chair included. Bring a monitor or rent one.': 'Ergonomic chair included. Bring your monitor or rent one.',
    'Furnished offices with ergonomic chairs and premium worktables, plus the meeting room, phone booths, events and coffee & tea.':
        'Furnished, with ergonomic chairs and premium worktables, plus the meeting room, phone booths, events, coffee and tea.',
    'Furnished offices with ergonomic chairs and premium worktables, plus the meeting room, phone booths, events and coffee &amp; tea.':
        'Furnished, with ergonomic chairs and premium worktables, plus the meeting room, phone booths, events, coffee and tea.',
    'Register your company at our address and receive your mail and parcels.': 'Use our address for your company and get your mail and parcels here.',
    'One time payment (valid for 12 months)': 'One payment, valid for 12 months',
    # amenity titles, sentence case
    '>Central Location<': '>Central location<', '>24/7 Access<': '>24/7 access<',
    '>Meeting Room &amp; Phone Booths<': '>Meeting room &amp; phone booths<', '>Meeting Room & Phone Booths<': '>Meeting room & phone booths<',
    '>Coffee &amp; Tea<': '>Coffee &amp; tea<', '>Coffee & Tea<': '>Coffee & tea<',
    '>Lounge Areas<': '>Lounge areas<', '>Art &amp; Local Culture<': '>Art &amp; local culture<', '>Art & Local Culture<': '>Art & local culture<',
}

PT = {
    'Secretárias individuais ou para toda a empresa, e quatro escritórios privados para equipas que procuram uma base no centro de Lisboa.':
        'Secretárias para uma pessoa ou para toda a equipa, e quatro escritórios privados no centro de Lisboa.',
    'Um design simples que salienta a luz natural e a arte original, com pequenos detalhes que incentivam a produtividade e a comunidade.':
        'Design simples, luz natural e arte original, com pequenos detalhes que ajudam a concentrar.',
    'Um design simples que valoriza a luz natural e a arte original, com pequenos detalhes em cada canto que incentivam a produtividade e a comunidade.':
        'Design simples, luz natural e arte original, com pequenos detalhes que ajudam a concentrar.',
    'Ouvimos bastantes vezes dos nossos membros que a energia do espaço é especial. E nós respondemos sempre — é por causa das pessoas.':
        'Os membros dizem-nos que a energia aqui é especial. Nós dizemos que são as pessoas.',
    'Os membros dizem-nos que a energia do espaço é especial. Nós dizemos que são as pessoas.':
        'Os membros dizem-nos que a energia aqui é especial. Nós dizemos que são as pessoas.',
    'O nosso objetivo é criar um espaço onde as pessoas se sintam acolhidas e seguras, com uma boa base para produzir, criar, inspirar-se e crescer.':
        'Um espaço onde as pessoas se sentem bem-vindas e seguras, com o que precisam para trabalhar, criar e crescer.',
    'Criar um espaço onde as pessoas se sintam acolhidas e seguras, com uma boa base para produzir, criar, inspirar-se e crescer.':
        'Um espaço onde as pessoas se sentem bem-vindas e seguras, com o que precisam para trabalhar, criar e crescer.',
    'Um espaço limpo mas acolhedor, atividades que aproximam as pessoas e, simplesmente, ser bom e fazer bem.':
        'Um espaço limpo e acolhedor, atividades que aproximam as pessoas e, simplesmente, fazer o bem.',
    'Escolhe a membership que mais te convém. Procuras outra coisa? Fala connosco.': 'Escolhe o plano que mais te convém. Precisas de outra coisa? Fala connosco.',
    'Inclui cadeira ergonómica. Traz o teu monitor ou aluga um connosco.': 'Cadeira ergonómica incluída. Traz o teu monitor ou aluga um.',
    'Inclui cadeira ergonómica. Traz o teu monitor ou aluga um.': 'Cadeira ergonómica incluída. Traz o teu monitor ou aluga um.',
    'Escritórios mobilados com cadeiras ergonómicas e mesas premium, mais a sala de reuniões, phone booths, eventos e café & chá.':
        'Mobilados, com cadeiras ergonómicas e mesas premium, mais a sala de reuniões, phone booths, eventos, café e chá.',
    'Escritórios mobilados com cadeiras ergonómicas e mesas premium, mais a sala de reuniões, phone booths, eventos e café &amp; chá.':
        'Mobilados, com cadeiras ergonómicas e mesas premium, mais a sala de reuniões, phone booths, eventos, café e chá.',
    'Espaço à medida para equipas remotas ou híbridas que passam alguns dias ou semanas em Lisboa.': 'Para equipas remotas ou híbridas, por alguns dias ou semanas.',
    'Regista a tua empresa na nossa morada e recebe o teu correio e encomendas.': 'Usa a nossa morada para a tua empresa e recebe aqui o teu correio e encomendas.',
    'Pagamento único (válido por 12 meses)': 'Pagamento único, válido por 12 meses',
    # labels in Portuguese, one word for "from"
    '>Memberships<': '>Planos<', '>Características<': '>Comodidades<',
    '<span>A partir de</span> <b>': '<span>Desde</span> <b>',
    # amenity titles, sentence case (as on the offices page)
    '>Localização Central<': '>Localização central<', '>Sala de Reuniões e Phone Booths<': '>Sala de reuniões e phone booths<',
    '>Café &amp; Chá<': '>Café e chá<', '>Café & Chá<': '>Café e chá<', '>Zonas Lounge<': '>Zonas lounge<', '>Arte e Cultura Local<': '>Arte e cultura local<',
}

_EN = sorted(EN, key=len, reverse=True)
_PT = sorted(PT, key=len, reverse=True)
_BLOCK = re.compile(r'(<script\b.*?</script>|<style\b.*?</style>)', re.S | re.I)
_TEXT = re.compile(r'>([^<]+)<')


def _text(html, fn):
    """apply fn to the text between tags only (never inside script / style)"""
    parts = _BLOCK.split(html)
    for i in range(0, len(parts), 2):
        parts[i] = _TEXT.sub(lambda m: '>' + fn(m.group(1)) + '<', parts[i])
    return ''.join(parts)


def _en_fmt(t):
    t = re.sub(r'(?<![\w€.,])(\d{1,3}(?:,\d{3})*)€', r'€\1', t)       # 25€ → €25, 1,100€ → €1,100
    return t.replace('9h–18h', '9:00–18:00')


def _pt_fmt(t):
    t = re.sub(r'(?<![\w.,])(\d{1,3}(?:\.\d{3})*)\s?€', r'\1 €', t)    # 25€ → 25 €, 1.100€ → 1.100 €
    t = re.sub(r'\bA partir de (?=\d[\d.]*\s?€)', 'Desde ', t)          # prices only ("disponível a partir de janeiro" keeps its meaning)
    return t.replace('9h–18h', '9h00–18h00')


_FZ = re.compile(r'(<h3 class="fz__name">)(.*?)(</h3>)', re.S)


def _sentence(m):
    """The Space · every feature (2026-12-18): sentence case like the offices page ("High speed internet") — the
    first word keeps its capital, the rest go lower case (tags and entities untouched; "24/7" has no letters)"""
    first = [True]
    def word(w):
        t = w.group(0)
        if first[0]:
            first[0] = False
            return t
        return t.lower()
    parts = re.split(r'(<[^>]+>|&[a-z]+;)', m.group(2))
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r"[^\W\d_][\w'’-]*|\d[\w/]*", word, parts[i])
    return m.group(1) + ''.join(parts) + m.group(3)


def apply(html, dest):
    pt = dest.startswith('pt/')
    html = _FZ.sub(_sentence, html)
    for k in (_PT if pt else _EN):
        if k in html:
            html = html.replace(k, (PT if pt else EN)[k])
    fmt = _pt_fmt if pt else _en_fmt
    html = re.sub(r'(<meta\b[^>]*\bcontent=")([^"]*)(")', lambda m: m.group(1) + fmt(m.group(2)) + m.group(3), html)   # descriptions shown in search results
    return _text(html, fmt)
