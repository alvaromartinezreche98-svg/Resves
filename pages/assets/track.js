/* v770 Measurement + lead attribution (docs/BOOKING_ARCHITECTURE.md §5). Loaded on every page; on its own it only
   writes to window.dataLayer, which nothing reads until a GTM container is switched on (content/integrations.json →
   gtm_id, ACF Site settings → Integrations). No cookies, no third-party request from this file.

   Events:  visit_request · quote_request   a form really sent (components.js fires 'resves:lead'), or, without JS,
                                            the thank-you page itself (once per send)
            whatsapp_click · phone_click · email_click · booking_click · nexudus_checkout_click
   Every form also carries, as hidden fields, where the visitor came from (utm_*, gclid, gbraid, wbraid, fbclid,
   first page, referrer) so the team can see which ad brought each enquiry, even without analytics consent. */
(function () {
  'use strict';
  var dl = (window.dataLayer = window.dataLayer || []);
  var lang = (document.documentElement.lang || 'en').slice(0, 2);
  var KEY = 'resves-attr';
  var PARAMS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid', 'gbraid', 'wbraid', 'fbclid'];
  var store = {
    get: function (k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} }
  };
  var push = function (event, data) {
    var o = { event: event, page_path: location.pathname, page_lang: lang };
    for (var k in data) if (data[k] != null && data[k] !== '') o[k] = data[k];
    dl.push(o);
  };

  /* 1 · first touch of the session: the ad parameters, the landing page and the referrer */
  var attr = null;
  try { attr = JSON.parse(store.get(KEY) || 'null'); } catch (e) {}
  if (!attr) {
    var q = new URLSearchParams(location.search), found = {};
    PARAMS.forEach(function (p) { var v = q.get(p); if (v) found[p] = v.slice(0, 200); });
    var ref = document.referrer && document.referrer.indexOf(location.origin) !== 0 ? document.referrer.slice(0, 300) : '';
    attr = Object.assign(found, { landing_page: location.pathname, referrer: ref });
    store.set(KEY, JSON.stringify(attr));
  }

  /* 2 · every form takes the attribution + page as hidden fields just before it is checked and sent */
  var hidden = function (form, name, value) {
    var i = form.querySelector('input[type="hidden"][name="' + name + '"]');
    if (!i) { i = document.createElement('input'); i.type = 'hidden'; i.name = name; form.appendChild(i); }
    i.value = value || '';
  };
  document.addEventListener('submit', function (e) {
    var f = e.target;
    if (!(f instanceof HTMLFormElement) || !f.hasAttribute('data-validate')) return;
    for (var k in attr) hidden(f, k, attr[k]);
    hidden(f, 'page', location.pathname);
    hidden(f, 'lang', lang);
  }, true);

  /* 3 · a form that was really sent (only when it has an endpoint; the preview never sends) */
  var kind = function (service) { return service === 'visit' || !service ? 'visit_request' : 'quote_request'; };
  document.addEventListener('resves:lead', function (e) {
    var d = e.detail || {};
    push(kind(d.service), { form_service: d.service, form_plan: d.plan, form_office: d.office, team_size: d.team_size });
    store.set('resves-lead-sent', String(Date.now()));
  });
  /* without JavaScript the form posts straight to the server and lands on the thank-you page: count it there,
     but not twice when the JS path already did (it set the flag a moment ago) */
  var thanks = /^\/(?:thank-you\/(visit|quote)|pt\/obrigado\/(visita|proposta))\/$/.exec(location.pathname);
  if (thanks) {
    var sent = +store.get('resves-lead-sent') || 0;
    var which = thanks[1] || thanks[2];
    if (Date.now() - sent > 60000 && /[?&]sent=1/.test(location.search)) push(which === 'visit' || which === 'visita' ? 'visit_request' : 'quote_request', { form_service: 'no-js' });
    store.set('resves-lead-sent', '');
  }

  /* 4 · contact clicks */
  var where = function (a) {
    var s = a.closest('section[id], footer, header, dialog, .fab-wa');
    return s ? (s.id || s.className.split(' ')[0] || s.tagName.toLowerCase()) : '';
  };
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    var h = a.getAttribute('href') || '';
    if (/^https:\/\/(wa\.me|api\.whatsapp\.com)\//.test(h)) push('whatsapp_click', { link_location: where(a) });
    else if (/^tel:/.test(h)) push('phone_click', { link_location: where(a) });
    else if (/^mailto:/.test(h)) push('email_click', { link_location: where(a) });
    else if (/calendly\.com\//.test(h) || a.hasAttribute('data-booking')) push('booking_click', { link_location: where(a) });
    else if (/portal\.resvescowork\.pt|\.nexudus\.com/.test(h) || a.hasAttribute('data-product')) push('nexudus_checkout_click', { product: a.getAttribute('data-product') || '', link_location: where(a) });
  }, true);

  /* 5 · the old one-page site's anchors (URL_REDIRECT_MAP §2): /#memberships etc. go to the page that took the section */
  if (/^\/(pt\/)?$/.test(location.pathname) && location.hash) {
    var pt = location.pathname === '/pt/';
    var map = { memberships: pt ? '/pt/planos/' : '/membership/', features: pt ? '/pt/o-espaco/' : '/the-space/',
                about: pt ? '/pt/sobre-nos/' : '/about/', community: pt ? '/pt/sobre-nos/' : '/about/', 'contact-us': pt ? '/pt/contacto/' : '/contact/' };
    var id = decodeURIComponent(location.hash.slice(1));
    if (map[id] && !document.getElementById(id)) location.replace(map[id]);
  }
})();
