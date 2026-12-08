"""v282 Contact icons in the client's own icon family (resvescowork.pt: thick black monoline, round caps, and a flat
colour shape — yellow, sand or green — set behind the drawing, slightly off). The original set has no WhatsApp, phone,
email, Instagram or directions icon, so these five are drawn in that hand and used, a little larger, in the quote
section's contact chips and in the footer on every page. Lines take currentColor (black on light, cream on the green
footer); the colour shape keeps its brand tint.
"""
import re

A = {'sun': 'var(--sun-500)', 'sand': 'var(--clay-300)', 'sage': 'var(--sage-300)'}
SYMBOLS = {
    # id: (accent, accent polygon, line paths)
    'bi-wa':    ('sun',  'M25 37l11-24h9L34 37z',
                 ['M24 6a18 18 0 0 0-15.4 27.3L6 42l9-2.4A18 18 0 1 0 24 6z',
                  'M17.5 15.5h3.5l2 5-2.5 2a12 12 0 0 0 5.5 5.5l2-2.5 5 2v3.5a2 2 0 0 1-2 2A19 19 0 0 1 15.5 17.5a2 2 0 0 1 2-2z']),
    'bi-phone': ('sand', 'M22 40l12-30h9L31 40z',
                 ['M14 7h7l3.5 9-4.5 3.5a21 21 0 0 0 9.5 9.5L33 24.5l9 3.5v7a3.5 3.5 0 0 1-3.5 3.5A32 32 0 0 1 10.5 10.5 3.5 3.5 0 0 1 14 7z']),
    'bi-mail':  ('sun',  'M24 39l10-28h9L33 39z',
                 ['M6 12h36v25H6z', 'M6 13l18 14 18-14']),
    'bi-pin':   ('sun',  'M24 34V9l12-5v20z',
                 ['M24 40S11 29 11 19a13 13 0 0 1 26 0c0 10-13 21-13 21z', 'M24 14a5 5 0 1 0 .01 0', 'M24 44h9M37 44h2']),
    'bi-clock': ('sand', 'M27 41l9-31h8L35 41z',
                 ['M24 6a18 18 0 1 0 .01 0', 'M24 14v10l7 5']),
    'bi-ig':    ('sage', 'M26 41l10-32h8L34 41z',
                 ['M14 7h20a7 7 0 0 1 7 7v20a7 7 0 0 1-7 7H14a7 7 0 0 1-7-7V14a7 7 0 0 1 7-7z', 'M24 16a8 8 0 1 0 .01 0', 'M34.5 13.5h.01']),
    # v770 drawn in the same hand for the footer's social pills; used only once their links are set (content/integrations.json)
    'bi-in':    ('sun',  'M26 41l10-32h8L34 41z',
                 ['M14 7h20a7 7 0 0 1 7 7v20a7 7 0 0 1-7 7H14a7 7 0 0 1-7-7V14a7 7 0 0 1 7-7z', 'M16 21v12', 'M16 15.5h.01', 'M23 33V21', 'M23 27a5 5 0 0 1 10 0v6']),
    'bi-fb':    ('sand', 'M24 40l11-30h9L33 40z',
                 ['M24 6a18 18 0 1 0 .01 0', 'M27 42V21a5 5 0 0 1 5-5h2', 'M21 27h12']),
    'bi-g':     ('sage', 'M25 40l11-30h8L34 40z',
                 ['M37 14A16 16 0 1 0 40 25H25']),
}


def sprite():
    out = []
    for sid, (acc, poly, paths) in SYMBOLS.items():
        lines = ''.join(f'<path d="{d}"/>' for d in paths)
        out.append(f'<symbol id="{sid}" viewBox="0 0 48 48"><path d="{poly}" style="fill:var(--bi-acc, {A[acc]});stroke:none"/>'
                   f'<g fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">{lines}</g></symbol>')
    return '<svg class="bi-sprite" width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">' + ''.join(out) + '</svg>'


def bi(sid):
    return f'<svg class="bi" aria-hidden="true" focusable="false"><use href="#{sid}"/></svg>'


def apply(html):
    if '<footer' not in html and 'qm__alt' not in html:
        return html
    # the quote section's contact chips (and the same list on other pages)
    def chips(m):
        ul = m.group(0)
        ul = re.sub(r'<svg aria-hidden="true"><use href="#i-wa"/></svg>', bi('bi-wa'), ul)
        ul = re.sub(r'<svg aria-hidden="true"><use href="#wi-phone"/></svg>', bi('bi-phone'), ul)
        ul = re.sub(r'<svg aria-hidden="true"><use href="#wi-mail"/></svg>', bi('bi-mail'), ul)
        return ul
    html = re.sub(r'<ul [^>]*class="qm__alt[^"]*"[^>]*>.*?</ul>', chips, html, flags=re.S)
    # the footer
    i = html.find('<footer')
    if i >= 0:
        f = html[i:]
        f = re.sub(r'<svg class="fe__ic" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M3\.5 6\.5.*?</svg>', bi('bi-mail').replace('class="bi"', 'class="bi fe__ic"'), f, count=1, flags=re.S)
        f = re.sub(r'<svg class="fe__ic" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6\.5 3\.5.*?</svg>', bi('bi-phone').replace('class="bi"', 'class="bi fe__ic"'), f, count=1, flags=re.S)
        f = re.sub(r'<svg class="fe__ic" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 21.*?</svg>', bi('bi-pin').replace('class="bi"', 'class="bi fe__ic"'), f, count=1, flags=re.S)
        f = re.sub(r'(<a class="fe__wa"[^>]*>)<svg aria-hidden="true"><use href="#i-wa"/></svg>', lambda m: m.group(1) + bi('bi-wa'), f)
        f = re.sub(r'(<a class="fe__wa fe__ig"[^>]*>)<svg viewBox="0 0 24 24" aria-hidden="true">.*?</svg>', lambda m: m.group(1) + bi('bi-ig'), f, flags=re.S)
        # v323 the team's hours: a clock, "Team on site" as a label, the days and hours under it, and a live
        # "team in now" pill while it is Monday–Friday 9:00–18:00 in Lisbon (landing.js v323)
        def hours(m):
            txt = m.group(1)
            k = re.match(r'(Team on site|Equipa no local)\s+(.*)$', txt)
            if not k:
                return m.group(0)
            lab, val = k.group(1), k.group(2)
            val = val[0].upper() + val[1:]
            now = 'Team in now' if lab.startswith('Team') else 'Equipa presente agora'
            return (f'<p class="fe__hours" data-acf="hours">{bi("bi-clock").replace(chr(34) + "bi" + chr(34), chr(34) + "bi fe__ic" + chr(34))}'
                    f'<span class="fe__hours-t"><span class="fe__hours-l">{lab}</span><span class="fe__hours-v">{val}</span>'
                    f'<span class="fe__now" hidden data-team-now>{now}</span></span></p>')
        f = re.sub(r'<p data-acf="hours">([^<]*)</p>', hours, f, count=1)
        html = html[:i] + f
    if 'class="bi-sprite"' not in html:
        html = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + sprite(), html, count=1)
    return html
