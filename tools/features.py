"""v260 What's included (offices EN + PT): the 15 features in three groups of five, each with a monoline icon drawn
on a cream circle (ref warszawskiul.com, same hand as the section 02 desk drawing).

Build side (run by tools/stage.py after short_copy): the 15 list items are taken in their order, re-dealt 5 / 5 / 5
into the three stages, and each raster icon (<svg><use href="#wi-…">, the client's webp family) is replaced by an
inline line icon whose paths carry pathLength="1", so landing.css can draw them stroke by stroke when their stage
becomes current. The text of every item is untouched (short copy, "to confirm" marks kept).
"""
import re

PAGES = {'private-offices/index.html': 'en', 'pt/escritorios-privados/index.html': 'pt'}

TITLES = {'en': ['Your office', 'Beyond your office', 'Support &amp; community'],
          'pt': ['O seu escritório', 'Além do escritório', 'Apoio e comunidade']}

# 48 × 48, drawn at stroke 2 in the CSS; one path per stroke (they draw one after another)
ICONS = {
    'wi-desk':     ['M2 27h25M5 27v15M24 27v15', 'M7 12h15v10H7zM14.5 22v5', 'M35 10h9a3 3 0 0 1 3 3v11H32V13a3 3 0 0 1 3-3z', 'M30 26h19v4H30zM39.5 30v7M32 43l7.5-6 7.5 6'],
    'wi-layout':   ['M8 8h13v13H8z', 'M27 8h13v13H27z', 'M8 27h13v13H8z', 'M27 27h13v13H27z'],
    'wi-wifi':     ['M7 18a24 24 0 0 1 34 0', 'M13 25a15 15 0 0 1 22 0', 'M19 32a7 7 0 0 1 10 0', 'M24 38v.5'],
    'wi-bolt':     ['M16 9C11 17 8 21 8 26a8 8 0 0 0 16 0c0-5-3-9-8-17z', 'M34 7l-7 15h9l-6 17'],
    'wi-clean':    ['M16 21h13l2 19H14z', 'M19 21v-6h8l5 5', 'M35 11h4M35 16h5M35 21h4'],
    'wi-clock':    ['M24 7a17 17 0 1 0 .01 0', 'M24 13v11l7 5'],
    'wi-coffee':   ['M9 20h23v10a9 9 0 0 1-9 9h-5a9 9 0 0 1-9-9z', 'M32 23h3a4 4 0 0 1 0 8h-3', 'M16 8c-2 3 2 5 0 8M24 8c-2 3 2 5 0 8'],
    'wi-users':    ['M17 13a5 5 0 1 0 .01 0', 'M31 13a5 5 0 1 0 .01 0', 'M7 38c0-6 4-11 10-11s10 5 10 11', 'M24 30c2-2 4-3 7-3 6 0 10 5 10 11'],
    'wi-phone':    ['M14 8h6l3 8-4 3a20 20 0 0 0 10 10l3-4 8 3v6a3 3 0 0 1-3 3A30 30 0 0 1 11 11a3 3 0 0 1 3-3z'],
    'wi-print':    ['M14 18V8h20v10', 'M14 32H8a2 2 0 0 1-2-2V20a2 2 0 0 1 2-2h32a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2h-6', 'M14 27h20v13H14z'],
    'wi-support':  ['M9 28v-4a15 15 0 0 1 30 0v4', 'M7 27h6v10H7zM35 27h6v10h-6z', 'M38 37c0 4-4 6-9 6h-3'],
    'wi-mail':     ['M6 13h36v23H6z', 'M6 14l18 14 18-14'],
    'wi-calendar': ['M7 12h34v29H7z', 'M7 20h34', 'M16 7v9M32 7v9', 'M14 28h5M22 28h5M30 28h4M14 34h5M22 34h5'],
    'wi-globe':    ['M24 7a17 17 0 1 0 .01 0', 'M7 24h34', 'M24 7c-6 5-6 29 0 34M24 7c6 5 6 29 0 34'],
    'wi-tag':      ['M7 7h16l18 18-16 16L7 23z', 'M15 15a2.5 2.5 0 1 0 .01 0'],
    # v281 the Location list
    'wi-metro':    ['M15 7h18a5 5 0 0 1 5 5v18a5 5 0 0 1-5 5H15a5 5 0 0 1-5-5V12a5 5 0 0 1 5-5z', 'M10 21h28', 'M17 28h.01M31 28h.01', 'M17 35l-5 7M31 35l5 7'],
    'wi-pin':      ['M24 43S11 31 11 20a13 13 0 0 1 26 0c0 11-13 23-13 23z', 'M24 15a5 5 0 1 0 .01 0'],
    # v329 the Features page path: the client's remaining features in the same monoline family
    'wi-sofa':     ['M11 24v-6a4 4 0 0 1 4-4h18a4 4 0 0 1 4 4v6', 'M6 24a3 3 0 0 1 6 0v4h24v-4a3 3 0 0 1 6 0v10H6z', 'M10 34v5M38 34v5'],
    'wi-dog':      ['M14 22c0-7 4.5-12 10-12s10 5 10 12v6c0 6-4.5 10-10 10s-10-4-10-10z', 'M15.5 14.5C11 12 6.5 14 5.5 19c-.8 4.2 1.2 9 4.3 9.8 2 .5 3.7-1.3 4.2-4', 'M32.5 14.5C37 12 41.5 14 42.5 19c.8 4.2-1.2 9-4.3 9.8-2 .5-3.7-1.3-4.2-4', 'M19.5 22.5h.01M28.5 22.5h.01', 'M24 28.8c-1.7 0-3-.8-3-1.9s1.3-1.6 3-1.6 3 .5 3 1.6-1.3 1.9-3 1.9zM24 28.8v2.2c0 1.4-1.2 2.3-2.8 2.3M24 31c0 1.4 1.2 2.3 2.8 2.3', 'M22.6 33.6c0 2 .6 3.1 1.4 3.1s1.4-1.1 1.4-3.1'],
    'wi-frame':    ['M8 10h32v28H8z', 'M8 32l9-9 7 7 5-5 11 10', 'M31 15a3 3 0 1 0 .01 0'],
    'wi-locker':   ['M10 6h28v36H10z', 'M24 6v36', 'M17 14h3M28 14h3', 'M18 24v4M30 24v4'],
    'wi-smile':    ['M24 7a17 17 0 1 0 .01 0', 'M18 20h.01M30 20h.01', 'M16 28c4 5 12 5 16 0'],
    'wi-calm':     ['M24 8a4.5 4.5 0 1 0 .01 0', 'M24 17.5v11', 'M13 26c4.5 0 7-4.5 11-4.5s6.5 4.5 11 4.5', 'M10 37c5-5 9-6.5 14-6.5s9 1.5 14 6.5c-5 2-9 2.5-14 2.5s-9-.5-14-2.5z', 'M7 15l1.5-3M41 15l-1.5-3M4 21h3M44 21h-3'],
    'wi-window':   ['M12 42V24a12 12 0 0 1 24 0v18z', 'M24 12v30M12 30h24', 'M6 42h36', 'M42 9a3 3 0 1 0 .01 0', 'M42 2v2M47 9h-2M45.5 5.5l-1.4 1.4'],
    'wi-leaf':     ['M10 38C10 20 22 10 40 8c-2 18-12 30-30 30z', 'M10 38L28 20'],
    'wi-meet':     ['M6 9h24v16H15l-6 6v-6H6z', 'M34 17h8v15h-3v5l-5-5H21v-4'],
    'wi-parking':  ['M13 7h22a6 6 0 0 1 6 6v22a6 6 0 0 1-6 6H13a6 6 0 0 1-6-6V13a6 6 0 0 1 6-6z', 'M19 34V14h7a6 6 0 0 1 0 12h-7'],
}

