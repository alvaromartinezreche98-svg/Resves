"""Stages the offices landing for hosting with its real addresses:
  /private-offices/            (EN)   /pt/escritorios-privados/   (PT)   /  → /private-offices/
Only the files the two pages use are copied. The two hero video slides (preview cut of the old site video, people on screen: consent Q27 pending)
are replaced by two photos, so the hero keeps four slides.

usage: python3 tools/make_pt.py && python3 tools/stage.py <out-dir>
"""
import json, pathlib, re, shutil, sys, time
STAMP = time.strftime('%Y%m%d%H%M')

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ROOT / 'pages'

def absolutise(html, depth):
    up = '../' * depth
    html = html.replace(f'"{up}../design-system/', '"/design-system/').replace(f'"{up}assets/', '"/assets/')
    html = re.sub(rf'(?<=["\s,]){re.escape(up)}img/', '/img/', html)
    return html

# the two video slides become photo slides, so the hero keeps its four slides
STAND_IN = [
    ('lounge-window-plants', {'en': 'Lounge by the street window in Campo de Ourique, with plants, a grey sofa and yellow cushions',
                              'pt': 'Sala de estar junto à montra, em Campo de Ourique, com plantas, sofá cinzento e almofadas amarelas'}),
    ('meeting-room', {'en': 'Meeting room with a long table and chairs, where workshops and gatherings take place',
                      'pt': 'Sala de reunião com mesa comprida e cadeiras, onde decorrem workshops e encontros'}),
]

def drop_videos(html):
    lang = 'pt' if 'lang="pt-PT"' in html[:200] else 'en'
    vids = list(re.finditer(r'<div class="hs hs--video[^"]*"[^>]*><video[^>]*></video></div>', html))
    for m, (name, alt) in reversed(list(zip(vids, STAND_IN))):
        on = ' is-on' if 'is-on' in m.group(0) else ''
        slide = (f'<div class="hs{on}" data-hs data-duration="4"><img src="/img/{name}-1600.webp" srcset="/img/{name}-800.webp 800w, '
                 f'/img/{name}-1600.webp 1600w" sizes="100vw" width="1600" height="1067" alt="{alt[lang]}" decoding="async"></div>')
        html = html[:m.start()] + slide + html[m.end():]
    return html

def main(out):
    import subprocess
    if subprocess.run([sys.executable, str(ROOT / 'tools' / 'check_tokens.py')]).returncode:
        sys.exit('stage: fix the token check first')
    out = pathlib.Path(out)
    if out.exists():
        for p in out.iterdir():
            if p.name not in ('.git', 'vercel.json'):
                shutil.rmtree(p) if p.is_dir() else p.unlink()
    out.mkdir(parents=True, exist_ok=True)
    pages = {'private-offices/index.html': (PAGES / 'private-offices.html', 0),
             'pt/escritorios-privados/index.html': (PAGES / 'pt' / 'escritorios-privados.html', 1)}
    used = set()
    for dest, (src, depth) in pages.items():
        html = absolutise(src.read_text(), depth)
        html = re.sub(r'\?v=\d+', '?v=' + STAMP, html)   # new stamp each stage: no stale CSS/JS
        if '../' in re.sub(r'<!--.*?-->', '', html, flags=re.S):
            sys.exit(f'{dest}: relative path or video left')
        used |= set(re.findall(r'"/((?:img|assets|design-system)/[^"?\s]+)', html))
        used |= set(re.findall(r'/(img/[\w./-]+\.(?:webp|png|svg|jpg|mp4))', html))
        (out / dest).parent.mkdir(parents=True, exist_ok=True)
        (out / dest).write_text(html)
    for rel in sorted(used):
        src = (PAGES / rel) if not rel.startswith('design-system/') else (ROOT / rel)
        if not src.exists():
            sys.exit(f'missing asset {rel}')
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, out / rel)
    (out / 'vercel.json').write_text(json.dumps({
        'trailingSlash': True,
        'redirects': [{'source': '/', 'destination': '/private-offices/', 'permanent': False},
                      {'source': '/pt', 'destination': '/pt/escritorios-privados/', 'permanent': False}],
        'headers': [{'source': '/(.*)', 'headers': [{'key': 'X-Robots-Tag', 'value': 'noindex, nofollow'}]},
                    {'source': '/(private-offices|pt)/(.*)', 'headers': [{'key': 'Cache-Control', 'value': 'no-cache'}]},
                    {'source': '/(assets|design-system)/(.*)', 'headers': [{'key': 'Cache-Control', 'value': 'public, max-age=31536000, immutable'}]}],
    }, indent=2) + '\n')
    (out / 'robots.txt').write_text('User-agent: *\nDisallow: /\n')
    print(f'staged {len(pages)} pages + {len(used)} assets in {out}')

if __name__ == '__main__':
    main(sys.argv[1])
