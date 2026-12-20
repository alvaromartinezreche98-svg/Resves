"""Offices landings · final copy pass (client brief, 2026-12-15): PT addresses the reader as "tu" (the live site's
friendly, informal tone; replaces the 2026-12-01 formal decision for this landing), European Portuguese that doesn't
read as a translation, and shorter EN + PT. Run by tools/stage.py on the two offices landings, after cta_v2.

Copy that the newer generators own is edited at its source (hero_merge TXT/OFX/TQ/FAQ2, landing_v2 TXT, cta_v2 T).
This pass covers what older build steps write (make_pt, short_copy, content_fix, quote_dialog…), as exact
replacements; every one must hit, or the build stops (so a copy change upstream can't silently undo it).
"""
import re

PAGES = {'private-offices/index.html': 'en', 'pt/escritorios-privados/index.html': 'pt'}

PT = [
    # head / share
    ('Peça a sua proposta.', 'Marca uma visita.'),
    ('content="O seu próximo escritório em Lisboa | Resvés Cowork"', 'content="O teu próximo escritório em Lisboa | Resvés Cowork"'),
    ('content="Um espaço privado para a sua equipa. Tratamos de todo o resto.', 'content="O escritório da tua equipa, pronto desde o primeiro dia. Do resto tratamos nós.'),
    # calls everywhere (header, hero, cards, pop-ups)
    ('Marque uma visita', 'Marca uma visita'),
    ('Peça uma proposta', 'Pede uma proposta'),
    ('Fale connosco no WhatsApp', 'Fala connosco no WhatsApp'),
    # What's included
    ('Tudo incluído · Pronto a utilizar', 'Tudo incluído · Pronto desde o primeiro dia'),
    ('<small class="heading-aside">O seu</small> <span class="tw-hl">escritório.</span>', '<small class="heading-aside">O teu</small> <span class="tw-hl">escritório.</span>'),
    ('<em>Pronto <small class="heading-aside">a recebê-lo.</small></em>', '<em>Pronto <small class="heading-aside">quando estiveres.</small></em>'),
    ('O essencial já está pronto, para que se concentre no seu negócio.', 'O essencial já está tratado, para te concentrares no teu negócio.'),
    ('>O seu escritório</h3>', '>O teu escritório</h3>'),
    ('>Além do escritório<', '>Para lá do escritório<'),
    ('<span class="wi__t">Layout adaptável.</span>', '<span class="wi__t">Decora o escritório à tua maneira.</span>'),
    ('Internet de alta velocidade.', 'Internet rápida.'),
    ('<span class="tbc" title="To confirm with the client: answers say electricity only">Água e eletricidade.</span>', '<span class="tbc" title="To confirm with the client: A and B differ">Eletricidade e aquecimento.</span>'),
    ('<span class="tbc" title="To confirm with the client: answers say cleaning, not daily">Limpeza diária.</span>', 'Limpeza.'),
    ('<span class="tbc" title="To confirm with the client: answer B says coffee and tea only">Café, chá e fruta de cortesia.</span>', 'Café e chá grátis.'),
    ('<span class="wi__t">Créditos de impressão.</span>', '<span class="wi__t">Impressão.</span>'),
    ('<span class="wi__t">Descontos em parceiros locais.</span>', '<span class="wi__t">Sem contratos com fornecedores.</span>'),
    ('<span class="wi__t">Uma rede internacional.</span>', '<span class="wi__t">Uma comunidade internacional.</span>'),
    ('Tudo o que precisa para trabalhar e crescer.', 'Um único preço mensal, nada para montar ou gerir.'),
    ('Sala de reunião e cabines.', 'Sala de reuniões e cabines.'),
    ('Apoio da equipa no local.', 'A equipa do Resvés sempre por perto.'),
    ('Morada e correspondência.', 'Morada fiscal e correio.'),
    # Location
    ('Lisboa central · Fácil acesso', 'Centro de Lisboa · Bons acessos'),
    ('<span class="og__ln">Trabalhe <small class="heading-aside">no</small></span>', '<span class="og__ln">Trabalha <small class="heading-aside">no</small></span>'),
    ('Cafés, restaurantes e espaços verdes a poucos minutos.', 'Cafés, restaurantes e jardins a dois passos.'),
    ('A 5 minutos a pé da estação de metro do Rato.', 'A 5 minutos a pé do metro do Rato.'),
    ('A poucos passos de cafés e restaurantes.', 'A dois passos de cafés e restaurantes.'),
    ('Próximo do Jardim da Estrela e do Mercado de Campo de Ourique.', 'Perto do Jardim da Estrela e do Mercado de Campo de Ourique.'),
    ('Estacionamento nas imediações.', 'Estacionamento perto.'),
    ('>Visite-nos<', '>Visita-nos<'),
    # FAQ
    ('<span class="eyebrow__title">Informações úteis</span>', '<span class="eyebrow__title">Bom saber</span>'),
    ('<small class="heading-aside">o que precisa de</small>', '<small class="heading-aside">o que precisas de</small>'),
    ('É possível visitar os escritórios antes de tomar uma decisão?', 'Podemos visitar os escritórios antes de decidir?'),
    ('Claro! Teremos todo o gosto em mostrar-lhe o espaço.', 'Claro! Vem conhecer o espaço.'),
    # Quote section + forms
    ('O seu próximo capítulo começa aqui', 'O teu próximo capítulo começa aqui'),
    ('<span class="qm__l1"><span>Encontremos um novo espaço</span></span> <span class="qm__l2"><span><small class="heading-aside">para a sua</small> <span class="tw-hl">equipa.</span></span></span>',
     '<span class="qm__l1"><span>Vamos encontrar a nova casa</span></span> <span class="qm__l2"><span><small class="heading-aside">da tua</small> <span class="tw-hl">equipa.</span></span></span>'),
    ('O seu próximo escritório em Lisboa está <mark class="mk">mais perto do que imagina</mark>.', 'O teu próximo escritório em Lisboa está <mark class="mk">mais perto do que imaginas</mark>.'),
    ('Fale-nos da sua equipa. Respondemos com as melhores opções e uma proposta à medida.', 'Fala-nos da tua equipa. Respondemos com as melhores opções e uma proposta à medida.'),
    ('Aceite para poder enviar.', 'Aceita para enviar.'),
    ('Aceite para enviar.', 'Aceita para enviar.'),
    ('Obrigado. Entraremos em contacto consigo para apresentar as melhores opções disponíveis e uma proposta ajustada às suas necessidades.',
     'Obrigado! Vamos responder-te com as melhores opções e uma proposta à medida.'),
    ('Obrigado. Confirmamos a sua visita por email.', 'Obrigado! Confirmamos a tua visita por email.'),
    # content/UX pass (2026-12-16): location lead says something, the paragraph no longer repeats the points
    ('<span class="ln wi__half wi__half--a"><span><small class="heading-aside">O teu</small> <span class="tw-hl">escritório.</span></span></span> <span class="ln wi__half wi__half--b"><em>Pronto <small class="heading-aside">quando estiveres.</small></em></span>',
     '<span class="ln wi__half wi__half--a"><span>Só falta a tua <span class="tw-hl">equipa.</span></span></span>'),
    ('>Uma boa localização faz toda a diferença.<', '>Um bairro aonde a tua equipa vai gostar de vir todos os dias.<'),
    (' Cafés, restaurantes e jardins a dois passos.</p>', '</p>'),
]
EN = [
    ('Thank you. We will confirm your visit by email.', "Thank you! We'll confirm your visit by email."),
    ('Ask on WhatsApp', 'Chat on WhatsApp'),
    ('From €1,100 / office / month + VAT, with 24/7 access. Get your quote.', 'From €1,100 / office / month + VAT, with 24/7 access. Book a visit.'),
    ('<span class="wi__t">Flexible layout.</span>', '<span class="wi__t">Free to decorate your way.</span>'),
    ('<span class="tbc" title="To confirm with the client: answers say electricity only">Water and electricity.</span>', '<span class="tbc" title="To confirm with the client: A and B differ">Electricity and heating.</span>'),
    ('<span class="tbc" title="To confirm with the client: answers say cleaning, not daily">Daily cleaning.</span>', 'Cleaning.'),
    ('<span class="tbc" title="To confirm with the client: answer B says coffee and tea only">Free coffee, tea and fruit.</span>', 'Free coffee and tea.'),
    ('<span class="wi__t">Print and scan credits.</span>', '<span class="wi__t">Printing.</span>'),
    ('<span class="wi__t">Local partner perks.</span>', '<span class="wi__t">No supplier contracts.</span>'),
    ('<span class="wi__t">An international network.</span>', '<span class="wi__t">An international community.</span>'),
    ('Everything you need to work and grow.', 'One monthly price, nothing to set up or manage.'),
    ("Absolutely! We'd be happy to show you around.", 'Absolutely! Come and see the space.'),
    ("Thank you. We'll get back to you with the best available options and a tailored quote.", "Thank you! We'll reply with the best options and a tailored quote."),
    # content/UX pass (2026-12-16)
    # What's included title: shorter, a benefit, no echo of the eyebrow (user, 2026-12-16)
    ('<span class="ln wi__half wi__half--a"><span><small class="heading-aside">Your</small> <span class="tw-hl">office.</span></span></span> <span class="ln wi__half wi__half--b"><em>Ready <small class="heading-aside">when you are.</small></em></span>',
     '<span class="ln wi__half wi__half--a"><span>Just bring your <span class="tw-hl">team.</span></span></span>'),
    ('>A great location makes all the difference.<', '>A neighbourhood your team will enjoy coming to every day.<'),
    (' Cafés, restaurants and green spaces are just around the corner.</p>', '</p>'),
]


def apply(html, dest):
    lang = PAGES.get(dest)
    if not lang:
        return html
    miss = []
    for a, b in (PT if lang == 'pt' else EN):
        if a not in html:
            miss.append(a[:80])
        html = html.replace(a, b)
    if miss:
        raise SystemExit(f'copy_v3: not found on {dest}: {miss}')
    # the sign-off line under the quote copy was desktop-only; it goes on every width (shorter, same on both)
    html = re.sub(r'\s*<p class="qm__sign[^"]*"[^>]*>.*?</p>', '', html, count=1, flags=re.S)
    # What's included: the extra line under the description showed on phones only and repeated it — gone everywhere
    html = re.sub(r'\s*<p class="wi__text[^"]*"[^>]*data-acf="included_text">.*?</p>', '', html, count=1, flags=re.S)
    return html
