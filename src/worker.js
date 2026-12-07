// Cloudflare Worker: liefert die statischen Seiten aus und trennt die beiden Marken.
// - solaraudit-check.com: SolarAudit wie bisher; die alte Zahn-Adresse leitet auf zahnplan-check.com um.
// - zahnplan-check.com: nur der Zahnersatz-Kostenplan-Check (Startseite = Verkaufsseite).
const ZAHN_HOST = 'zahnplan-check.com';
const ZAHN_PFAD = '/zahnersatz-kostenplan-check/';

const ZAHN_ROBOTS = `User-agent: *\nAllow: /\n\nSitemap: https://${ZAHN_HOST}/sitemap.xml\n`;
const ZAHN_SITEMAP = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n  <url><loc>https://${ZAHN_HOST}/</loc><lastmod>2026-12-07</lastmod></url>\n</urlset>\n`;

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const host = url.hostname.toLowerCase();

    if (host === 'www.' + ZAHN_HOST) {
      url.hostname = ZAHN_HOST;
      return Response.redirect(url.toString(), 301);
    }

    if (host === ZAHN_HOST) {
      const p = url.pathname;
      if (p === '/robots.txt') return new Response(ZAHN_ROBOTS, { headers: { 'content-type': 'text/plain; charset=utf-8' } });
      if (p === '/sitemap.xml') return new Response(ZAHN_SITEMAP, { headers: { 'content-type': 'application/xml; charset=utf-8' } });
      if (p.startsWith('/assets/')) return env.ASSETS.fetch(request);
      if (p === '/' || p === '/index.html') {
        url.pathname = ZAHN_PFAD;
        return env.ASSETS.fetch(new Request(url.toString(), request));
      }
      // SolarAudit-Seiten und alte Pfade gehören nicht zu dieser Marke
      return Response.redirect(`https://${ZAHN_HOST}/`, 301);
    }

    // SolarAudit-Domain: alte Zahn-Adresse auf die eigene Domain umleiten
    if (url.pathname === ZAHN_PFAD || url.pathname === ZAHN_PFAD.slice(0, -1) || url.pathname === ZAHN_PFAD + 'index.html') {
      return Response.redirect(`https://${ZAHN_HOST}/${url.search}${url.hash}`, 301);
    }
    return env.ASSETS.fetch(request);
  }
};
