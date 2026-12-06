"""v712: on the Private offices page the pinned What's included stage keeps only What's included; the offices (pricing)
and Location blocks move out of it into a plain section right after it, so they scroll like every other section."""
import re

PAGES = ('private-offices/index.html', 'pt/escritorios-privados/index.html')


def _block(html, start):
    """the balanced <div …>…</div> starting at index `start`"""
    depth, i = 0, start
    for m in re.finditer(r'<(/?)div\b[^>]*>', html[start:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return start, start + m.end()
    raise ValueError('unbalanced')


def apply(html, dest):
    if dest not in PAGES or 'class="section wi wi--flow"' in html:
        return html
    i = html.find('<section class="wi" id="included"')
    if i < 0:
        return html
    j = html.index('</section>', html.index('<div class="wi__zoom', i))
    sec = html[i:j]
    parts = []
    for marker in ('<div class="po2"', '<div class="og"'):
        k = sec.find(marker)
        if k < 0:
            return html
        a, b = _block(sec, k)
        parts.append(sec[a:b]); sec = sec[:a] + sec[b:]
    sec = re.sub(r'\s*<span class="wi__anchor" id="(?:offices|location)"[^>]*></span>', '', sec)
    po, og = parts
    flow = (f'\n  <!-- v712 offices + Location: plain sections after the pinned What\'s included -->'
            f'\n  <section class="section wi wi--flow" id="offices" data-tone="paper" aria-label="Offices">\n    {po}\n  </section>'
            f'\n  <section class="section wi wi--flow" id="location" data-tone="paper" aria-labelledby="location-title">\n    {og}\n  </section>')
    end = j + len('</section>')
    return html[:i] + sec + html[j:end] + flow + html[end:]