# v274: shorter labels (one idea each, two short lines at most). "To confirm" marks stay around them.
LABELS = {'en': [('Furnished office, ready to move in.', 'Furnished, ready to move in.'), ('Flexible layout for your team.', 'Flexible layout.'),
                 ('Water and electricity included.', 'Water and electricity.'), ('Shared kitchen with free coffee, tea and fruit.', 'Free coffee, tea and fruit.'),
                 ('Shared coworking areas.', 'Coworking areas.'), ('Meeting room and phone booths.', 'Meeting room and booths.'),
                 ('Printer and scanner credits.', 'Print and scan credits.'), ('Business address and mail handling.', 'Business address and mail.'),
                 ('Workshops, events and community gatherings.', 'Workshops and events.'),
                 ('An international network of entrepreneurs and creatives.', 'An international network.'),
                 ('Perks and discounts from local partners.', 'Local partner perks.')],
          'pt': [('Escritório mobilado e pronto a utilizar.', 'Mobilado e pronto a usar.'), ('Layout adaptável à sua equipa.', 'Layout adaptável.'),
                 ('Água e eletricidade incluídas.', 'Água e eletricidade.'), ('Acesso ao edifício 24 horas por dia, 7 dias por semana.', 'Acesso ao edifício 24/7.'),
                 ('Cozinha partilhada com café, chá e fruta de cortesia.', 'Café, chá e fruta de cortesia.'), ('Áreas comuns de coworking.', 'Áreas de coworking.'),
                 ('Sala de reunião e cabines telefónicas.', 'Sala de reunião e cabines.'), ('Créditos de impressão e digitalização.', 'Créditos de impressão.'),
                 ('Apoio da nossa equipa no dia a dia.', 'Apoio da equipa no local.'), ('Morada para sede e gestão de correspondência.', 'Morada e correspondência.'),
                 ('Workshops, eventos e encontros da comunidade.', 'Workshops e eventos.'), ('Uma rede internacional de empreendedores e criativos.', 'Uma rede internacional.'),
                 ('Vantagens e descontos em parceiros locais.', 'Descontos em parceiros locais.')]}


