"""Offices landings · hero key-facts box moved OUT of the hero (user, 2026-12-16).

The box (location · availability · price · three facts) used to sit on the video inside the hero. It now hangs
from the hero's bottom edge, outside it, as a light panel in the site's own language. It gets fresh class names
(hk__*) so none of the ~110 legacy on-dark deck rules reach it. Run by tools/stage.py after copy_v3.
"""
import re

PAGES = {'private-offices/index.html', 'pt/escritorios-privados/index.html'}


def _balanced_div(html, start):
    """End index of the <div …> that opens at `start` (matching </div>)."""
    depth, i = 0, start
    for m in re.compile(r'<div\b|</div>').finditer(html, start):
        depth += 1 if m.group(0) == '<div' else -1
        if depth == 0:
            return m.end()
    raise SystemExit('hero_deck: unbalanced deck')


def _split_words(html):
    """Hero description word by word (span.sw, --wi), as on the homepage, so it can enter the same way."""
    def sub(m):
        i = [0]
        def w(mm):
            out = f'<span class="sw" style="--wi:{i[0]}">{mm.group(0)}</span>'; i[0] += 1; return out
        return m.group(1) + re.sub(r'[^\s<>]+', w, m.group(2)) + m.group(3)
    html, n = re.subn(r'(<p class="hx__text"[^>]*>)([^<]*)(</p>)', sub, html, count=1)
    if not n:
        raise SystemExit('hero_deck: hero description not found')
    return html


def _quote_photo(html, dest):
    """Quote section in three columns like Location, mirrored (user, 2026-12-16): a photo of a team in a private
    office on the left (arched top, like the Location photo), the form in the middle, the copy on the right."""
    pt = dest.startswith('pt/')
    alt = ('Uma equipa a trabalhar num dos escritórios privados, atrás da porta de vidro' if pt
           else 'A team at work in one of the private offices, behind the glass door')
    fig = (f'<figure class="qm__pic"><img src="/img/office-glass-team-800.webp" srcset="/img/office-glass-team-800.webp 800w, '
           f'/img/office-glass-team-1400.webp 1400w" sizes="(min-width: 1200px) 26vw, 1px" width="800" height="640" alt="{alt}" '
           f'loading="lazy" decoding="async"></figure>')
    html, n = re.subn(r'(<div class="qm__grid">)', lambda m: m.group(1) + fig, html, count=1)
    if not n:
        raise SystemExit('hero_deck: quote grid not found')
    return html


_PHONE = ('<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" '
          'aria-hidden="true"><path d="M14 8h6l3 8-4 3a20 20 0 0 0 10 10l3-4 8 3v6a3 3 0 0 1-3 3A30 30 0 0 1 11 11a3 3 0 0 1 3-3z"/></svg>')
_MAIL = ('<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" '
         'aria-hidden="true"><path d="M6 13h36v23H6z"/><path d="M6 14l18 14 18-14"/></svg>')
_WA = '<svg aria-hidden="true"><use href="#i-wa"/></svg>'
_IG = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" '
       'aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="0.6" fill="currentColor"/></svg>')


def _chan(href, ic, small, text, wa=False, ext=False):
    return (f'<li><a class="fu__chan{" fu__chan--wa" if wa else ""}" href="{href}"{" rel=\"noopener\"" if ext else ""}>'
            f'<span class="fu__chi">{ic}</span><span><small>{small}</small>{text}</span></a></li>')


def _channels(html, dest):
    """Contact buttons in the contact page's style (user, 2026-12-16): icon disc, small label, value. The quote
    section's three, and the footer's WhatsApp + Instagram pills."""
    pt = dest.startswith('pt/')
    wa = re.search(r'href="(https://wa\.me/[^"]+)"', html).group(1)
    m = re.search(r'<ul class="qm__alt qm__in"([^>]*)>.*?</ul>', html, re.S)
    if not m:
        raise SystemExit('hero_deck: quote contacts not found')
    items = (_chan(wa, _WA, 'WhatsApp', 'Envia-nos uma mensagem' if pt else 'Message us', wa=True, ext=True)
             + _chan('tel:+351932034939', _PHONE, 'Ligar' if pt else 'Call', '+351 932 034 939')
             + _chan('mailto:hello@resvescowork.pt', _MAIL, 'Email', 'hello@resvescowork.pt'))
    html = html[:m.start()] + f'<ul class="fu__foot qm__chans qm__in"{m.group(1)}>{items}</ul>' + html[m.end():]
    ig = re.search(r'<a class="fe__wa fe__ig" href="([^"]+)"', html)
    m = re.search(r'<div class="fe__pills">.*?</div>', html, re.S)
    if m and ig:
        # footer socials as two round icon buttons side by side (user, 2026-12-16)
        lab = ('Fala connosco no WhatsApp', 'O Resvés no Instagram') if pt else ('Chat with us on WhatsApp', 'Resvés on Instagram')
        items = (f'<li><a class="fe__soc fe__soc--wa" href="{wa}" rel="noopener" aria-label="{lab[0]}" title="WhatsApp">'
                 f'<span class="fe__soc-ic">{_WA}</span></a></li>'
                 f'<li><a class="fe__soc fe__soc--ig" href="{ig.group(1)}" rel="noopener" aria-label="{lab[1]}" title="Instagram">'
                 f'<span class="fe__soc-ic">{_IG}</span></a></li>')
        html = html[:m.start()] + f'<ul class="fe__socials">{items}</ul>' + html[m.end():]
    return html


