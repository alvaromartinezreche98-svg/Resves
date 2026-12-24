"""2026-12-24 (user) · the final call ("Your next chapter…") speaks to each page: its own line, text and photo.
Contact has none (the page is itself the call; hidden in CSS so the WordPress footer stays one template).

The title is three parts so WordPress can pass them per page: <pre> <span class="tw-hl">word</span>
<span class="fe__t-post">post</span>. spec_chrome.py reads DATA for the template args and the PT strings.
Runs before design_unify (one coral word per title)."""
import pathlib, re

IMG = {
    'lounge': ('lounge-window-plants', (800, 1600, 2400)),
    'office': ('private-office-whiteboard', (800, 1600, 2400)),
    'desks': ('members-at-desk-art', (800, 1600)),
    'kitchen': ('kitchen-coffee-corner', (800, 1600, 2400)),
    'community': ('community-coworking', (800, 1600, 2400)),
    'art': ('plant-wall-art', (800, 1600)),
}

HOME_DESC = ('A quiet street in Campo de Ourique, a 5-minute walk from Rato, close to Jardim da Estrela and great restaurants.',
             'Numa rua calma de Campo de Ourique, a 5 minutos do Largo do Rato, perto do Jardim da Estrela e de bons restaurantes.')

# key: (img, (en pre, word, post), (pt pre, word, post), (en text, pt text))
DATA = {
    'home': ('lounge', ('Your next', 'chapter', 'starts here.'), ('O teu próximo', 'capítulo', 'começa aqui.'), HOME_DESC),
    'private-offices': ('office', ('Your team’s own', 'office,', 'ready when you are.'), ('Um', 'escritório', 'só da tua equipa, pronto quando quiseres.'),
                        ('Furnished private offices for teams of 6 to 20, from €1,100 a month + VAT. Come and see them before you decide.',
                         'Escritórios privados mobilados para equipas de 6 a 20 pessoas, desde 1.100 € por mês + IVA. Vem vê-los antes de decidires.')),
    'membership': ('desks', ('Find the', 'desk', 'that fits your week.'), ('Encontra a', 'secretária', 'certa para a tua semana.'),
                   ('From a day pass to a desk of your own. Come for a visit and try the space.',
                    'Do passe diário a uma secretária só tua. Vem visitar-nos e experimenta o espaço.')),
    'the-space': ('kitchen', ('Come and see the', 'space', 'for yourself.'), ('Vem ver o', 'espaço', 'com os teus olhos.'),
                  ('Two floors, a kitchen where the coffee is free and a terrace for a break. We’ll show you around.',
                   'Dois pisos, uma cozinha onde o café é grátis e um terraço para uma pausa. Nós mostramos-te o espaço.')),
    'about': ('community', ('Come and meet the', 'community', 'in person.'), ('Vem conhecer a', 'comunidade', 'em pessoa.'),
              ('Events, workshops and an international community of entrepreneurs, creatives and teams in Campo de Ourique.',
               'Eventos, workshops e uma comunidade internacional de empreendedores, criativos e equipas em Campo de Ourique.')),
    'blog': ('art', ('Read the stories, then', 'visit', 'us in person.'), ('Lê as histórias e depois', 'visita-nos', 'em pessoa.'), HOME_DESC),
}

PATHS = [('private-offices/', 'private-offices'), ('pt/escritorios-privados/', 'private-offices'), ('membership/', 'membership'),
         ('pt/planos/', 'membership'), ('the-space/', 'the-space'), ('pt/o-espaco/', 'the-space'), ('about/', 'about'),
         ('pt/sobre-nos/', 'about'), ('blog/', 'blog'), ('pt/blog/', 'blog')]


def key_of(rel):
    for p, k in PATHS:
        if rel.startswith(p):
            return k
    return 'home'


def img_attrs(name):
    base, ws = IMG[name]
    src = f'/img/{base}-1600.webp'
    srcset = ', '.join(f'/img/{base}-{w}.webp {w}w' for w in ws)
    return src, srcset


def apply(out):
    out = pathlib.Path(out)
    n = 0
    for f in sorted(out.rglob('*.html')):
        rel = f.relative_to(out).as_posix()
        if '-v1' in rel or '-v2' in rel:
            continue
        s = f.read_text()
        if 'id="ft-title"' not in s:
            continue
        pt = rel.startswith('pt/')
        img, ten, tpt, desc = DATA[key_of(rel)]
        pre, word, post = tpt if pt else ten
        s2 = re.sub(r'(<h2 class="fe__title" id="ft-title">).*?(</h2>)',
                    lambda m: f'{m.group(1)}{pre} <span class="tw-hl">{word}</span> <span class="fe__t-post">{post}</span>{m.group(2)}', s, count=1, flags=re.S)
        s2 = re.sub(r'(<p class="fe__desc">)[^<]*(</p>)', lambda m: m.group(1) + desc[1 if pt else 0] + m.group(2), s2, count=1)
        src, srcset = img_attrs(img)
        s2 = re.sub(r'(<div class="fe__photo" aria-hidden="true"><img src=")[^"]*(" srcset=")[^"]*(")',
                    lambda m: m.group(1) + src + m.group(2) + srcset + m.group(3), s2, count=1)
        if s2 != s:
            f.write_text(s2); n += 1
    print(f'cta_pages: {n} pages')
    return {f'img/{b}-{w}.webp' for b, ws in IMG.values() for w in ws}   # the build copies only assets it was told about
