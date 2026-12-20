/* v770 Measurement + lead attribution (docs/BOOKING_ARCHITECTURE.md §5). Loaded on every page; on its own it only
   writes to window.dataLayer, which nothing reads until a GTM container is switched on (content/integrations.json →
   gtm_id, ACF Site settings → Integrations). No cookies, no third-party request from this file.

   Every event carries interaction_type: lead · contact · engagement (v900), so real leads stay apart.
   Events:  visit_request · quote_request · generate_lead (lead_type visit|quote)   a form really sent (components.js fires 'resves:lead'), or, without JS,
                                            the thank-you page itself (once per send)
            whatsapp_click · phone_click · email_click (contact) · booking_click · nexudus_checkout_click
            cta_click · form_start · form_error (engagement)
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
  /* v900 (Ads brief, 2026-12-15): every event says what it is, so campaign reports can split real leads from
     the rest — interaction_type: 'lead' (a form really sent) · 'contact' (WhatsApp / phone / email tap) ·
     'engagement' (a CTA opened, a form started, a form blocked by a missing field) */
  var TYPE = { visit_request: 'lead', quote_request: 'lead', generate_lead: 'lead', whatsapp_click: 'contact', phone_click: 'contact', email_click: 'contact' };
  var push = function (event, data) {
    var o = { event: event, interaction_type: TYPE[event] || 'engagement', page_path: location.pathname, page_lang: lang };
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
  } else {
    /* a second ad click in the same session: keep the first touch, record the latest one beside it */
    var q2 = new URLSearchParams(location.search), last = {};
    PARAMS.forEach(function (p) { var v = q2.get(p); if (v) last['last_' + p] = v.slice(0, 200); });
    if (Object.keys(last).length) { Object.assign(attr, last); store.set(KEY, JSON.stringify(attr)); }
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
    var d = e.detail || {}, f = e.target instanceof HTMLFormElement ? e.target : null;
    var mv = f && f.elements.move_in ? f.elements.move_in.value : '';
    var lead = { form_service: d.service, form_plan: d.plan, form_office: d.office, team_size: d.team_size, move_in: mv,
                 utm_source: attr.utm_source, utm_medium: attr.utm_medium, utm_campaign: attr.utm_campaign };
    push(kind(d.service), lead);
    /* GA4's recommended lead event: one conversion for GA4 / Google Ads, lead_type tells visit from quote */
    lead.lead_type = kind(d.service) === 'visit_request' ? 'visit' : 'quote';
    push('generate_lead', lead);
    store.set('resves-lead-sent', String(Date.now()));
  });
  /* without JavaScript the form posts straight to the server and lands on the thank-you page: count it there,
     but not twice when the JS path already did (it set the flag a moment ago) */
  var thanks = /^\/(?:thank-you\/(visit|quote)|pt\/obrigado\/(visita|proposta))\/$/.exec(location.pathname);
  if (thanks) {
    var sent = +store.get('resves-lead-sent') || 0;
    var which = thanks[1] || thanks[2];
    if (Date.now() - sent > 60000 && /[?&]sent=1/.test(location.search)) {
      var ev = which === 'visit' || which === 'visita' ? 'visit_request' : 'quote_request';
      push(ev, { form_service: 'no-js' });
      push('generate_lead', { form_service: 'no-js', lead_type: ev === 'visit_request' ? 'visit' : 'quote' });
    }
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

  /* 4b · engagement (v900): the two calls, a form started, a form blocked by a missing field — never counted as leads */
  document.addEventListener('click', function (e) {
    var c = e.target.closest && e.target.closest('[data-open-dialog], a[href$="#quote"]');
    if (!c) return;
    var dlg = c.getAttribute('data-open-dialog') || 'quote-section';
    push('cta_click', { cta: /visit/.test(dlg) ? 'book_visit' : 'request_quote', cta_text: (c.textContent || '').trim().slice(0, 40), cta_office: c.getAttribute('data-office') || c.getAttribute('data-plan') || '', link_location: where(c) });
  }, true);
  var started = [];
  document.addEventListener('focusin', function (e) {
    var f = e.target.form;
    if (!f || !f.hasAttribute('data-validate') || started.indexOf(f) > -1) return;
    started.push(f);
    var sv = f.elements.service ? f.elements.service.value : '';
    push('form_start', { form_service: sv, link_location: where(f) });
  });
  document.addEventListener('submit', function (e) {
    var f = e.target;
    if (!(f instanceof HTMLFormElement) || !f.hasAttribute('data-validate')) return;
    setTimeout(function () {
      var bad = [].slice.call(f.querySelectorAll('[aria-invalid="true"]')).map(function (i) { return i.name || i.id; }).filter(function (n, k, all) { return n && all.indexOf(n) === k; });
      if (bad.length) push('form_error', { form_service: f.elements.service ? f.elements.service.value : '', error_fields: bad.join(',') });
    }, 0);
  });

  /* 5 · the old one-page site's anchors (URL_REDIRECT_MAP §2): /#memberships etc. go to the page that took the section */
  if (/^\/(pt\/)?$/.test(location.pathname) && location.hash) {
    var pt = location.pathname === '/pt/';
    var map = { memberships: pt ? '/pt/planos/' : '/membership/', features: pt ? '/pt/o-espaco/' : '/the-space/',
                about: pt ? '/pt/sobre-nos/' : '/about/', community: pt ? '/pt/sobre-nos/' : '/about/', 'contact-us': pt ? '/pt/contacto/' : '/contact/' };
    var id = decodeURIComponent(location.hash.slice(1));
    if (map[id] && !document.getElementById(id)) location.replace(map[id]);
  }
})();
