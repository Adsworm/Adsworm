/*
 * OPTIONAL, NOT INSTALLED. Layer 2 of leevora/08-enquiry-measurement.md.
 *
 * A first-party, cookie-free click counter. It reads the data-track attributes the
 * site already carries and posts one small record to the site's own server.
 * Nothing goes to a third party, nothing is stored in the browser, and no
 * visitor is identified.
 *
 * Do not install before the privacy notice says so: the notice currently states
 * that the site "runs no analytics or advertising tags".
 *
 * Install notes for the developer:
 *  - Ship as a file from the site's own origin (the Content-Security-Policy allows
 *    script-src 'self'; an inline copy would need its hash added to the policy).
 *  - connect-src 'self' already allows the POST.
 *  - /api/event.php should append {day, event, placement, article, path} to a log
 *    and return 204. Do not log IP addresses or user agents against the record.
 */
(function () {
  if (!navigator.sendBeacon) return;
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[data-track]') : null;
    if (!a) return;
    var d = new FormData();
    d.append('event', a.getAttribute('data-track') || '');
    d.append('placement', a.getAttribute('data-track-placement') || '');
    d.append('article', a.getAttribute('data-track-article') || '');
    d.append('path', location.pathname);
    navigator.sendBeacon('/api/event.php', d);
  }, { capture: true, passive: true });
})();
