// Loaded only in a configured deployment. Never contact Google before consent.
(() => {
  'use strict';
  const id = document.currentScript?.dataset.measurement;
  if (!/^G-[A-Z0-9]{6,20}$/.test(id)) return;
  if (location.origin !== 'https://shoichiseto.com' || document.querySelector('#analytics-choice')) return;
  const canonical = document.querySelector('link[rel="canonical"]');
  const footer = document.querySelector('.footer-links');
  if (!canonical || !footer) return;
  const key = 'seto-analytics-v1';
  function readChoice() {
    try { return localStorage.getItem(key); } catch (_) { return null; }
  }
  let loaded = false;

  function start() {
    if (loaded) return;
    loaded = true;
    window.dataLayer = window.dataLayer || [];
    function gtag() { window.dataLayer.push(arguments); }
    gtag('consent', 'default', {
      ad_storage: 'denied', ad_user_data: 'denied',
      ad_personalization: 'denied', analytics_storage: 'granted'
    });
    gtag('js', new Date());
    gtag('config', id, {
      allow_google_signals: false,
      allow_ad_personalization_signals: false,
      cookie_flags: 'SameSite=Lax;Secure',
      page_location: canonical.href,
      page_referrer: document.referrer.split(/[?#]/)[0]
    });
    const tag = document.createElement('script');
    tag.async = true;
    tag.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
    document.head.append(tag);
  }

  const panel = document.createElement('aside');
  panel.id = 'analytics-choice';
  const notice = document.createElement('p');
  notice.id = 'analytics-notice';
  panel.setAttribute('aria-labelledby', notice.id);
  function localized(element, en, ja) {
    element.dataset.en = en;
    element.dataset.ja = ja;
    element.textContent = document.documentElement.lang === 'ja' ? ja : en;
    return element;
  }
  const preferences = localized(document.createElement('button'), 'Cookies', 'Cookie');
  preferences.setAttribute('aria-controls', panel.id);
  const decline = localized(document.createElement('button'), 'Decline', '拒否');
  const accept = localized(document.createElement('button'), 'Allow', '許可');
  panel.append(localized(notice,
    'May this site use Google Analytics cookies to measure visits? You can change your choice under Cookies.',
    '訪問状況の集計に Google Analytics の Cookie を使用してもよいですか？「Cookie」からいつでも変更できます。'),
    decline, accept);
  footer.prepend(preferences);
  document.body.append(panel);
  function show(open) {
    panel.hidden = !open;
    preferences.setAttribute('aria-expanded', String(open));
  }
  preferences.onclick = () => {
    show(panel.hidden);
    if (!panel.hidden) decline.focus();
  };
  function applyChoice(value) {
    show(value !== 'yes' && value !== 'no');
    if (value === 'yes') {
      if (window['ga-disable-' + id]) location.reload();
      else start();
    } else if (loaded) {
      window['ga-disable-' + id] = true;
      // Expire only this site's GA4 identifiers, including host-only cookies.
      for (const name of ['_ga', '_ga_' + id.slice(2)]) {
        const expired = name + '=; Path=/; Max-Age=0; Secure';
        document.cookie = expired;
        document.cookie = expired + '; Domain=shoichiseto.com';
      }
      if (readChoice() !== 'yes') location.reload();
    }
  }
  function choose(value) {
    try { localStorage.setItem(key, value); } catch (_) {
      // Never keep tracking after a failed attempt to withdraw permission.
      if (value === 'yes') { show(false); return; }
    }
    applyChoice(value);
  }
  accept.onclick = () => choose('yes');
  decline.onclick = () => choose('no');
  window.addEventListener('storage', event => {
    if (event.key === key || event.key === null) applyChoice(readChoice());
  });
  window.addEventListener('pageshow', event => {
    if (event.persisted) applyChoice(readChoice());
  });
  applyChoice(readChoice());
})();
