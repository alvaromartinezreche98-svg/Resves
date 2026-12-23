"""2026-12-22 content audit (site vs client email, questionnaires A/B, START HERE, copy doc).

Last pass over every staged page (after concept_v2.finish), so earlier steps can't undo it. Only fixes that
need no new client data: unconfirmed claims out, internal "to confirm" notes out, sourced facts stated,
one naming/wording per thing, PT "tu" leftovers. Every rule must match at least once or the build stops.
Open items for the client: docs/CLIENT_QUESTIONS.md (2026-12-22 section).
"""
import pathlib, re, sys

PT = lambda p: p.startswith('pt/') or p == '404.html'
EN = lambda p: not p.startswith('pt/')
ANY = lambda p: True


def _words(text, start):
    """the homepage hero line: one <span class="sw"> per word (the word-by-word entrance)"""
    return ' '.join(f'<span class="sw" style="--wi:{start + i}">{w}</span>' for i, w in enumerate(text.split()))


# (where, old, new) — plain string replacements
RULES = [
    # 1 · offices: utilities differ between A and B → swap for a confirmed item (A + B: ergonomic chairs)
    (EN, '<span class="tbc" title="To confirm with the client: A and B differ">Electricity and heating.</span>', 'Ergonomic chairs.'),
    (EN, 'data-ic="wi-bolt" aria-hidden="true"><svg class="wi__ic" aria-hidden="true" focusable="false"><use href="#wi-bolt"/></svg><svg class="wi__line" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" focusable="false"><path pathLength="1" style="--pj:0" d="M16 9C11 17 8 21 8 26a8 8 0 0 0 16 0c0-5-3-9-8-17z"/><path pathLength="1" style="--pj:1" d="M34 7l-7 15h9l-6 17"/></svg></span><span class="wi__t">Ergonomic chairs.', 'data-ic="wi-chair" aria-hidden="true"><svg class="wi__ic" aria-hidden="true" focusable="false"><use href="#wi-chair"/></svg><svg class="wi__line" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" focusable="false"><path pathLength="1" style="--pj:0" d="M17 6h14a3 3 0 0 1 3 3v14H14V9a3 3 0 0 1 3-3z"/><path pathLength="1" style="--pj:1" d="M11 23h26v5H11zM24 28v8M15 42l9-6 9 6"/></svg></span><span class="wi__t">Ergonomic chairs.'),   # the item's icon: a chair, not the utilities bolt
    (PT, '<span class="tbc" title="To confirm with the client: A and B differ">Eletricidade e aquecimento.</span>', 'Cadeiras ergonómicas.'),
    (PT, 'data-ic="wi-bolt" aria-hidden="true"><svg class="wi__ic" aria-hidden="true" focusable="false"><use href="#wi-bolt"/></svg><svg class="wi__line" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" focusable="false"><path pathLength="1" style="--pj:0" d="M16 9C11 17 8 21 8 26a8 8 0 0 0 16 0c0-5-3-9-8-17z"/><path pathLength="1" style="--pj:1" d="M34 7l-7 15h9l-6 17"/></svg></span><span class="wi__t">Cadeiras ergonómicas.', 'data-ic="wi-chair" aria-hidden="true"><svg class="wi__ic" aria-hidden="true" focusable="false"><use href="#wi-chair"/></svg><svg class="wi__line" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" focusable="false"><path pathLength="1" style="--pj:0" d="M17 6h14a3 3 0 0 1 3 3v14H14V9a3 3 0 0 1 3-3z"/><path pathLength="1" style="--pj:1" d="M11 23h26v5H11zM24 28v8M15 42l9-6 9 6"/></svg></span><span class="wi__t">Cadeiras ergonómicas.'),
    (EN, ' To leave, you give <span class="tbc" title="To confirm with the client: notice period, 1 month (A) or 2 months (B)">one month’s</span> notice.', ''),
    (PT, ' Para saíres, basta avisares com <span class="tbc" title="To confirm with the client: pré-aviso, 1 mês (A) ou 2 meses (B)">um mês</span> de antecedência.', ''),
    (EN, 'cleaning, <span class="tbc" title="To confirm with the client: utilities, A and B differ">electricity and heating</span>, coffee', 'cleaning, coffee'),
    (PT, 'limpeza, <span class="tbc" title="To confirm with the client: despesas, A e B diferem">eletricidade e aquecimento</span>, café', 'limpeza, café'),
    # meeting room 3 h/day per office: confirmed by A and B → the note goes, the fact stays (and the blog says the same)
    (EN, 'Four private offices for teams, furnished and ready, from six to twenty people (offices 3 and 4 can be joined). Meeting room hours are included.',
         'Four private offices for teams, furnished and ready, from six to twenty people (offices 3 and 4 can be joined). Each office includes up to 3 hours a day in the meeting room, subject to availability.'),
    (PT, 'As horas de sala de reuniões estão incluídas.', 'Cada escritório inclui até 3 horas por dia na sala de reuniões, conforme a disponibilidade.'),
    # the chair icon for the sprite (phones draw the sprite copy)
    (ANY, '<symbol id="wi-desk" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="15" y="8" width="18" height="12" rx="2"/><path d="M24 20v4M6 24h36M10 24v16M38 24v16M28 24v7h10"/><path d="M31 28h4"/></symbol>', '<symbol id="wi-desk" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="15" y="8" width="18" height="12" rx="2"/><path d="M24 20v4M6 24h36M10 24v16M38 24v16M28 24v7h10"/><path d="M31 28h4"/></symbol><symbol id="wi-chair" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M17 6h14a3 3 0 0 1 3 3v14H14V9a3 3 0 0 1 3-3z"/><path d="M11 23h26v5H11zM24 28v8M15 42l9-6 9 6"/></symbol>'),
    # 2 · light: the offices are on floor −1 with small windows (A, B, START HERE)
    (ANY, ', four private offices one floor down, and natural light throughout.', ' and four private offices one floor down.'),
    (ANY, ', quatro escritórios privados um piso abaixo e luz natural em todo o espaço.', ' e quatro escritórios privados um piso abaixo.'),
    (EN, 'alt="Bright private office with wooden desks, a whiteboard and high windows"', 'alt="Private office with wooden desks and a whiteboard"'),
    (EN, 'in a bright private office"', 'in a private office"'),
    (EN, 'alt="Team working in a glass-walled office with large windows"', 'alt="Team working in a glass-walled office"'),
    (PT, 'alt="Escritório privado luminoso com secretárias de madeira, quadro branco e janelas altas"', 'alt="Escritório privado com secretárias de madeira e quadro branco"'),
    (PT, 'num escritório privado luminoso"', 'num escritório privado"'),
    (PT, 'alt="Equipa a trabalhar num escritório com paredes de vidro e janelas grandes"', 'alt="Equipa a trabalhar num escritório com paredes de vidro"'),
    # 3 · Market walking time: no source
    (EN, 'Campo de Ourique Market, ~12 min walk', 'Campo de Ourique Market, close by'),
    (EN, '<span>~12 min walk</span>', '<span>Close by</span>'),
    (EN, '<span class="wl__time">~12 min walk</span>', '<span class="wl__time">Close by</span>'),
    (PT, 'Mercado de Campo de Ourique, ~12 min a pé', 'Mercado de Campo de Ourique, muito perto'),
    (PT, '<span>~12 min a pé</span>', '<span>Muito perto</span>'),
    (PT, '<span class="wl__time">~12 min a pé</span>', '<span class="wl__time">Muito perto</span>'),
    # 4 · quote pop-up on every page: the same office list and team sizes as the offices page
    (EN, '<option value="Office 1">Office 1 · 17 m² · 6 people</option><option value="Office 3">Office 3 · 30 m² · 8 people</option><option value="Office 4">Office 4 · 40 m² · 12 people</option><option value="Offices 3 + 4">Offices 3 + 4 · 70 m² · 20 people</option><option value="Premium Team Space">Premium Team Space · 90 m² · 24 people</option>',
         '<option value="Hub 6">Hub 6 · up to 6 people · 17 m²</option><option value="Hub 8">Hub 8 · up to 8 people · 30 m²</option><option value="Hub 12">Hub 12 · up to 12 people · 40 m²</option><option value="Hub 20">Hub 20 · up to 20 people · 70 m²</option><option value="Premium Team Space">Hub 24 · Premium Team Space · up to 24 people</option>'),
    (PT, '<option value="Escritório 1">Escritório 1 · 17 m² · 6 pessoas</option><option value="Escritório 3">Escritório 3 · 30 m² · 8 pessoas</option><option value="Escritório 4">Escritório 4 · 40 m² · 12 pessoas</option><option value="Escritórios 3 + 4">Escritórios 3 + 4 · 70 m² · 20 pessoas</option><option value="Premium Team Space">Premium Team Space · 90 m² · 24 pessoas</option>',
         '<option value="Hub 6">Hub 6 · até 6 pessoas · 17 m²</option><option value="Hub 8">Hub 8 · até 8 pessoas · 30 m²</option><option value="Hub 12">Hub 12 · até 12 pessoas · 40 m²</option><option value="Hub 20">Hub 20 · até 20 pessoas · 70 m²</option><option value="Premium Team Space">Hub 24 · Premium Team Space · até 24 pessoas</option>'),
    (EN, '<option value="" disabled selected>Choose</option><option value="1–2">1–2</option><option value="3–5">3–5</option><option value="6–10">6–10</option><option value="11–20">11–20</option><option value="20+">20+</option>',
         '<option value="" disabled selected>Choose one</option><option value="1–6 people">1–6 people</option><option value="7–8 people">7–8 people</option><option value="9–12 people">9–12 people</option><option value="13–20 people">13–20 people</option><option value="21–24 people">21–24 people</option><option value="More than 24">More than 24</option>'),
    (PT, '<option value="" disabled selected>Escolhe</option><option value="1–2">1–2</option><option value="3–5">3–5</option><option value="6–10">6–10</option><option value="11–20">11–20</option><option value="20+">20+</option>',
         '<option value="" disabled selected>Escolhe uma opção</option><option value="1–6 pessoas">1–6 pessoas</option><option value="7–8 pessoas">7–8 pessoas</option><option value="9–12 pessoas">9–12 pessoas</option><option value="13–20 pessoas">13–20 pessoas</option><option value="21–24 pessoas">21–24 pessoas</option><option value="Mais de 24">Mais de 24</option>'),
    # 5 · one range (offices 6–20 + team space 24) and no "four" next to five cards
    (EN, '<span>24/7 access · Up to 20 people</span>', '<span>24/7 access · 6 to 24 people</span>'),
    (PT, '<span>Acesso 24/7 · Até 20 pessoas</span>', '<span>Acesso 24/7 · 6 a 24 pessoas</span>'),
    (EN, '<span class="btn__t">See the four offices</span>', '<span class="btn__t">See the offices</span>'),
    (PT, '<span class="btn__t">Ver os quatro escritórios</span>', '<span class="btn__t">Ver os escritórios</span>'),
    # 6–8 · The space: what each feature really includes (Q31, A + B)
    (EN, '<p class="fz__txt">Keep your things safe, day to day.</p>', '<p class="fz__txt">Included with Sunny desks, or €10 + VAT a month.</p>'),
    (PT, '<p class="fz__txt">Guarda as tuas coisas em segurança.</p>', '<p class="fz__txt">Incluídos com a secretária Sunny, ou 10 € + IVA por mês.</p>'),
    (EN, '<p class="fz__txt">Print and scan whenever you need.</p>', '<p class="fz__txt">Included with monthly plans. Day passes pay per page.</p>'),
    (PT, '<p class="fz__txt">Imprime e digitaliza quando precisares.</p>', '<p class="fz__txt">Incluídas nos planos mensais. Com passe diário, pagas por página.</p>'),
    (EN, '<p class="fz__txt">Ask us what’s on this month.</p>', '<p class="fz__txt">A short stretching session every Wednesday at 11:00.</p>'),
    (PT, '<p class="fz__txt">Pergunta-nos o que está previsto este mês.</p>', '<p class="fz__txt">Uma sessão curta de alongamentos, às quartas, às 11h00.</p>'),
    # hero: "everything included" holds for the monthly plans, not for a day pass
    (EN, _words('Everything included, from coffee to the meeting room.', 8), _words('Monthly plans include everything, from coffee to the meeting room.', 8)),
    (PT, _words('Tudo incluído, do café à sala de reuniões.', 8), _words('Os planos mensais incluem tudo, do café à sala de reuniões.', 8)),
    # virtual office: legal registration at the address is not confirmed
    (EN, 'Your company registered at our address</li>', 'A business address for your company</li>'),
    (PT, 'A tua empresa registada na nossa morada</li>', 'Uma morada para a tua empresa</li>'),
    # homepage kitchen: fruit is listed by A + B (Q31); the note goes; PT says "free" like EN
    (EN, '<span class="tbc" title="To confirm with the client: answer B says coffee and tea only">fresh fruit</span>', 'fresh fruit'),
    (PT, 'café, chá <span class="tbc" title="To confirm with the client: answer B says coffee and tea only">e fruta</span>.', 'café, chá e fruta grátis.'),
    # one CTA wording (client email §9)
    (EN, '<span class="btn__t">Request a proposal</span>', '<span class="btn__t">Request a quote</span>'),
    # PT: one tagline, one title per post, "tu" everywhere
    (PT, 'Trabalha de forma independente, mas não sozinho.', 'Trabalho independente, não sozinho.'),
    (PT, 'Passe diário, hot desk ou secretária dedicada?', 'Passe diário, hot desk ou secretária própria?'),
    (PT, 'o que tem em mente…', 'o que tens em mente…'),
    (PT, 'Fale connosco no WhatsApp', 'Fala connosco no WhatsApp'),
    (PT, '>Marque uma visita<', '>Marca uma visita<'),
    (PT, 'aria-label="Offices"', 'aria-label="Escritórios"'),
    # About: the three words are the "for those who value…" line, not the values list
    (EN, '<ul class="aw3__vals" aria-label="What we value">', '<ul class="aw3__vals" aria-label="For those who value">'),
    (PT, '<ul class="aw3__vals" aria-label="O que valorizamos">', '<ul class="aw3__vals" aria-label="Para quem valoriza">'),
    # footer: 5 minutes is for Rato only (Q43); Estrela is "close"
    (EN, 'a 5-minute walk from Rato, Estrela Park and great restaurants.', 'a 5-minute walk from Rato, close to Jardim da Estrela and great restaurants.'),
    (PT, 'a 5 minutos do Largo do Rato, do Jardim da Estrela e de bons restaurantes.', 'a 5 minutos do Largo do Rato, perto do Jardim da Estrela e de bons restaurantes.'),
]

