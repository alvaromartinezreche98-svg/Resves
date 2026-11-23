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


def apply(html, dest):
    if dest not in PAGES:
        return html
    def mark(m):
        tag = m.group(0)
        key = re.search(r'data-acf="([^"]+)"', tag).group(1)
        if key not in MARKER + FLAT:
            return tag
        tag = re.sub(r'class="([^"]*)"', lambda c: f'class="{c.group(1)} hm"', tag, count=1) if 'class="' in tag else tag.replace('<h2', '<h2 class="hm"', 1)
        return tag[:-1] + (' data-hm>' if key in MARKER else '>')
    return re.sub(r'<h2\b[^>]*data-acf="[^"]+"[^>]*>', mark, html)
