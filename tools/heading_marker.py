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
ORB_PATHS = ['M33 44a10 10 0 0 1 10-10h14a10 10 0 0 1 10 10v28H33z',      # chair back
             'M27 80h46',                                                   # seat
             'M50 80v18M33 116l17-18 17 18M50 98v18',                       # stem and base
             'M80 72h114M80 80h114',                                        # desk top
             'M86 80v44M188 80v44M150 80v20h38',                           # legs and the drawer
             'M110 72l6-28h36l-6 28',                                       # laptop (from behind)
             'M164 72h18M173 72l-9-26 17-11',                               # lamp: base and arm
             'M179 36l15-8 6 12-16 7z',                                     # lamp shade (on the arm's end)
             'M88 72l2-12h16l2 12',                                         # plant pot
             'M98 60c-2-9-9-13-15-13c1 7 6 12 15 13M98 60c1-10 6-15 11-16c-1 8-5 14-11 16M98 60V44']   # leaves
ORB_ACCENTS = [('un__acc--s', '38,52 72,52 64,84 30,84'),                  # sand behind the chair
               ('un__acc--y', '124,40 156,40 150,66 118,66'),               # yellow behind the laptop
               ('un__acc--g', '90,36 110,36 104,58 84,58')]                 # green behind the plant
ORB_LABEL = {'en': "Next: what's included", 'pt': 'Seguinte: serviços incluídos'}


def orb(lang):
    acc = ''.join(f'<polygon class="un__acc {c}" style="--ai:{i}" points="{pt}"/>' for i, (c, pt) in enumerate(ORB_ACCENTS))
    paths = ''.join(f'<path pathLength="1" style="--pi:{i}" d="{d}"/>' for i, d in enumerate(ORB_PATHS))
    return (f'\n        <a class="un__orb" href="#included" data-un-orb aria-label="{ORB_LABEL[lang]}">'
            f'<svg viewBox="0 0 200 130" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" '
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

