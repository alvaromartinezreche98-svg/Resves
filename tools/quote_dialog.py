"""v657: "Request a quote" opens a pop-up like "Book a visit" — the Private offices quote form (same fields, labels and
messages, EN + PT) in a <dialog id="quote">. stage.py adds it to every page that links to the offices' #quote and
points those links at it (no JS / old browsers: the link still goes to the form on the offices page)."""
import re
from pathlib import Path

PAGES = Path(__file__).resolve().parent.parent / 'pages'
SRC = {'en': 'private-offices.html', 'pt': 'pt/escritorios-privados.html'}
LINK = {'en': '/private-offices/#quote', 'pt': '/pt/escritorios-privados/#quote'}
_cache = {}


def _form(lang):
    if lang in _cache:
        return _cache[lang]
    s = (PAGES / SRC[lang]).read_text()
    i = s.index('id="quote"')
    f = re.search(r'<form class="form"[^>]*action="(?:/thank-you/quote/|/pt/obrigado/proposta/)".*?</form>', s[i:], re.S).group(0)
    f = re.sub(r'\s*data-acf="[^"]*"', '', f)
    f = f.replace('id="q-', 'id="qd-').replace('for="q-', 'for="qd-').replace('"q-', '"qd-').replace(' q-', ' qd-')
    # the team size as a dropdown, like the visit forms (v650)
    fs = re.search(r'<fieldset class="field field--pills span-2"><legend class="field__label"[^>]*>(.*?)</legend>.*?<span class="field__error" id="qd-size-e">(.*?)</span></fieldset>', f, re.S)
    if fs:
        vals = re.findall(r'name="team_size" value="([^"]*)"', fs.group(0))
        choose = 'Choose' if lang == 'en' else 'Escolha'
        opts = ''.join(f'<option value="{v}">{v}</option>' for v in vals)
        sel = (f'<div class="field span-2"><label class="field__label" for="qd-size">{fs.group(1)}</label>'
               f'<span class="sel"><select class="field__input" id="qd-size" name="team_size" required aria-describedby="qd-size-e">'
               f'<option value="" disabled selected>{choose}</option>{opts}</select></span>'
               f'<span class="field__error" id="qd-size-e">{fs.group(2)}</span></div>')
        f = f.replace(fs.group(0), sel)
    f = re.sub(r'(<div class="form__foot">.*?</button>)', lambda m: m.group(1) + f'<button class="link" type="button" data-close>{"Cancel" if lang == "en" else "Cancelar"}</button>', f, count=1, flags=re.S)
    _cache[lang] = f
    return f


def apply(html, dest):
    lang = 'pt' if dest.startswith('pt/') else 'en'
    link = f'href="{LINK[lang]}"'
    if link not in html or 'id="quote-dlg"' in html:
        return html
    btn = re.search(r'<a class="btn[^"]*"[^>]*' + re.escape(link) + r'[^>]*>(.*?)</a>', html, re.S)
    title = re.sub(r'<[^>]+>', '', btn.group(1)).strip() if btn else ('Request a quote' if lang == 'en' else 'Peça uma proposta')
    lab = re.search(r'<dialog class="modal" id="visit".*?<p class="label[^"]*">(.*?)</p>', html, re.S)
    label = lab.group(1) if lab else 'Rua Saraiva de Carvalho 1C · Lisboa'
    close = 'Close' if lang == 'en' else 'Fechar'
    dlg = (f'<dialog class="modal modal--quote" id="quote-dlg" aria-labelledby="quote-dlg-title">\n'
           f'  <div class="modal__head">\n    <div><p class="label muted">{label}</p><h2 class="modal__title" id="quote-dlg-title">{title}</h2></div>\n'
           f'    <button class="modal__close" type="button" data-close aria-label="{close}"><svg aria-hidden="true"><use href="#i-close"/></svg></button>\n  </div>\n'
           f'  <div class="modal__body">\n    {_form(lang)}\n  </div>\n</dialog>\n')
    html = re.sub(r'(<a class="btn[^"]*"[^>]*)' + re.escape(link) + r'(?![^>]*data-open-dialog)', lambda m: m.group(1) + link + ' data-open-dialog="quote-dlg"', html)
    k = html.find('<dialog class="modal" id="visit"')
    k = k if k >= 0 else html.rindex('</body>')
    return html[:k] + dlg + html[k:]


def page_form(html, dest):
    """v666: the offices page's own quote form (#quote) styled like the Contact form — its team size as a dropdown too."""
    if dest not in ('private-offices/index.html', 'pt/escritorios-privados/index.html'):
        return html
    lang = 'pt' if dest.startswith('pt/') else 'en'
    i = html.find('id="quote"')
    if i < 0:
        return html
    j = html.find('</section>', i)
    sec = html[i:j]
    fs = re.search(r'<fieldset class="field field--pills span-2"><legend class="field__label" id="q-size">(.*?)</legend>.*?<span class="field__error" id="q-size-e">(.*?)</span></fieldset>', sec, re.S)
    if not fs:
        return html
    vals = re.findall(r'name="team_size" value="([^"]*)"', fs.group(0))
    choose = 'Choose' if lang == 'en' else 'Escolha'
    opts = ''.join(f'<option value="{v}">{v}</option>' for v in vals)
    sel = (f'<div class="field"><label class="field__label" for="q-size">{fs.group(1)}</label>'
           f'<span class="sel"><select class="field__input" id="q-size" name="team_size" required aria-describedby="q-size-e">'
           f'<option value="" disabled selected>{choose}</option>{opts}</select></span>'
           f'<span class="field__error" id="q-size-e">{fs.group(2)}</span></div>')
    sec = sec.replace(fs.group(0), sel)
    return html[:i] + sec + html[j:]
