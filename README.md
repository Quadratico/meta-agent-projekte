# meta-agent-projekte

## SolarAudit-Website

- `index.html` – Startseite (Länderwahl), `404.html` – Fehlerseite
- `photovoltaik-waermepumpen-angebots-auditor/` – DACH-Seite (`#ch`, `#de`, `#at` setzen das Land, z. B. für Anzeigen)
- `us-solar-quote-audit/` – US-Seite
- `assets/` – kompiliertes CSS, lokale Schrift (Inter), Favicon. Keine externen Dienste, keine Cookies.
- `src/` – Quelle für `assets/site.css`. Neu bauen, wenn neue Tailwind-Klassen dazukommen:
  `npx tailwindcss@3.4.17 -c src/tailwind.config.js -i src/site.src.css -o assets/site.css --minify`

## Zahnplan-Check (zahnplan-check.com)

- `zahnersatz-kostenplan-check/` – Startseite mit Gratis-Rechner, Muster-Bericht und Ratgeber-Seiten. `src/worker.js` liefert den Ordner unter zahnplan-check.com aus und enthält die Sitemap (Datum bei Änderungen anpassen).
- `src/zahn_ratgeber.py` – erzeugt die Ratgeber-Seiten: `python3 src/zahn_ratgeber.py`
- `src/festzuschuesse.csv` – amtliche Festzuschüsse je Jahr und Befund (G-BA). Der G-BA beschließt neue Beträge meist im Dezember. Dann ergänzen: diese Datei, den Rechner in `zahnersatz-kostenplan-check/index.html` und die n8n-Tabelle „ZahnCheck_Festzuschuesse_nach_Jahr“ (dort nur 48 Zeilen mit dem neuen Jahr anfügen).

## Eine Adresse pro Seite

Ist dieselbe Seite unter mehreren Adressen erreichbar, meldet Google sie als Duplikat. Deshalb leiten alle Nebenadressen dauerhaft (301) auf die Hauptadresse um:

- `www`, `workers.dev` und `http`: `src/worker.js`
- alte GitHub-Pages-Adresse: Datei `CNAME`. GitHub leitet damit auf solaraudit-check.com um, die Domain selbst zeigt weiter auf Cloudflare. Nicht löschen, solange GitHub Pages eingeschaltet ist.
