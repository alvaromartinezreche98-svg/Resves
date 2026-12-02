"""v229 offices page: section titles in one size, sentence case, revealed line by line by a marker bar
(ref ownthepatch.co.uk). Build side: marks the titles; landing.js splits them into lines at run time and draws a bar
per line (transform only); landing.css v229 holds the type and the motion.
  hm          one size (--fs-hm), sentence case, the small aside words at full size, lines flow as one sentence
  data-hm     + the marker reveal (not on the intro title, which keeps its own scroll-driven word reveal)
"""
import re

PAGES = ('private-offices/index.html', 'pt/escritorios-privados/index.html', 'features/index.html', 'pt/o-espaco/index.html', 'contact/index.html', 'pt/contacto/index.html', 'about/index.html', 'pt/sobre-nos/index.html', 'memberships/index.html', 'pt/planos/index.html')   # v334: Features titles like the offices
MARKER = ('included_title', 'offices_title', 'location_title', 'community_title', 'faq_title', 'quote_title',
          'floors_title', 'features_title', 'questions_title', 'contact_title', 'book_title', 'plans_title', 'compare_title', 'partners_title', 'other_title')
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
ORB_PATHS = ['M47 46a16 16 0 0 1 32 0v28a16 16 0 0 1-32 0z',              # chair back (in front of the desk)
             'M63 90v11M49 113l14-12 14 12',                               # stem and the two feet
             'M12 57h35M79 57h71',                                          # desk top (broken by the chair)
             'M12 67h35M79 67h71',                                          # its underside
             'M15 57v57M147 57v57',                                         # legs
             'M115 57V43h19v14',                                            # pot
             'M117 43c-7-1-7-11 0-12c-2-8 8-11 11-5c5-4 12 1 8 7c6 2 4 11-3 10']  # leaves (v259: the dot removed)
ORB_LABEL = {'en': "Next: what's included", 'pt': 'Seguinte: serviços incluídos'}


def orb(lang):
    paths = ''.join(f'<path pathLength="1" style="--pi:{i}" d="{d}"/>' for i, d in enumerate(ORB_PATHS))
    return (f'\n        <a class="un__orb" href="#included" data-un-orb aria-label="{ORB_LABEL[lang]}">'
            f'<svg viewBox="0 0 160 130" fill="none" stroke="currentColor" stroke-width="3.6" stroke-linecap="butt" '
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


# v502 homepage: the section titles (not the hero / intro, not the footer) like the offices' — one size, sentence
# case, marker reveal. Their build-time word reveal (motion.py data-m-words) is taken off so the two don't stack.
HOME = ('index.html', 'pt/index.html')
HOME_IDS = ('about-title', 'ftr-title', 'mb-title', 'cx-title', 'lgs-title', 'community-title', 'ct-title', 'os-title')


def home(html, dest):
    if dest not in HOME:
        return html
    def flat(m):
        tag, inner = m.group(1), m.group(2)
        tag = re.sub(r'\s(data-m="[^"]*"|data-m-k="[^"]*"|data-m-words)', '', tag)
        tag = re.sub(r'class="([^"]*)"', lambda c: f'class="{c.group(1)} hm"', tag, count=1)
        inner = re.sub(r'<span class="mw(?: mw--acc)?"><span class="mw__i"[^>]*>(.*?)</span></span>', r'\1', inner, flags=re.S)
        inner = re.sub(r'\s*<br\s*/?>\s*', ' ', inner)
        return tag[:-1] + ' data-hm>' + inner + '</h2>'
    html = re.sub(r'(<p class="uh__sub"[^>]*>)(.*?)</p>', split_sub, html, count=1, flags=re.S)   # v506: the hero subline word by word, as on the offices
    ids = '|'.join(HOME_IDS)
    return re.sub(r'(<h2\b[^>]*\bid="(?:' + ids + r')"[^>]*>)(.*?)</h2>', flat, html, flags=re.S)

