"""Offices landings · CTAs, forms and conversion (client brief §9, 2026-12-15). Run by tools/stage.py on the two
offices landings, last, after every other step (the dialogs and the footer are added late).

  1. Two actions, one look and one wording everywhere: "Book a visit" = primary (yellow filled button),
     "Request a quote" = secondary (outline button). Form submits use the same words.
  2. Campaign forms, short: which space → team size → move-in (a range, not a date) → [visit: day + time] →
     name, email, phone (optional) [+ company (optional) on the quote]. No free-text box.
  3. Phones: the bottom bar holds the price, WhatsApp and Book a visit; the floating WhatsApp button goes
     (CSS); the header hides on scroll down (landing.js).
  4. The footer invitation banner (repeats the quote section just above it) is not on these landings.
"""
import re

PAGES = {'private-offices/index.html': 'en', 'pt/escritorios-privados/index.html': 'pt'}

T = {
 'en': dict(visit='Book a visit', quote='Request a quote', wa='Chat on WhatsApp', bar='Private offices',
            space='Which space are you interested in?', space_e='Please choose a space.', choose='Choose one',
            spaces=[('Hub 6', 'Hub 6 · up to 6 people · 17 m²'), ('Hub 8', 'Hub 8 · up to 8 people · 30 m²'),
                    ('Hub 12', 'Hub 12 · up to 12 people · 40 m²'), ('Hub 20', 'Hub 20 · up to 20 people · 70 m²'),
                    ('Premium Team Space', 'Hub 24 · Premium Team Space · up to 24 people'), ('not-sure', 'Not sure yet')],
            size='Team size', size_e='Please add your team size.',
            sizes=['1–6 people', '7–8 people', '9–12 people', '13–20 people', '21–24 people', 'More than 24'],
            move='When would you like to move in?', move_e='Please choose when.',
            moves=['As soon as possible', 'Within a month', 'In 1–3 months', 'In 3–6 months', 'Just exploring for now'],
            day='Preferred visit day', day_h='Visits Monday to Friday.', day_e='Please pick a day.',
            time='Preferred time', time_e='Please choose morning or afternoon.',
            times=[('morning', 'Morning · 10:00–13:00'), ('afternoon', 'Afternoon · 14:00–17:00')],
            name='Name', name_e='Please add your name.', email='Email', wemail='Work email', email_e='Please add an email we can reply to.',
            ph='name@company.com', phone='Phone', company='Company', opt='(optional)'),
 'pt': dict(visit='Marca uma visita', quote='Pede uma proposta', wa='Fala connosco no WhatsApp', bar='Escritórios privados',
            space='Que espaço te interessa?', space_e='Escolhe um espaço.', choose='Escolhe uma opção',
            spaces=[('Hub 6', 'Hub 6 · até 6 pessoas · 17 m²'), ('Hub 8', 'Hub 8 · até 8 pessoas · 30 m²'),
                    ('Hub 12', 'Hub 12 · até 12 pessoas · 40 m²'), ('Hub 20', 'Hub 20 · até 20 pessoas · 70 m²'),
                    ('Premium Team Space', 'Hub 24 · Premium Team Space · até 24 pessoas'), ('not-sure', 'Ainda não sei')],
            size='Tamanho da equipa', size_e='Indica quantas pessoas são.',
            sizes=['1–6 pessoas', '7–8 pessoas', '9–12 pessoas', '13–20 pessoas', '21–24 pessoas', 'Mais de 24'],
            move='Quando queres mudar-te?', move_e='Escolhe quando.',
            moves=['O mais rápido possível', 'Dentro de um mês', 'Daqui a 1–3 meses', 'Daqui a 3–6 meses', 'Para já, estou só a ver'],
            day='Dia preferido para a visita', day_h='Visitas de segunda a sexta.', day_e='Escolhe um dia.',
            time='Hora preferida', time_e='Escolhe manhã ou tarde.',
            times=[('morning', 'Manhã · 10h00–13h00'), ('afternoon', 'Tarde · 14h00–17h00')],
            name='Nome', name_e='Indica o teu nome.', email='Email', wemail='Email profissional', email_e='Indica um email para te respondermos.',
            ph='nome@empresa.pt', phone='Telefone', company='Empresa', opt='(opcional)'),
}


