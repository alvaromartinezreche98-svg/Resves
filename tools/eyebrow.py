"""Eyebrow v2 (two parts): turns each section eyebrow `<p class="label …">TEXT</p>` into
  <p class="label eyebrow …"><span class="eyebrow__pill">PART 1</span> <span class="eyebrow__title">PART 2</span></p>
without changing the text:
  pill  = the section's number, 01, 02 … in page order (decorative: aria-hidden), as in the reference ("01 HOME")
  title = the label's own text, unchanged ("All-inclusive · Ready from day one · No hidden hassles", "About · 01", "Memberships")
Utility labels are left alone (spans; labels inside dialogs, cards' small captions: muted, tm__label, og__find, quote-bar).
The hero kicker (.uh__kicker) is an eyebrow too. Applied to every page by tools/stage.py.
"""
import html, re

SKIP = ('muted', 'tm__label', 'og__find', 'quote-bar', 'eyebrow')
TAG = re.compile(r'<(p|h3) class="((?:label|uh__kicker)(?: [^"]*)?)"([^>]*)>([^<]+)</\1>')

def split(text, number):
    """pill = the section's number (01, 02 … in page order: the same for every eyebrow of one section),
    title = the label's text exactly as written"""
    return f'{number:02d}', text.strip(), True

def apply(page):
    body_i = page.find('<main')
    main_j = page.find('</main>')
    sections = [m.start() for m in re.finditer(r'<section\b[^>]*>', page) if not re.search(r'\shidden[\s>]', m.group(0))]   # hidden blocks take no number
    dialogs = [(m.start(), page.find('</dialog>', m.start())) for m in re.finditer(r'<dialog\b', page)]
    out, last = [], 0
    for m in TAG.finditer(page):
        tag, cls, attrs, text = m.groups()
        classes = cls.split()
        if any(c in SKIP for c in classes) or any(a <= m.start() <= b for a, b in dialogs):
            continue
        if '·' not in text and len(text) > 48:
            continue
        # section number: the enclosing top-level <section> in <main> (footer = the last number + 1)
        before = [s for s in sections if body_i <= s < m.start() and s < main_j]
        n = len(before) if before else 1
        if m.start() > main_j:
            n = len([s for s in sections if body_i <= s < main_j]) + 1
        pill, title, decorative = split(html.unescape(text), n)
        pill_attr = ' aria-hidden="true"' if decorative else ''
        new = (f'<{tag} class="{cls} eyebrow"{attrs}><span class="eyebrow__pill"{pill_attr}>{html.escape(pill, quote=False)}</span>'
               f' <span class="eyebrow__title">{html.escape(title, quote=False)}</span></{tag}>')
        out.append(page[last:m.start()]); out.append(new); last = m.end()
    out.append(page[last:])
    return ''.join(out)