def apply(html, dest):
    if dest not in PAGES:
        return html
    html = _split_words(html)
    html = _channels(html, dest)
    import os
    if os.environ.get('HERO_DECK', 'in') == 'in':   # chosen (user, 2026-12-16; HERO_DECK=out brings back the white panel below the hero): the key facts back inside a full-screen hero, dark box, white text
        html = _quote_photo(html, dest)
        return html.replace('<section class="sf-hero sf-hero--merged sf-hero--hx"', '<section class="sf-hero sf-hero--merged sf-hero--hx sf-hero--deck-in"', 1)
    html = _quote_photo(html, dest)
    s = html.find('<div class="hx__band hx__deck">')
    if s < 0:
        raise SystemExit(f'hero_deck: deck not found on {dest}')
    e = _balanced_div(html, s)
    deck = html[s:e]
    html = html[:s] + html[e:]

    def grab(pat):
        m = re.search(pat, deck, re.S)
        if not m:
            raise SystemExit(f'hero_deck: {pat[:40]} not found on {dest}')
        return m

    loc = grab(r'<p class="hx__loc"[^>]*>(.*?)</p>').group(1).replace('hx__pin', 'hk__pin')
    avail = re.sub(r'<span class="hx__dot"[^>]*></span>', '', grab(r'<p class="hx__avail"[^>]*>(.*?)</p>').group(1))
    tk = grab(r'<span class="hx__t-from">(.*?)</span><b class="hx__t-num">(.*?)</b><span class="hx__t-per">(.*?)</span>')
    facts = re.findall(r'<li>(.*?)<b>(.*?)</b><small>(.*?)</small></li>', grab(r'<ul class="hx__dfacts"[^>]*>(.*?)</ul>').group(1), re.S)
    lis = ''.join(f'<li class="hq__f"><span class="hq__ic" aria-hidden="true">{ic.replace(" hx__ic", "")}</span>'
                  f'<span class="hq__ft"><b>{a}</b><small>{b}</small></span></li>' for ic, a, b in facts)
    pm = re.search(r'<span class="ic-mark[^"]*"[^>]*>.*?</svg>\s*</span>', loc, re.S)
    pin = pm.group(0).replace(' hk__pin', ' hq__pin') if pm else ''
    place = loc.replace(pm.group(0), '') if pm else loc
    box = f'''
    <div class="hq" data-hq>
      <div class="container hq__wrap">
        <div class="hq__panel">
          <div class="hq__price" data-acf="hero_price">
            <p class="hq__from">{tk.group(1)}</p>
            <p class="hq__num"><b>{tk.group(2)}</b><span>{tk.group(3)}</span></p>
          </div>
          <ul class="hq__facts" data-acf="hero_facts">{lis}</ul>
        </div>
      </div>
    </div>
'''
    # availability + location: a two-item list under the hero description (user, 2026-12-16)
    info = (f'<ul class="hx__info">'
            f'<li class="hx__info-i hx__info-i--live" data-acf="hero_availability"><span class="hx__info-dot" aria-hidden="true"></span>{avail}</li>'
            f'<li class="hx__info-i" data-acf="hero_label">{pin.replace("hq__pin", "hx__info-pin")}{place.strip()}</li></ul>')
    html, n = re.subn(r'(<p class="hx__text"[^>]*>.*?</p>)', lambda m: m.group(1) + '\n            ' + info, html, count=1, flags=re.S)
    if not n:
        raise SystemExit('hero_deck: hero description not found for the info list')
    i = html.find('<section class="sf-hero')
    j = html.find('</section>', i)
    if i < 0 or j < 0:
        raise SystemExit(f'hero_deck: hero section not found on {dest}')
    return html[:j] + box + html[j:]