def _sel(p, key, name, label, err, opts, t, extra=''):
    o = ''.join(f'<option value="{v}">{lab}</option>' for v, lab in opts)
    return (f'<div class="field field--select"><label class="field__label" for="{p}-{key}">{label}</label><span class="sel">'
            f'<select class="field__input" id="{p}-{key}" name="{name}" required aria-describedby="{p}-{key}-e"{extra}>'
            f'<option value="" disabled selected>{t["choose"]}</option>{o}</select></span><span class="field__error" id="{p}-{key}-e">{err}</span></div>')


def _grid(p, t, kind):
    f = [_sel(p, 'office', 'office', t['space'], t['space_e'], t['spaces'], t, ' data-office-field'),
         _sel(p, 'size', 'team_size', t['size'], t['size_e'], [(s, s) for s in t['sizes']], t),
         _sel(p, 'move', 'move_in', t['move'], t['move_e'], [(m, m) for m in t['moves']], t)]
    if kind == 'visit':
        f.append(f'<div class="field"><label class="field__label" for="{p}-date">{t["day"]}</label><input class="field__input" id="{p}-date" name="date" type="date" data-min-today data-weekdays required aria-describedby="{p}-date-e {p}-date-h"><span class="field__hint" id="{p}-date-h">{t["day_h"]}</span><span class="field__error" id="{p}-date-e">{t["day_e"]}</span></div>')
        pills = ''.join(f'<label class="pill"><input type="radio" name="time" value="{v}"{" required" if i == 0 else ""} aria-describedby="{p}-time-e"><span>{lab}</span></label>' for i, (v, lab) in enumerate(t['times']))
        f.append(f'<fieldset class="field field--pills span-2"><legend class="field__label">{t["time"]}</legend><div class="pills" role="presentation">{pills}</div><span class="field__error" id="{p}-time-e">{t["time_e"]}</span></fieldset>')
    else:
        f.append(f'<div class="field"><label class="field__label" for="{p}-co">{t["company"]} <span class="opt">{t["opt"]}</span></label><input class="field__input" id="{p}-co" name="company" autocomplete="organization"></div>')
    email = t['email'] if kind == 'visit' else t['wemail']
    f += [f'<div class="field"><label class="field__label" for="{p}-name">{t["name"]}</label><input class="field__input" id="{p}-name" name="name" autocomplete="name" required aria-describedby="{p}-name-e"><span class="field__error" id="{p}-name-e">{t["name_e"]}</span></div>',
          f'<div class="field"><label class="field__label" for="{p}-email">{email}</label><input class="field__input" id="{p}-email" name="email" type="email" autocomplete="email" spellcheck="false" placeholder="{t["ph"]}" required aria-describedby="{p}-email-e"><span class="field__error" id="{p}-email-e">{t["email_e"]}</span></div>',
          f'<div class="field span-2"><label class="field__label" for="{p}-tel">{t["phone"]} <span class="opt">{t["opt"]}</span></label><input class="field__input" id="{p}-tel" name="phone" type="tel" autocomplete="tel" inputmode="tel"></div>']
    return '<div class="form-grid">' + ''.join(f) + '</div>'


