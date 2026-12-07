# meta-agent-projekte

## SolarAudit-Website

- `index.html` – Startseite (Länderwahl), `404.html` – Fehlerseite
- `photovoltaik-waermepumpen-angebots-auditor/` – DACH-Seite (`#ch`, `#de`, `#at` setzen das Land, z. B. für Anzeigen)
- `us-solar-quote-audit/` – US-Seite
- `assets/` – kompiliertes CSS, lokale Schrift (Inter), Favicon. Keine externen Dienste, keine Cookies.
- `src/` – Quelle für `assets/site.css`. Neu bauen, wenn neue Tailwind-Klassen dazukommen:
  `npx tailwindcss@3.4.17 -c src/tailwind.config.js -i src/site.src.css -o assets/site.css --minify`