# blog: sample posts only (PHASE_02 D8) → out of the footer until three real posts
BLOG_LI = re.compile(r'\s*<li><a href="(?:/pt)?/blog/"(?: aria-current="page")?><span>Blog</span>.*?</a></li>', re.S)
TBC = re.compile(r'<span class="tbc" title="[^"]*">(.*?)</span>', re.S)   # any internal note left (meeting-room hours)


def apply(out, strict=True):   # strict = full-site build (a landing-only build has fewer pages)
    out = pathlib.Path(out)
    hits = [0] * len(RULES)
    blog = tbc = 0
    for f in sorted(out.rglob('*.html')):
        rel = f.relative_to(out).as_posix()
        html = f.read_text()
        new = html
        for i, (where, old, rep) in enumerate(RULES):
            if where(rel) and old in new:
                hits[i] += new.count(old)
                new = new.replace(old, rep)
        new, n = BLOG_LI.subn('', new); blog += n
        new, n = TBC.subn(r'\1', new); tbc += n
        if new != html:
            f.write_text(new)
    missed = [RULES[i][1][:90] for i, n in enumerate(hits) if not n]
    if missed and strict:
        sys.exit('content_audit: rule(s) matched nothing — the copy changed upstream:\n  ' + '\n  '.join(missed))
    if not blog and strict:
        sys.exit('content_audit: footer blog link not found')
    for f in out.rglob('*.html'):   # nothing internal may reach a visitor
        h = f.read_text()
        if 'To confirm with the client' in h or 'class="tbc"' in h:
            sys.exit(f'content_audit: internal note left in {f.relative_to(out)}')
    print(f'content_audit: {sum(hits)} replacements, {blog} footer blog links, {tbc} notes removed')
