/* The Style Edit — small interactions: reveal on scroll, tile light, header state, chip focus. */
(function () {
  var d = document;
  var rv = d.querySelectorAll('.rv');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    rv.forEach(function (el) { io.observe(el); });
  } else rv.forEach(function (el) { el.classList.add('in'); });

  d.querySelectorAll('.tile').forEach(function (t) {
    t.addEventListener('pointermove', function (e) {
      var r = t.getBoundingClientRect();
      t.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      t.style.setProperty('--my', (e.clientY - r.top) + 'px');
    });
  });

  var hdr = d.querySelector('.site');
  if (hdr) {
    var on = function () { hdr.classList.toggle('scrolled', window.scrollY > 8); };
    on(); window.addEventListener('scroll', on, { passive: true });
  }

  var cur = d.querySelector('.chips [aria-current=page]');
  if (cur && cur.scrollIntoView) cur.parentNode.scrollLeft = cur.offsetLeft - 16;
})();
