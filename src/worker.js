// Cloudflare Worker: liefert die statischen Seiten aus und trennt die beiden Marken.
// - solaraudit-check.com: SolarAudit wie bisher; die alte Zahn-Adresse leitet auf zahnplan-check.com um.
// - zahnplan-check.com: nur der Zahnersatz-Kostenplan-Check (Startseite = Verkaufsseite).
// - Nebenadressen (www, workers.dev, http) leiten auf die Hauptadresse um.
const SOLAR_HOST = 'solaraudit-check.com';
const ZAHN_HOST = 'zahnplan-check.com';
const ZAHN_PFAD = '/zahnersatz-kostenplan-check/';

const ZAHN_ROBOTS = `User-agent: *\nAllow: /\n\nSitemap: https://${ZAHN_HOST}/sitemap.xml\n`;
// Seiten der Zahn-Domain mit Datum der letzten Änderung (liegen im Repo unter /zahnersatz-kostenplan-check/<pfad>/)
const ZAHN_SEITEN = {
  '': '2026-12-27',
  'festzuschuss-2027/': '2026-12-27',
  'heil-und-kostenplan-pruefen/': '2026-12-27',
  'goz-steigerungsfaktor/': '2026-12-07'
};
// muster-pruefbericht.pdf wird über die normale Pfadabbildung ausgeliefert
const ZAHN_SITEMAP = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n` +
  Object.entries(ZAHN_SEITEN).map(([s, stand]) => `  <url><loc>https://${ZAHN_HOST}/${s}</loc><lastmod>${stand}</lastmod></url>\n`).join('') + `</urlset>\n`;

// Hauptadresse zu einem Host, sonst null. Ist dieselbe Seite unter mehreren Adressen erreichbar,
// meldet Google sie als Duplikat und zeigt womöglich die falsche Adresse in der Suche.
function hauptadresse(host) {
  if (host === ZAHN_HOST || host === 'www.' + ZAHN_HOST) return ZAHN_HOST;
  if (host === SOLAR_HOST || host === 'www.' + SOLAR_HOST) return SOLAR_HOST;
  // Technische Cloudflare-Adresse. Vorschau-Adressen (<id>-solaraudit.<konto>.workers.dev) bleiben erreichbar.
  if (/^solaraudit\.[^.]+\.workers\.dev$/.test(host)) return SOLAR_HOST;
  return null;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const host = url.hostname.toLowerCase();

    const haupt = hauptadresse(host);
    // x-forwarded-proto setzt Cloudflare selbst. Beim lokalen Testen (wrangler dev) fehlt es, dort bleibt http erlaubt.
    const perHttp = request.headers.get('x-forwarded-proto') === 'http';
    if (haupt && (host !== haupt || perHttp)) {
      return Response.redirect(`https://${haupt}${url.pathname}${url.search}`, 301);
    }

    if (host === ZAHN_HOST) {
      const p = url.pathname;
      if (p === '/robots.txt') return new Response(ZAHN_ROBOTS, { headers: { 'content-type': 'text/plain; charset=utf-8' } });
      if (p === '/sitemap.xml') return new Response(ZAHN_SITEMAP, { headers: { 'content-type': 'application/xml; charset=utf-8' } });
      if (p.startsWith('/assets/')) return env.ASSETS.fetch(request);
      // Alte Pfade mit Ordner-Präfix auf die kurze Adresse umleiten
      if (p.startsWith(ZAHN_PFAD)) return Response.redirect(`https://${ZAHN_HOST}/${p.slice(ZAHN_PFAD.length)}`, 301);
      url.pathname = ZAHN_PFAD + (p === '/index.html' ? '' : p.slice(1));
      const res = await env.ASSETS.fetch(new Request(url.toString(), request));
      // Weiterleitung von Assets (z. B. fehlender Schrägstrich) auf die kurze Adresse umschreiben
      if (res.status >= 300 && res.status < 400) {
        const loc = res.headers.get('location') || '';
        const ziel = new URL(loc, url);
        const kurz = ziel.pathname.startsWith(ZAHN_PFAD) ? '/' + ziel.pathname.slice(ZAHN_PFAD.length) : '/';
        return Response.redirect(`https://${ZAHN_HOST}${kurz}`, 301);
      }
      // Unbekannte Pfade (auch SolarAudit-Seiten) gehören nicht zu dieser Marke
      if (res.status === 404) return Response.redirect(`https://${ZAHN_HOST}/`, 302);
      return res;
    }

    // SolarAudit-Domain: alte Zahn-Adresse auf die eigene Domain umleiten
    if (url.pathname === ZAHN_PFAD.slice(0, -1) || url.pathname.startsWith(ZAHN_PFAD)) {
      const rest = url.pathname.slice(ZAHN_PFAD.length).replace(/^index\.html$/, '');
      return Response.redirect(`https://${ZAHN_HOST}/${rest}${url.search}`, 301);
    }
    return env.ASSETS.fetch(request);
  }
};
