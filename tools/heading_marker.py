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
# v701: a private office, drawn more naturally: an open door (with its plate and a warm light inside), a window, a desk
# with a drawer, a laptop and a small plant, an office chair at it — all standing on one floor line
ORB_PATHS = ['M6 124h190',                                                  # the floor
             'M14 124V26h38v98',                                            # the door frame
             'M52 26l14 7v84l-14 7',                                        # the door, open
             'M62 76v6',                                                    # its handle
             'M26 34h14v9H26z',                                             # the number plate
             'M30.5 36.5a2.2 2.2 0 0 1 4.3.5c0 1.6-4.3 2.8-4.3 4.6h4.3',   # a small "2"
             'M86 30h48v36H86zM110 30v36M86 48h48',                         # the window
             'M80 88h80M84 88v36M156 88v36M134 88v16h22',                   # the desk, its legs and drawer
             'M98 88l5-17h24l-5 17',                                        # the laptop
             'M140 88l1-7h10l1 7',                                          # a small pot
             'M146 81c-2-6-6-8-9-8c1 4 4 7 9 8M146 81c1-7 5-10 9-10c-1 5-4 8-9 10',   # its leaves
             'M168 66a6 6 0 0 1 6-6h10a6 6 0 0 1 6 6v20h-22z',              # the chair's back
             'M164 92h30M179 92v12M167 124l12-20 12 20M179 104v20']        # its seat, stem and base
ORB_ACCENTS = [('un__acc--y', '18,30 50,30 50,122 18,122'),                 # warm light inside the open door
               ('un__acc--s', '92,36 132,36 128,62 88,62'),                 # sage in the window
               ('un__acc--y', '105,72 126,72 122,86 101,86'),               # the laptop's screen
               ('un__acc--g', '172,64 192,64 188,84 168,84')]               # the chair
ORB_LABEL = {'en': "Next: what's included", 'pt': 'Seguinte: serviços incluídos'}


def orb(lang):
    acc = ''.join(f'<polygon class="un__acc {c}" style="--ai:{i}" points="{pt}"/>' for i, (c, pt) in enumerate(ORB_ACCENTS))
    paths = ''.join(f'<path pathLength="1" style="--pi:{i}" d="{d}"/>' for i, d in enumerate(ORB_PATHS))
    return (f'\n        <a class="un__orb" href="#included" data-un-orb aria-label="{ORB_LABEL[lang]}">'
            f'<svg viewBox="0 0 200 130" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" '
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

