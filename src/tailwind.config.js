// Tailwind-Konfiguration. CSS neu bauen (nur nötig, wenn neue Klassen dazukommen):
//   npx tailwindcss@3.4.17 -c src/tailwind.config.js -i src/site.src.css -o assets/site.css --minify
module.exports = {
  content: { relative: true, files: ['../*.html', '../*/index.html', '../*/*/index.html'] },
  theme: { extend: { fontFamily: { sans: ['Inter', 'system-ui', '-apple-system', 'Segoe UI', 'Roboto', 'sans-serif'] } } },
};