def _swap_grid(block, new):
    a = block.find('<div class="form-grid">')
    if a < 0:
        return block
    depth, i = 0, a
    for m in re.finditer(r'<(/?)div\b[^>]*>', block[a:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            i = a + m.end()
            break
    return block[:a] + new + block[i:]


def _submit(block, label):
    return re.sub(r'(<button class="btn btn--primary" type="submit">)(?:<span class="btn__t">)?[^<]*(?:</span>)?',
                  lambda m: m.group(1) + f'<span class="btn__t">{label}</span>', block, count=1)


def apply(html, dest):
    lang = PAGES.get(dest)
    if not lang or 'data-cta-v2' in html:
        return html
    t = T[lang]
    # ---- FAQ box (2026-12-16): a short "still have a question?" line under the head
    wa_url = re.search(r'href="(https://wa\.me/[^"]+)"', html)
    more = {'en': ('Still have a question?', 'Chat with us on WhatsApp'), 'pt': ('Ainda tens dúvidas?', 'Fala connosco no WhatsApp')}[lang]
    if False and wa_url:   # removed (user, 2026-12-16): the FAQ ends at its intro line
        html = re.sub(r'(<p class="fq__intro[^>]*>.*?</p>)', lambda m: m.group(1) + f'<p class="fq__more">{more[0]} <a href="{wa_url.group(1)}" rel="noopener">{more[1]}<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></a></p>', html, count=1, flags=re.S)
    # ---- 2. forms (visit pop-up, quote pop-up, quote section)
    for pat, p, kind, label in ((r'<dialog[^>]*id="visit".*?</dialog>', 'v', 'visit', t['visit']),
                                (r'<dialog[^>]*id="quote-dlg".*?</dialog>', 'qd', 'quote', t['quote']),
                                (r'<section[^>]*id="quote".*?</section>', 'q', 'quote', t['quote'])):
        m = re.search(pat, html, re.S)
        if not m:
            continue
        blk = _submit(_swap_grid(m.group(0), _grid(p, t, kind)), label)
        html = html[:m.start()] + blk + html[m.end():]
    # ---- 1. CTAs: card "Request a quote" = outline button; the FAQ's visit link = primary button
    html = re.sub(r'<a class="ofx__quote" ([^>]*)>([^<]*)<svg[^>]*>.*?</svg></a>',
                  lambda m: f'<a class="btn btn--outline ofx__quote" {m.group(1)}><span class="btn__t">{m.group(2).strip()}</span></a>', html, flags=re.S)
    # the card's two calls in one row when the card is wide enough (CSS container query); stacked otherwise
    html = re.sub(r'(<a class="btn btn--primary ofx__visit"[^>]*>.*?</a>)\s*(<a class="btn btn--outline ofx__quote"[^>]*>.*?</a>)',
                  r'<div class="ofx__ctas">\1\2</div>', html, flags=re.S)
    fq = html.find('id="faq"')
    if fq > 0:
        end = html.find('</section>', fq)
        seg = html[fq:end].replace('<a class="link" href=', '<a class="btn btn--primary btn--sm fq__cta" href=')
        html = html[:fq] + seg + html[end:]
    # ---- 3. phones: bottom bar = price · WhatsApp · Book a visit
    wa = re.search(r'<a class="fab-wa" href="([^"]+)"[^>]*>(<svg.*?</svg>)', html, re.S)
    contact = '/pt/contacto/' if lang == 'pt' else '/contact/'
    if wa:
        html = re.sub(r'(<div class="quote-bar"[^>]*>.*?)<a class="btn btn--primary btn--sm" href="#quote">.*?</a>',
                      lambda m: m.group(1) + f'<a class="quote-bar__wa" href="{wa.group(1)}" rel="noopener" aria-label="{t["wa"]}">{wa.group(2)}</a>'
                      f'<a class="btn btn--primary btn--sm" href="{contact}" data-open-dialog="visit" data-plan="private-office"><span class="btn__t">{t["visit"]}</span></a>',
                      html, count=1, flags=re.S)
        html = html.replace('<div class="quote-bar" role="region"', '<div class="quote-bar quote-bar--visit" role="region"', 1)
    # ---- 4. the footer banner stays (same design), with the landing's own photo + visit content (fe_invite below)
    html = fe_invite(html, lang)
    # ---- 6. speed (Ads, 2026-12-15): the What's included zoom photo had no small size, so phones fetched 1600px
    html = html.replace('srcset="/img/lounge-window-plants-1600.webp 1600w, /img/lounge-window-plants-2400.webp 2400w" sizes="100vw"',
                        'srcset="/img/lounge-window-plants-800.webp 800w, /img/lounge-window-plants-1600.webp 1600w, /img/lounge-window-plants-2400.webp 2400w" sizes="100vw"')
    # ---- 7. client brief §2 order: identity, community and reviews BEFORE Location
    html = _move_before(html, 'community', 'location')
    html = _move_before(html, 'life', 'location')          # the community strip follows the reviews
    # ---- 8. client brief §1: nothing to wait for — no intro preloader on the landing
    html = html.replace("if (!reduce && (force || !seen)) {", "if (false) {   /* landing: no intro (client brief §1) */", 1)
    k = html.find('<div class="preloader" aria-hidden="true">')
    if k > 0:
        depth, e = 0, k
        for m in re.finditer(r'<(/?)div\b[^>]*>', html[k:]):
            depth += -1 if m.group(1) else 1
            if depth == 0:
                e = k + m.end()
                break
        html = html[:k] + html[e:]
    return html.replace('<body', '<body data-cta-v2', 1)


def _sec(html, sid):
    i = html.find(f'id="{sid}"')
    if i < 0:
        return None
    a = html.rfind('<section', 0, i)
    c = html.rfind('<!--', 0, a)
    if c > 0 and html[c:a].count('-->') == 1 and not html[c:a].replace(html[c:html.find('-->', c) + 3], '').strip():
        a = c
    b = html.index('</section>', i) + len('</section>')
    return a, b


def _move_before(html, sid, before):
    s1, s2 = _sec(html, sid), _sec(html, before)
    if not s1 or not s2 or s1[0] < s2[0]:
        return html
    blk = html[s1[0]:s1[1]]
    html = html[:s1[0]] + html[s1[1]:]
    s2 = _sec(html, before)
    return html[:s2[0]] + blk + '\n\n  ' + html[s2[0]:]


V = {
 'en': dict(label='Visit before you decide · Campo de Ourique, Lisbon',
            title='Come <small class="heading-aside">and</small> <span class="tw-hl">see it</span> <small class="heading-aside">for</small> yourself.',
            desc='Visits Monday to Friday, mornings or afternoons. Rua Saraiva de Carvalho 1C, a 5-minute walk from Rato.',
            dirs='Get directions'),
 'pt': dict(label='Visita antes de decidir · Campo de Ourique, Lisboa',
            title='Vem <span class="tw-hl">conhecer</span> <small class="heading-aside">o</small> espaço.',
            desc='Visitas de segunda a sexta, de manhã ou à tarde. Rua Saraiva de Carvalho 1C, a 5 minutos a pé do Rato.',
            dirs='Ver o caminho'),
}
MAPS = 'https://maps.google.com/?q=Rua+Saraiva+de+Carvalho+1C,+1250-240+Lisboa'


def fe_invite(html, lang):
    """The footer banner on the landings (user, 2026-12-15): same design as the site's, but the landing's message —
    come and visit (the campaign's goal) — over the reception photo, instead of the generic "next chapter" + quote
    (the quote form is right above it)."""
    t, v = T[lang], V[lang]
    k = html.find('<div class="fe__invite">')
    if k < 0:
        return html
    depth, e = 0, k
    for m in re.finditer(r'<(/?)div\b[^>]*>', html[k:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            e = k + m.end()
            break
    blk = html[k:e]
    blk = re.sub(r'<img src="/img/lounge-window-plants-1600\.webp" srcset="[^"]*"',
                 '<img src="/img/visit-reception-wide-1600.webp" srcset="/img/visit-reception-wide-800.webp 800w, /img/visit-reception-wide-1600.webp 1600w, /img/visit-reception-wide-2400.webp 2400w"', blk, count=1)
    blk = re.sub(r'(<p class="label fe__label[^>]*>)(?:<span class="eyebrow__title">)?.*?(?:</span>)?</p>', lambda m: m.group(1) + f'<span class="eyebrow__title">{v["label"]}</span></p>', blk, count=1, flags=re.S)
    blk = re.sub(r'(<h2 class="fe__title"[^>]*>).*?</h2>', lambda m: m.group(1) + v['title'] + '</h2>', blk, count=1, flags=re.S)
    blk = re.sub(r'(<p class="fe__desc"[^>]*>).*?</p>', lambda m: m.group(1) + v['desc'] + '</p>', blk, count=1, flags=re.S)
    contact = '/pt/contacto/' if lang == 'pt' else '/contact/'
    blk = re.sub(r'<div class="fe__actions">.*?</div>',
                 f'<div class="fe__actions"><a class="btn btn--primary" href="{contact}" data-open-dialog="visit" data-plan="private-office"><span class="btn__t">{t["visit"]}</span></a>'
                 f'<a class="btn btn--on-dark" href="{MAPS}" rel="noopener" target="_blank"><span class="btn__t">{v["dirs"]}</span></a></div>', blk, count=1, flags=re.S)
    return html[:k] + blk + html[e:]
