"""Motion system, markup side: marks entrance roles with data-m at build (tools/stage.py runs it on every page),
so the hidden start state is in CSS from the first paint (no flash, no layout shift: transform/opacity/clip only).

  data-m="label"    small labels / eyebrows         subtle fade-up
  data-m="heading"  section headings (h2, card-group titles)  clip reveal rising out of its own box
  data-m="text"     descriptions and the rest of a head/copy block (lead, intro, links, address, actions): fade-up
  data-m="image"    figures and map cards           clip-path reveal from below + the picture settles from a small zoom
  data-m="stagger"  grids and lists                 children enter one after another (eased, capped delays)
  data-m-k="n"      order inside a head/copy block (label → heading → text …), so a block reads as one wave

Left to their own choreography (never marked, so nothing animates twice): the hero (masked line reveal), the pinned
scenes (.wi .st .cx), Community (.tm), FAQ (.fq), the quote form (.qm), footer, dialogs, and anything that already has
an entrance class (*__in, sf-in, reveal, sf-reveal).
"""
import re
from html.parser import HTMLParser

EXCLUDE_ANCESTOR = {'sf-hero', 'wi', 'st', 'cx', 'tm', 'fq', 'qm', 'og', 'po2', 'modal', 'preloader', 'quote-bar', 'faq__a', 'lg__doc', 'uh', 'un', 'ahs'}
OWN_ENTRANCE = re.compile(r'(__in\b|\bsf-in\b|\breveal\b|\bsf-reveal\b|\bw\b)')
BLOCK = re.compile(r'(__head\b|__copy\b|\bmb__more-head\b)')                  # a heading block: its children enter as one sequence
STAGGER = re.compile(r'(__grid\b|__list\b|\bmb__more-list\b|\bftr__bento\b|\blgs__grid\b)')   # v541: .ftr__row has its own entrance
IMAGE_BOX = re.compile(r'(\bct__map\b)')
NOT_STAGGER = {'ct__grid', 'vl__grid'}           # layout grids of two blocks: each block animates on its own
TEXT_BOX = re.compile(r'(\bcmp__wrap\b|\bcmp__vat\b)')
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


class Marker(HTMLParser):
    def __init__(self, src):
        super().__init__(convert_charrefs=False)
        self.src = src
        self.lines = [0]
        for m in re.finditer('\n', src): self.lines.append(m.end())
        self.stack = []          # (tag, classes, role)
        self.inserts = []        # (offset, text)
        self.in_main = False
        self.block_k = []        # counters for open head/copy blocks

    def src_offset(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get('class', '') or ''
        classes = set(cls.split())
        role, k = None, None
        if tag == 'main': self.in_main = True
        parent = self.stack[-1] if self.stack else None
        blocked = (not self.in_main or tag in ('dialog', 'footer')
                   or any(c in EXCLUDE_ANCESTOR for _, cs, _ in self.stack for c in cs)
                   or any(r in ('stagger', 'image', 'text', 'heading', 'label') for _, _, r in self.stack)
                   or any(t == 'dialog' or t == 'footer' for t, _, _ in self.stack)
                   or classes & EXCLUDE_ANCESTOR or OWN_ENTRANCE.search(cls) or 'hidden' in a or a.get('data-m'))
        if not blocked and tag not in VOID:
            in_block = parent is not None and BLOCK.search(' '.join(parent[1]))
            if STAGGER.search(cls) and not classes & NOT_STAGGER:
                role = 'stagger'
            elif tag == 'figure' or IMAGE_BOX.search(cls):
                role = 'image'
            elif 'label' in classes or 'eyebrow' in classes:
                role = 'label'
            elif tag in ('h1', 'h2') or (tag == 'h3' and re.search(r'__(title|h)\b', cls)):
                role = 'heading'
            elif tag == 'p' and 'mb__more-title' in classes:
                role = 'heading'   # v214: Other Solutions' big line rises like a heading
            elif in_block or (re.search(r'__more(?![-\w])', cls) and 'mb__more' not in classes) or TEXT_BOX.search(cls):   # v214: .mb__more is a layout (head + list), not one text block
                role = 'text'
            if role and in_block:
                k = self.block_k[-1]; self.block_k[-1] += 1
        if role:
            ins = f' data-m="{role}"' + (f' data-m-k="{min(k, 7)}"' if k is not None else '')
            # insert right after the tag name
            off = self.src_offset() + 1 + len(tag)
            self.inserts.append((off, ins))
        if tag not in VOID:
            self.stack.append((tag, classes, role))
            if BLOCK.search(cls): self.block_k.append(0)

    def handle_endtag(self, tag):
        if tag == 'main': self.in_main = False
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                for t, cs, _ in self.stack[i:]:
                    if BLOCK.search(' '.join(cs)) and self.block_k: self.block_k.pop()
                del self.stack[i:]
                break


def apply(page):
    m = Marker(page)
    m.feed(page)
    out, last = [], 0
    for off, ins in sorted(m.inserts):
        out.append(page[last:off]); out.append(ins); last = off
    out.append(page[last:])
    return ''.join(out)


# ---------- v228 headings: word-by-word masked reveal ----------
# Every data-m="heading" is split at build into words: <span class="mw"><span class="mw__i" style="--wd:…">word</span></span>.
# Each word rises out of its own mask (transform + opacity only); the delay per word is eased (gaps shrink along the
# line, capped), so a heading reads as one wave. Words inside an accent (.tw-hl, em, mark, .uh__mark) get mw--acc and
# arrive with a small settle. Only text nodes are wrapped; the heading's own markup (small asides, highlights, image
# slots) stays as it is, and the spaces stay outside the spans so the line still wraps and balances normally.
HEADING = re.compile(r'<(h[1-6]|p)\b([^>]*\bdata-m="heading"[^>]*)>(.*?)</\1>', re.S)
TOKEN = re.compile(r'(<[^>]+>)')
ACCENT = re.compile(r'class="[^"]*\b(tw-hl|uh__mark|mk)\b')


def word_delay(i):
    return min(620, round(58 * i ** 0.82))        # ms: 0, 58, 103, 143, 180, 215 … capped


def split_heading(m):
    tag, attrs, inner = m.group(1), m.group(2), m.group(3)
    if 'data-m-words' in attrs or 'class="mw' in inner:
        return m.group(0)
    out, stack, i = [], [], 0
    for part in TOKEN.split(inner):
        if not part:
            continue
        if part.startswith('<'):
            name = re.match(r'</?\s*([a-zA-Z0-9]+)', part)
            name = name.group(1).lower() if name else ''
            if part.startswith('</'):
                if stack: stack.pop()
            elif not part.endswith('/>') and name not in VOID:
                stack.append((name, bool(ACCENT.search(part)) or name in ('em', 'mark'), 'visually-hidden' in part or name in ('svg', 'script')))
            out.append(part)
            continue
        if any(skip for _, _, skip in stack):
            out.append(part); continue
        acc = any(a for _, a, _ in stack)
        for w in re.split(r'(\s+)', part):
            if not w:
                continue
            if w.isspace():
                out.append(w); continue
            cls = 'mw mw--acc' if acc else 'mw'
            out.append(f'<span class="{cls}"><span class="mw__i" style="--wd:{word_delay(i)}ms">{w}</span></span>')
            i += 1
    if i < 2:
        return m.group(0)                          # one word: the block reveal is enough
    return f'<{tag}{attrs} data-m-words>' + ''.join(out) + f'</{tag}>'


_apply_marks = apply


def apply(page):
    page = _apply_marks(page)
    return HEADING.sub(split_heading, page)
