/* Leevora enquiry tracking (proposed, site-wide).
   The site already marks every WhatsApp, call and directions link with
   data-track and data-track-placement, but nothing listens to them yet.
   This listener reports each tap as a GA4 event, with the page it came from.
   It does nothing until gtag (GA4) or dataLayer (Tag Manager) is on the page. */
(function () {
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[data-track]') : null;
    if (!a) return;
    var name = a.getAttribute('data-track');            // whatsapp_click | call_click | directions_click
    var params = {
      placement: a.getAttribute('data-track-placement') || '',   // article | article-ask | article-rail | dock | header | menu | footer
      article: a.getAttribute('data-track-article') || '',       // journal slug, when the tap is inside an article
      page_path: location.pathname,
      transport_type: 'beacon'
    };
    if (typeof window.gtag === 'function') window.gtag('event', name, params);
    else if (Array.isArray(window.dataLayer)) window.dataLayer.push(Object.assign({ event: name }, params));
  }, { capture: true, passive: true });
})();