def icon(key):
    """v272: both forms — the site's icon (<use>, shown in the lists) and a monoline drawing (.wi__line, shown in the
    desktop features view, where it is drawn stroke by stroke and then keeps a small looping motion, like a gif)."""
    paths = ''.join(f'<path pathLength="1" style="--pj:{j}" d="{d}"/>' for j, d in enumerate(ICONS[key]))
    return (f'<span class="wi__icon" data-ic="{key}" aria-hidden="true">'
            f'<svg class="wi__ic" aria-hidden="true" focusable="false"><use href="#{key}"/></svg>'
            f'<svg class="wi__line" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5" '
            f'stroke-linecap="round" stroke-linejoin="round" focusable="false">{paths}</svg></span>')


def location(html):
    """v281: the four Location points get the same drawn line icons as the features (stacked list, no carousel)."""
    m = re.search(r'<ul class="og__list"[^>]*>.*?</ul>', html, re.S)
    if not m:
        return html
    n = [0]

    def li(mm):
        k = n[0]; n[0] += 1
        return f'<li data-og-card style="--k:{k}">'
    ul = re.sub(r'<li data-og-card>', li, m.group(0))
    ul = re.sub(r'<svg class="og__ic" aria-hidden="true"><use href="#(wi-[a-z]+)"/></svg>', lambda mm: icon(mm.group(1)), ul)
    return html[:m.start()] + ul + html[m.end():]


def apply(html, dest):
    lang = PAGES.get(dest)
    if not lang:
        return html
    html = location(html)
    i = html.find('id="included"')
    j = html.find('class="po2"', i)
    if i < 0 or j < 0:
        return html
    block = html[i:j]
    items = re.findall(r'<li style="--k:\d+">.*?</li>', block, re.S)
    if len(items) != 15:
        raise SystemExit(f'features: expected 15 items on {dest}, found {len(items)}')
    fresh = []
    for it in items:
        key = re.search(r'href="#(wi-[a-z]+)"', it).group(1)
        body = re.sub(r'<svg class="wi__ic"[^>]*>.*?</svg>', icon(key), it, count=1, flags=re.S)
        fresh.append(body)
    groups = [fresh[0:5], fresh[5:10], fresh[10:15]]
    n = [0]

    def deal(m):
        g = groups[n[0]]; n[0] += 1
        lis = [re.sub(r'style="--k:\d+"', f'style="--k:{k}"', li, count=1) for k, li in enumerate(g)]
        return m.group(1) + ''.join(lis) + '</ul>'
    block = re.sub(r'(<ul class="wi__list">).*?</ul>', deal, block, flags=re.S)
    for k, t in enumerate(TITLES[lang]):
        block = re.sub(rf'(<h3 id="wi-g0{k + 1}"[^>]*>).*?(</h3>)', lambda m: m.group(1) + t + m.group(2), block, count=1, flags=re.S)
    for a, b in LABELS[lang]:
        if f'>{a}<' not in block:
            raise SystemExit(f'features: label not found on {dest}: {a}')
        block = block.replace(f'>{a}<', f'>{b}<')
    return html[:i] + block + html[j:]
