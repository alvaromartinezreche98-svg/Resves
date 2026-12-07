"""v229 offices page: section titles in one size, sentence case, revealed line by line by a marker bar
(ref ownthepatch.co.uk). Build side: marks the titles; landing.js splits them into lines at run time and draws a bar
per line (transform only); landing.css v229 holds the type and the motion.
  hm          one size (--fs-hm), sentence case, the small aside words at full size, lines flow as one sentence
  data-hm     + the marker reveal (not on the intro title, which keeps its own scroll-driven word reveal)
"""
import re

PAGES = ('private-offices/index.html', 'pt/escritorios-privados/index.html', 'the-space/index.html', 'pt/o-espaco/index.html', 'contact/index.html', 'pt/contacto/index.html', 'about/index.html', 'pt/sobre-nos/index.html', 'membership/index.html', 'pt/planos/index.html')   # v334: Features titles like the offices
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
# v671: a fuller workspace scene in the client's icon family (bold line + slanted colour blocks): office chair, desk
# with a drawer, laptop, desk lamp and a plant; the lines draw one by one, then the colour blocks slide in
# v727: a calmer private office (on request: it was too busy) — the open door with its plate, and a desk with a laptop,
# on one floor line; two colour blocks only
# v735 the private-office scene redrawn in the site's icon language: soft rounded corners everywhere, thinner line,
# the same soft circle behind the drawing as the About / Features icons
ORB_PATHS = ['M24 124h152',                                                                    # the floor
             'M42 124V35a6 6 0 0 1 6-6h28a6 6 0 0 1 6 6v89',                                   # the door frame, rounded head
             'M82 31.5l11 5.2a4 4 0 0 1 2.3 3.6v71.4a4 4 0 0 1-2.3 3.6L82 120.5',              # the door, open
             'M89.5 74v7',                                                                     # its handle
             'M55.5 38h13a2.5 2.5 0 0 1 2.5 2.5v5a2.5 2.5 0 0 1-2.5 2.5h-13a2.5 2.5 0 0 1-2.5-2.5v-5a2.5 2.5 0 0 1 2.5-2.5z',   # the plate
             'M59.8 41.4a2.2 2.2 0 0 1 4.4.4c0 1.5-4.4 2.4-4.4 4h4.4',                         # a small "2"
             'M112 93h56M118 93v31M162 93v31',                                                 # the desk
             'M126 93l4.6-15.4a3 3 0 0 1 2.9-2.1h18.6a1.6 1.6 0 0 1 1.5 2.1L149 93',          # the laptop, rounded screen
             'M143 93h12',                                                                     # its base on the desk
             'M114.6 85.5h7.8l-1 6.2a1.6 1.6 0 0 1-1.6 1.3h-2.6a1.6 1.6 0 0 1-1.6-1.3z',       # a small pot
             'M118.5 85.5c0-3.2-1.6-5.6-4.6-6.6M118.5 85.5c0-3.8 2-6.6 5.4-7.4']              # two leaves
ORB_ACCENTS = [('un__acc--c', '<circle cx="104" cy="80" r="44"/>'),                                    # the soft circle (as every icon)
               ('un__acc--y', '<path d="M48.5 32h27a3 3 0 0 1 3 3v87h-33V35a3 3 0 0 1 3-3z"/>'),    # warm light inside the open door
               ('un__acc--y', '<path d="M134.5 78h16.5l-4.4 14h-16.3z"/>'),
               ('un__acc--s', '<path d="M115.5 86.5h6l-.8 5.4h-4.4z"/>')]                               # the pot, sage                     # the laptop's screen
ORB_LABEL = {'en': "Next: what's included", 'pt': 'Seguinte: serviços incluídos'}


def orb(lang):
    acc = ''.join(el.replace(' ', f' class="un__acc {c}" style="--ai:{i}" ', 1) for i, (c, el) in enumerate(ORB_ACCENTS))
    paths = ''.join(f'<path pathLength="1" style="--pi:{i}" d="{d}"/>' for i, d in enumerate(ORB_PATHS))
    return (f'\n        <a class="un__orb" href="#included" data-un-orb aria-label="{ORB_LABEL[lang]}">'
            f'<svg viewBox="20 22 160 106" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true" focusable="false"><g class="un__accs" stroke="none">{acc}</g>{paths}</svg></a>')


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

