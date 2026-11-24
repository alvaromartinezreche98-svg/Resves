"""v229 offices page: section titles in one size, sentence case, revealed line by line by a marker bar
(ref ownthepatch.co.uk). Build side: marks the titles; landing.js splits them into lines at run time and draws a bar
per line (transform only); landing.css v229 holds the type and the motion.
  hm          one size (--fs-hm), sentence case, the small aside words at full size, lines flow as one sentence
  data-hm     + the marker reveal (not on the intro title, which keeps its own scroll-driven word reveal)
"""
import re

PAGES = ('private-offices/index.html', 'pt/escritorios-privados/index.html')
MARKER = ('included_title', 'offices_title', 'location_title', 'community_title', 'faq_title', 'quote_title')
FLAT = ('intro_statement',)


def split_sub(m):
    """v254 hero subline: two lines (.uh__sl), each word its own span (.sw, --wi) for a word-by-word entrance"""
    open_tag, inner = m.group(1), m.group(2)
    if 'class="sw"' in inner:
        return m.group(0)
    inner = re.sub(r'</?mark[^>]*>', '', inner)            # the old highlight is plain text now
    lines, i, out = re.split(r'<br\s*/?>', inner), 0, []
    for k, line in enumerate(lines):
        words = []
        for w in line.split():
            words.append(f'<span class="sw" style="--wi:{i}">{w}</span>'); i += 1
        out.append(f'<span class="uh__sl uh__sl--{k + 1}">' + ' '.join(words) + '</span>')
    return open_tag + ' '.join(out) + '</p>'


# v257 section 02: a desk-and-chair line drawing (stroke-draw) on a cream circle, bottom-left; the circle is a real
# link to the next section, ready to become a scroll trigger / transition element later
ORB_PATHS = ['M58 22a13 13 0 0 1 26 0v30a13 13 0 0 1-26 0z', 'M71 65v24', 'M55 101l16-12 16 12',
             'M16 72h128', 'M27 72v48', 'M133 72v48', 'M106 72V57h22v15', 'M109 57c-8-3-7-15 2-14c0-9 14-10 15-2c9-1 11 11 3 16']
ORB_LABEL = {'en': "Next: what's included", 'pt': 'Seguinte: serviços incluídos'}


def orb(lang):
    paths = ''.join(f'<path pathLength="1" style="--pi:{i}" d="{d}"/>' for i, d in enumerate(ORB_PATHS))
    return (f'\n        <a class="un__orb" href="#included" data-un-orb aria-label="{ORB_LABEL[lang]}">'
            f'<svg viewBox="0 0 160 130" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true" focusable="false">{paths}</svg></a>')


def apply(html, dest):
    if dest not in PAGES:
        return html
    if 'data-un-orb' not in html:
        html = re.sub(r'(<a class="un__caption"[^>]*>.*?</a>)', lambda m: m.group(1) + orb('pt' if dest.startswith('pt/') else 'en'), html, count=1, flags=re.S)
    html = re.sub(r'(<p class="uh__sub"[^>]*>)(.*?)</p>', split_sub, html, count=1, flags=re.S)
    def mark(m):
        tag = m.group(0)
        key = re.search(r'data-acf="([^"]+)"', tag).group(1)
        if key not in MARKER + FLAT:
            return tag
        tag = re.sub(r'class="([^"]*)"', lambda c: f'class="{c.group(1)} hm"', tag, count=1) if 'class="' in tag else tag.replace('<h2', '<h2 class="hm"', 1)
        return tag[:-1] + (' data-hm>' if key in MARKER else '>')
    return re.sub(r'<h2\b[^>]*data-acf="[^"]+"[^>]*>', mark, html)
