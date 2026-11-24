"""v283 page-level speed fixes applied to every staged page (after the content tools):
- the intro's still photo only downloads when the intro actually plays (once per session): its src/srcset wait in
  data-* and a one-line script right after it swaps them in while <html> has .is-preloading (set in <head>).
"""
import re


def apply(html):
    def still(m):
        tag = m.group(0)
        tag = re.sub(r'\s(src|srcset)="', r' data-\1="', tag)
        tag = tag.replace(' fetchpriority="high"', '')
        swap = ('<script>(function(i){if(document.documentElement.classList.contains("is-preloading")&&i){'
                'if(i.dataset.srcset)i.srcset=i.dataset.srcset;i.src=i.dataset.src;i.fetchPriority="high"}})'
                '(document.currentScript.previousElementSibling)</script>')
        return tag + swap
    return re.sub(r'<img class="preloader__still[^>]*>', still, html, count=1)
