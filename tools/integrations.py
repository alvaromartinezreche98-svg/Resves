"""v770 Launch switches, applied at stage time from content/integrations.json (mirrors ACF Site settings → Integrations).

Empty value = feature off = the page is exactly the preview. What each one does when it is set:
  gtm_id          Consent Mode v2 defaults (everything denied until the visitor agrees) + the GTM container.
                  GA4, Google Ads conversions and the Meta Pixel are then set up inside GTM, not in the page.
  cookiebot_cbid  The Cookiebot banner (EN/PT), loaded before GTM so consent is known first.
  form_endpoint   Forms really send: POST to the endpoint (wp/mu-plugins/resves-leads.php → /wp-json/resves/v1/lead),
                  then go to their thank-you page. Adds a spam trap field and a failure message (EN/PT).
  booking_url     A "pick a time yourself" link (Calendly) under every visit form.
  social.*        LinkedIn / Facebook / Google pills next to Instagram in the footer, and in LocalBusiness sameAs.
  nexudus.*       hot_desk: the Hot Desk card's Book now link. virtual_office: Virtual Office card → Buy online.
track.js (attribution + dataLayer events) is on every page whatever is set; on its own it sends nothing anywhere.
"""
import html as H, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
import os
CFG = json.loads(pathlib.Path(os.environ.get('RESVES_INTEGRATIONS') or ROOT / 'content' / 'integrations.json').read_text())   # env: test a filled copy

TXT = {
    'en': {'error': 'Sorry, your message did not send. Please try again, or write to us on WhatsApp.',
           'calendar': 'Prefer to choose a time yourself? Open our calendar',
           'buy': 'Buy online', 'trap': 'Leave this field empty'},
    'pt': {'error': 'Lamentamos, a mensagem não foi enviada. Tenta novamente ou escreve-nos pelo WhatsApp.',
           'calendar': 'Preferes escolher a hora? Abre o nosso calendário',
           'buy': 'Comprar online', 'trap': 'Deixa este campo vazio'},
}
SOCIAL = {'linkedin': ('bi-in', 'LinkedIn'), 'facebook': ('bi-fb', 'Facebook'), 'google': ('bi-g', 'Google')}


def head(lang, cfg):
    gtm, cb = cfg.get('gtm_id', '').strip(), cfg.get('cookiebot_cbid', '').strip()
    if not gtm and not cb:
        return ''
    out = ['<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}'
           "gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',"
           "analytics_storage:'denied',functionality_storage:'granted',security_storage:'granted',wait_for_update:500});"
           "gtag('set','ads_data_redaction',true);gtag('set','url_passthrough',true);</script>"]
    if cb:
        out.append(f'<script id="Cookiebot" src="https://consent.cookiebot.com/uc.js" data-cbid="{H.escape(cb)}" data-culture="{lang.upper()}"></script>')
    if gtm:
        out.append("<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});"
                   "var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;"
                   f"j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f)}})(window,document,'script','dataLayer','{H.escape(gtm)}');</script>")
    return '\n'.join(out) + '\n'


def forms(html, lang, cfg):
    url, cal = cfg.get('form_endpoint', '').strip(), cfg.get('booking_url', '').strip()
    t = TXT[lang]

    def one(m):
        tag, body = m.group(1), m.group(2)
        if url:
            thanks = re.search(r'action="([^"]*)"', tag)
            tag = re.sub(r'\saction="[^"]*"', '', tag)
            tag = tag[:-1] + (f' action="{H.escape(url)}" method="post" data-endpoint="{H.escape(url)}"'
                              f' data-thanks="{thanks.group(1) if thanks else ""}" data-error-text="{H.escape(t["error"])}">')
            body += (f'<div class="visually-hidden" aria-hidden="true"><label>{t["trap"]} '
                     '<input type="text" name="website" value="" tabindex="-1" autocomplete="off"></label></div>'
                     f'<input type="hidden" name="thanks" value="{thanks.group(1) if thanks else ""}">')
        if cal and ('name="service" value="visit"' in body or 'data-visit-form' in tag):
            body += f'<p class="form__alt"><a href="{H.escape(cal)}" data-booking target="_blank" rel="noopener">{t["calendar"]}</a></p>'
        return tag + body + '</form>'
    return re.sub(r'(<form\b[^>]*\bdata-validate\b[^>]*>)(.*?)</form>', one, html, flags=re.S)


def social(html, cfg):
    links = {k: v.strip() for k, v in (cfg.get('social') or {}).items() if k in SOCIAL and v.strip()}
    if not links:
        return html
    pills = ''.join(f'<a class="fe__wa fe__ig" href="{H.escape(u)}" rel="noopener"><svg class="bi" aria-hidden="true" focusable="false">'
                    f'<use href="#{SOCIAL[k][0]}"/></svg>{SOCIAL[k][1]}</a>' for k, u in links.items())
    html = re.sub(r'(<a class="fe__wa fe__ig" href="https://www\.instagram\.com/resvescowork/"[^>]*>.*?</a>)', lambda m: m.group(1) + pills, html, count=1, flags=re.S)

    def same(m):
        cur = json.loads(m.group(1))
        return '"sameAs": ' + json.dumps(cur + [u for u in links.values() if u not in cur])
    return re.sub(r'"sameAs": (\[[^\]]*\])', same, html)


def nexudus(html, lang, cfg):
    nx = cfg.get('nexudus') or {}
    hot = (nx.get('hot_desk') or '').strip()
    def hotlink(m):
        return f'<a {m.group(1)}href="{H.escape(hot) if hot else m.group(2)}" data-product="hot-desk"'
    html = re.sub(r'<a ([^>]*?)href="(https://portal\.resvescowork\.pt/[^"]*)"', hotlink, html)
    vo = (nx.get('virtual_office') or '').strip()
    if vo:
        h = re.search(r'>(?:Virtual Office|Escritório Virtual)<', html)
        i = h.start() if h else -1
        if i > 0:
            m = re.compile(r'<a ([^>]*?)href="#contact"([^>]*)>(.*?)</a>', re.S).search(html, i)
            if m:
                label = re.sub(r'(Contact us|Contacte-nos)', TXT[lang]['buy'], m.group(3))
                html = html[:m.start()] + f'<a {m.group(1)}href="{H.escape(vo)}" data-product="virtual-office"{m.group(2)}>{label}</a>' + html[m.end():]
    return html


def apply(html, dest, stamp, cfg=CFG):
    lang = 'pt' if re.search(r'<html[^>]*lang="pt', html[:400]) else 'en'
    extra = head(lang, cfg) + f'<script src="/assets/track.js?v={stamp}" defer></script>\n'
    html = html.replace('</head>', extra + '</head>', 1)
    gtm = cfg.get('gtm_id', '').strip()
    if gtm:
        html = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + f'<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={H.escape(gtm)}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>', html, count=1)
    html = forms(html, lang, cfg)
    html = social(html, cfg)
    html = nexudus(html, lang, cfg)
    return html
