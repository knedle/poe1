// Spolecna lista odkazu na PoE1 pomucky. Vlozit do stranky: <script src="(../)nav.js" defer></script>
// Novy web = novy radek v LINKS.
(function () {
  const base = new URL('.', document.currentScript.src); // koren poe1/ (funguje i lokalne)
  const LINKS = [
    ['PoE1 tools', ''],
    ['Debuff icons', 'debuff/'],
    ['Heist brooch helper', 'heist/'],
    ['Armour list', 'armour/'],
    ['Vendor prices', 'vendor-prices.html'],
    ['Heist item prices', 'https://poe1-heist-replica-prices.onrender.com/'],
    ['Dust tracker', 'https://poe-dust.onrender.com/'],
  ];
  const here = location.pathname.replace(/index\.html$/, '');
  const nav = document.createElement('nav');
  nav.className = 'poe1-nav';
  nav.setAttribute('aria-label', 'Path of Exile 1 tools');
  LINKS.forEach(([label, href], i) => {
    const url = new URL(href, base);
    const a = document.createElement('a');
    a.href = url.href;
    a.textContent = label;
    if (url.origin === location.origin && url.pathname === here) a.setAttribute('aria-current', 'page');
    if (i) nav.append(' | ');
    nav.appendChild(a);
  });
  const css = document.createElement('style');
  css.textContent = `
    .poe1-nav { text-align: right; font: 14px/1.4 system-ui, -apple-system, "Segoe UI", sans-serif; color: #8f8579; margin: 0 0 8px; }
    .poe1-nav a { color: #c8a46a; text-decoration: none; }
    .poe1-nav a:hover { text-decoration: underline; }
    .poe1-nav a[aria-current="page"] { color: inherit; font-weight: 600; pointer-events: none; }`;
  document.head.appendChild(css);
  document.body.prepend(nav);
})();
