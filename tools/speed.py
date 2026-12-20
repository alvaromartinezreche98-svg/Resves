"""v283 page-level speed fixes applied to every staged page (after the content tools):
- the intro's still photo only downloads when the intro actually plays (once per session): its src/srcset wait in
  data-* and a one-line script right after it swaps them in while <html> has .is-preloading (set in <head>).
"""
import re

# v311: what can wait until the intro is done (it competes with the intro's scripts on a slow phone network):
# the posters of the hero's later slides and the raster icons of the old sprite. A small script restores them once the
# preloader is done, the page has loaded, or after 2.5 s — whichever comes first.
LATER = ('<script>(function(){var done=false;function go(){if(done)return;done=true;'
         'document.querySelectorAll("video[data-poster]").forEach(function(v){v.poster=v.dataset.poster;v.removeAttribute("data-poster")});'
         'document.querySelectorAll("image[data-href]").forEach(function(i){i.setAttribute("href",i.getAttribute("data-href"));i.removeAttribute("data-href")});}'
         # v831 phones: nothing else downloads until the opening clip plays (it shared a slow connection with these)
         'if(innerWidth<760){var v=document.querySelector(".hs.is-on video");if(v&&!v.paused&&v.currentTime>0)go();else if(v){v.addEventListener("playing",go,{once:true});setTimeout(go,9000)}else{addEventListener("load",go)}return}'
         'addEventListener("preloader:done",go);addEventListener("load",go);setTimeout(go,2500);})();</script>')


def apply(html):
    def still(m):
        tag = m.group(0)
        tag = re.sub(r'\s(src|srcset)="', r' data-\1="', tag)
        tag = tag.replace(' fetchpriority="high"', '')
        swap = ('<script>(function(i){if(document.documentElement.classList.contains("is-preloading")&&i){'
                'var l=innerWidth<760&&document.querySelector(\'link[rel="preload"][as="image"]\');'   # v831 phones: the opening clip's own poster (already on its way, ~16 KB) instead of a 67 KB photo
                'if(l){i.src=l.href;i.removeAttribute("sizes")}else{if(i.dataset.srcset)i.srcset=i.dataset.srcset;i.src=i.dataset.src}i.fetchPriority="high"}})'
                '(document.currentScript.previousElementSibling)</script>')
        return tag + swap
    html = re.sub(r'<img class="preloader__still[^>]*>', still, html, count=1)
    # the hero's later slides: their posters wait (the first slide keeps its own)
    n = [0]
    def poster(m):
        n[0] += 1
        return m.group(0) if n[0] == 1 else m.group(0).replace(' poster="', ' data-poster="', 1)
    html = re.sub(r'<video\b[^>]*\bposter="[^"]*"[^>]*>', poster, html)
    # v833: the plan cards' small raster icons are plain <img>s (an <image> inside a <symbol> drawn through <use> did not
    # show on some phones, and it waited for the deferred sprite) — loaded with the page, lazily, 32×32
    icons = dict(re.findall(r'<symbol id="(wi-[a-z-]+)" viewBox="0 0 192 192"><image (?:data-)?href="([^"]+)"', html))
    html = re.sub(r'<svg class="mb__ic" aria-hidden="true"><use href="#(wi-[a-z-]+)"/></svg>',
                  lambda m: f'<img class="mb__ic" src="{icons[m.group(1)]}" width="32" height="32" alt="" aria-hidden="true" loading="lazy" decoding="async">' if m.group(1) in icons else m.group(0), html)
    # 2026-12-18: the same for every other use of a raster sprite icon (What's included and the rest) — iOS Safari often
    # drew nothing for an <image> inside a <symbol> through <use> (the client saw the features' icons missing on a phone)
    html = re.sub(r'<svg class="([^"]+)" aria-hidden="true"(?: focusable="false")?><use href="#(wi-[a-z-]+)"/></svg>',
                  lambda m: f'<img class="{m.group(1)} is-raster" src="{icons[m.group(2)]}" width="46" height="46" alt="" aria-hidden="true" loading="lazy" decoding="async">' if m.group(2) in icons else m.group(0), html)
    # the old sprite's raster icons wait (the page shows the line icons)
    html = re.sub(r'(<symbol id="wi-[a-z]+" viewBox="0 0 192 192"><image) href="', r'\1 data-href="', html)
    # the intro's engine first
    html = html.replace("el.src = base + 'vendor/' + f; el.async = false;", "el.src = base + 'vendor/' + f; el.async = false; el.fetchPriority = 'high';")
    if 'data-poster=' in html or 'data-href=' in html:
        html = html.replace('</body>', LATER + '</body>', 1)
    return html
