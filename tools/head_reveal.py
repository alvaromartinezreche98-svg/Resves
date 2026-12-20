"""Section heads enter as one wave (user, 2026-12-15): on every page, in every section, the top title (eyebrow),
the main title and the description load in that order, a short beat apart.

Build side. For each section in <main> (the hero included) the head trio is found and marked:
  data-hr="0" eyebrow · data-hr="1" title (h1/h2) · data-hr="2" description
The trio's older entrances are taken off those three elements only, so nothing animates twice: data-m / data-m-k,
the section classes *__in and sf-in. The rest of each section (cards, buttons, lists…) keeps its own motion.
Runtime: landing.js "v900 head reveal" (one IntersectionObserver, waits for the preloader) + landing.css; the other
text systems in landing.js (word lines, eyebrow tracking, m-auto) skip [data-hr].
"""
import re
from html.parser import HTMLParser

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr', 'use', 'path'}
EYEBROW = re.compile(r'\b(label|eyebrow|[a-z0-9]+__(kicker|pill|label|lab|tab))\b')
DESC = re.compile(r'(lead|__sub\b|__intro|__text\b|__note|__desc|hm-lead)')
NOT_DESC = re.compile(r'(price|rating|label|eyebrow|btn|__cta|__facts|__stats)')
OLD = re.compile(r'\s*\b[a-z0-9]+__in\b|\s*\bsf-in\b')


class Node:
    __slots__ = ('tag', 'attrs', 'start', 'end_start', 'parent', 'kids')

    def __init__(self, tag, attrs, start, parent):
        self.tag, self.attrs, self.start, self.parent, self.kids = tag, dict(attrs), start, parent, []
        self.end_start = None

    @property
    def cls(self):
        return self.attrs.get('class') or ''


class Tree(HTMLParser):
    def __init__(self, src):
        super().__init__(convert_charrefs=False)
        self.lines = [0] + [m.end() for m in re.finditer('\n', src)]
        self.root = Node('#root', {}, 0, None)
        self.cur = self.root
        self.feed(src)

    def off(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.off(), self.cur)
        self.cur.kids.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.kids.append(Node(tag, attrs, self.off(), self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            n.end_start = self.off()
            self.cur = n.parent


def walk(n):
    for k in n.kids:
        yield k
        yield from walk(k)


def first(n, pred):
    return next((k for k in walk(n) if pred(k)), None)


def hidden(n):
    while n is not None:
        if n.attrs.get('aria-hidden') == 'true' or 'hidden' in n.attrs or n.tag in ('dialog', 'template', 'svg'):
            return True
        n = n.parent
    return False


def _near(x, h):
    """x shares the title's block: same parent, or the parent's parent (head wrapper + aside)."""
    anc = h.parent
    for _ in range(2):
        if anc is None:
            return False
        n = x
        while n is not None and n is not anc:
            n = n.parent
        if n is anc:
            return True
        anc = anc.parent
    return False


def _ancestors(n):
    n = n.parent
    while n is not None:
        yield n
        n = n.parent


def trio(box):
    order = list(walk(box))
    h = next((k for k in order if k.tag in ('h1', 'h2') and not hidden(k) and not any('lg__doc' in a.cls for a in _ancestors(k))), None)
    if not h:
        return None
    i = order.index(h)
    inside_h = set(id(k) for k in walk(h))
    eb = next((k for k in reversed(order[:i]) if k.tag in ('p', 'span') and EYEBROW.search(k.cls) and not hidden(k)
               and not any(EYEBROW.search(p.cls) for p in [k.parent] if p) and _near(k, h)), None)
    ds = None
    for k in order[i + 1:]:
        if id(k) in inside_h:
            continue
        if k.tag in ('h1', 'h2', 'h3', 'ul', 'ol', 'figure', 'form', 'a', 'button') or (k.tag == 'p' and 'btn' in k.cls):
            break
        if hidden(k) or not _near(k, h):
            continue
        key = k.cls + ' ' + k.attrs.get('data-acf', '')
        if NOT_DESC.search(k.cls):
            continue
        if k.tag == 'p' and (DESC.search(key) or (not k.cls and k.parent is h.parent)):
            ds = k
            break
        if k.tag == 'div' and DESC.search(key):
            ds = k
            break
    return eb, h, ds


def mark_tag(tag, k):
    tag = re.sub(r'\sdata-m(-k|-words)?="[^"]*"', '', tag)
    tag = re.sub(r'\sstyle="--k:\d+"', '', tag)

    def fix(m):
        c = OLD.sub('', m.group(1)).strip()
        return f' class="{c}"' if c else ''
    tag = re.sub(r'\sclass="([^"]*)"', fix, tag, count=1)
    return tag[:-1].rstrip('/') + f' data-hr="{k}">' if not tag.endswith('/>') else tag[:-2] + f' data-hr="{k}"/>'


def apply(html):
    a, b = html.find('<main'), html.rfind('</main>')
    if a < 0 or b < 0 or 'data-hr=' in html:
        return html
    tree = Tree(html)
    main = first(tree.root, lambda k: k.tag == 'main')
    if not main:
        return html
    boxes = [k for k in walk(main) if k.tag in ('section', 'header') and not hidden(k) and not any(a.tag == 'article' for a in _ancestors(k)) and 'lg__doc' not in k.cls
             and not any('lg__doc' in a.cls for a in _ancestors(k))]
    # 2026-12-18: a block inside a section with its own labelled title (contact "Book a visit") gets its own wave —
    # not inside a hero (their second titles move with the hero's own motion)
    boxes += [k for k in walk(main) if k.tag == 'div' and 'aria-labelledby' in k.attrs and not hidden(k)
              and not any('data-sf-hero' in a.attrs or 'mj' in a.cls.split() for a in _ancestors(k))]
    h1 = first(main, lambda k: k.tag == 'h1' and not hidden(k))
    if h1 is not None and h1.parent is not None:
        boxes.insert(0, h1.parent.parent or h1.parent)      # a page title outside any section (blog, thank-you)
    # a section inside a section: the inner one only when the outer has no title of its own before it
    edits = {}
    seen = set()
    for box in boxes:
        t = trio(box)
        if not t:
            continue
        eb, h, ds = t
        if id(h) in seen:
            continue
        seen.add(id(h))
        k = 0
        for el in (eb, h, ds):
            if el is None:
                continue
            end = html.index('>', el.start) + 1
            edits[el.start] = (end, mark_tag(html[el.start:end], k))
            k += 1
    for start in sorted(edits, reverse=True):
        end, new = edits[start]
        html = html[:start] + new + html[end:]
    return html
