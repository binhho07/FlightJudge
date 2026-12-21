// Applied before first paint to avoid a flash of the wrong theme (CSP forbids inline scripts).
(function () {
  var t = null;
  try { t = localStorage.getItem('fj.theme'); } catch (e) {}
  if (t !== 'light' && t !== 'dark') t = 'dark';
  document.documentElement.setAttribute('data-theme', t);
})();
