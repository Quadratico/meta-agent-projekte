#!/usr/bin/env python3
"""Erzeugt die Ratgeber-Seiten für zahnplan-check.com.
Aufruf (im Repo-Ordner): python3 src/zahn_ratgeber.py
Danach CSS neu bauen (siehe README), falls neue Tailwind-Klassen dazukommen."""
import json, os, html

BASE = 'zahnersatz-kostenplan-check'
DOMAIN = 'https://zahnplan-check.com'
DATUM = '07.12.2026'
ISO = '2026-12-07'

def p(t): return f'<p class="mt-4 text-slate-600 leading-relaxed">{t}</p>'
def h2(i, t): return f'<h2 id="s{i}" class="scroll-mt-20 mt-12 text-2xl font-extrabold tracking-tight text-slate-900">{t}</h2>'
def ul(items, warn=False):
    cls = 'bg-amber-50 border-amber-200' if warn else 'bg-white border-slate-200'
    sym = '<span class="text-amber-600 font-extrabold shrink-0">!</span>' if warn else '<span class="text-sky-600 font-extrabold shrink-0">✓</span>'
    return '<ul class="mt-5 space-y-3">' + ''.join(f'<li class="flex gap-3 {cls} border rounded-2xl p-4">{sym}<div class="text-sm sm:text-base text-slate-700 leading-relaxed">{x}</div></li>' for x in items) + '</ul>'
def table(head, rows):
    th = ''.join(f'<th class="text-left font-bold text-slate-700 px-4 py-3">{h}</th>' for h in head)
    tr = ''.join('<tr class="border-t border-slate-100">' + ''.join(f'<td class="px-4 py-3 text-slate-700">{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<div class="mt-5 overflow-x-auto bg-white border border-slate-200 rounded-2xl"><table class="w-full text-sm"><thead class="bg-slate-50"><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'

CTA = '''<aside class="mt-12 bg-slate-900 text-white rounded-3xl p-7 sm:p-9 shadow-xl relative overflow-hidden">
      <div class="pointer-events-none absolute -top-24 -right-24 w-72 h-72 rounded-full bg-sky-500/20 blur-3xl"></div>
      <div class="relative">
        <h2 class="text-xl sm:text-2xl font-extrabold tracking-tight">{titel}</h2>
        <p class="mt-3 text-sm sm:text-base text-slate-300 leading-relaxed">Der Zahnplan-Check rechnet Ihren Festzuschuss mit der amtlichen Tabelle nach, prüft GOZ-Faktoren und Laborkosten und gibt Ihnen fertige Rückfragen an die Praxis. Bericht als PDF in wenigen Minuten, 39 €.</p>
        <a href="/#kaufen" class="mt-6 inline-flex items-center gap-2 bg-sky-500 hover:bg-sky-400 text-slate-950 font-extrabold py-3.5 px-6 rounded-xl shadow-lg transition-all">Kostenplan prüfen lassen →</a>
      </div>
    </aside>'''

SEITEN = [
 dict(slug='festzuschuss-2027',
  title='Festzuschuss Zahnersatz 2027: Kasse zahlt 10 Prozentpunkte weniger | Zahnplan-Check',
  h1='Festzuschuss für Zahnersatz 2027: Was sich ändert und was Sie jetzt tun sollten',
  desc='Ab 01.01.2027 sinkt der Festzuschuss für Zahnersatz um 10 Prozentpunkte. Entscheidend ist das Bewilligungsdatum. Mit Rechenbeispiel und Checkliste bis 31.12.2026.',
  intro='Wer im neuen Jahr Kronen, Brücken oder eine Prothese braucht, zahlt voraussichtlich deutlich mehr selbst. Der Festzuschuss der gesetzlichen Krankenkassen sinkt ab dem 1. Januar 2027 um 10 Prozentpunkte. Hier steht, was das in Euro bedeutet und warum das Datum der Bewilligung zählt, nicht der Behandlungstermin.',
  sections=[
   ('Die neuen Prozentsätze', p('Der Festzuschuss richtet sich nach dem Befund und wird als Prozentsatz der Regelversorgung gezahlt. Mit dem GKV-Beitragssatzstabilisierungsgesetz sinken alle Stufen außer dem Härtefall um 10 Prozentpunkte:') + table(['Bonusheft', 'bis 31.12.2026', 'ab 01.01.2027'], [['ohne Bonus', '60 %', '50 %'], ['5 Jahre lückenlos', '70 %', '60 %'], ['10 Jahre lückenlos', '75 %', '65 %'], ['Härtefall', '100 %', '100 %']]) + p('Die genauen Euro-Beträge für 2027 legt der Gemeinsame Bundesausschuss noch fest. Die Größenordnung ergibt sich aber schon aus den Prozentsätzen.')),
   ('Was das in Euro bedeutet', p('Beispiel: drei Kronen im Seitenzahnbereich, eine davon verblendet, Bonusheft 5 Jahre. Mit den amtlichen Beträgen 2026 zahlt die Kasse rund <strong>930,72 €</strong>. Wird derselbe Plan erst 2027 bewilligt, sind es voraussichtlich nur noch rund <strong>797,75 €</strong>. Der Eigenanteil steigt also um etwa <strong>133 €</strong>, ohne dass sich an der Behandlung etwas ändert.') + p('Bei Brücken, Implantat-Versorgungen oder Prothesen ist der Unterschied entsprechend größer, oft mehrere hundert Euro.')),
   ('Warum das Bewilligungsdatum zählt', p('Maßgeblich ist der Tag, an dem Ihre Krankenkasse den Heil- und Kostenplan bewilligt, nicht der Tag der Behandlung. Eine Bewilligung gilt in der Regel sechs Monate. Wer den Plan noch 2026 bewilligt bekommt, kann also auch im Frühjahr 2027 behandeln lassen und behält den höheren Zuschuss.')),
   ('Checkliste bis 31.12.2026', ul(['Heil- und Kostenplan bei der Praxis anfordern, falls noch nicht geschehen.', 'Plan sofort bei der Krankenkasse einreichen, zusammen mit dem Bonusheft. Fragen Sie nach, ob die Bewilligung noch im Dezember möglich ist.', 'Prüfen, ob der Bonus (5 oder 10 Jahre) im Plan eingetragen ist. Fehlende Einträge kosten 10 bis 15 Prozentpunkte.', 'Bei geringem Einkommen nach der Härtefallregelung fragen (100 % Zuschuss).', 'Plan vor der Behandlung prüfen lassen: Steigerungsfaktoren, Laborkosten, Eigenanteil. Eine Bewilligung verpflichtet Sie noch nicht zur Behandlung.'])),
  ],
  faq=[('Gilt der neue Satz auch, wenn der Plan schon 2026 bewilligt wurde?', 'Nein. Maßgeblich ist das Bewilligungsdatum. Ein 2026 bewilligter Plan behält die alten Prozentsätze, solange die Bewilligung gültig ist (in der Regel sechs Monate).'), ('Ändert sich auch der Härtefall?', 'Nein. Härtefälle erhalten weiterhin 100 % der Regelversorgung.'), ('Kann ich den Plan bewilligen lassen und später entscheiden?', 'Ja. Die Bewilligung verpflichtet nicht zur Behandlung. Sie sichert nur den Zuschuss für die Gültigkeitsdauer.')],
  cta='Sicher gehen vor dem Jahreswechsel?'),
 dict(slug='heil-und-kostenplan-pruefen',
  title='Heil- und Kostenplan prüfen: 12 Punkte vor der Zahnbehandlung | Zahnplan-Check',
  h1='Heil- und Kostenplan prüfen: 12 Punkte vor der Zahnbehandlung',
  desc='So prüfen Sie Ihren Heil- und Kostenplan für Zahnersatz: Befunde, Bonus, Festzuschuss, Versorgungsart, GOZ-Faktoren, Laborkosten. Mit Warnsignalen und Rückfragen an die Praxis.',
  intro='Der Heil- und Kostenplan (HKP) ist für Laien schwer zu lesen: Befundnummern, BEMA- und GOZ-Positionen, Faktoren und geschätzte Laborkosten. Mit diesen 12 Punkten erkennen Sie, ob der Plan stimmig ist und wo Sie nachfragen sollten.',
  sections=[
   ('Teil 1: Kassenanteil', ul(['<strong>Befunde:</strong> Jeder geplante Zahn sollte mit einer Befundnummer (z. B. 1.1 für eine Krone) eingetragen sein. Fehlende Befunde bedeuten fehlenden Zuschuss.', '<strong>Bonus:</strong> Ist das Bonusheft (5 oder 10 Jahre) vermerkt? Ohne Eintrag gibt es 10 bzw. 15 Prozentpunkte weniger.', '<strong>Festzuschuss:</strong> Der Betrag lässt sich mit der amtlichen Tabelle nachrechnen. Abweichungen sollten Sie klären.', '<strong>Datum:</strong> Ab 01.01.2027 sinkt der Zuschuss. Reichen Sie den Plan rechtzeitig ein (<a class="underline" href="/festzuschuss-2027/">mehr dazu</a>).'])),
   ('Teil 2: Versorgungsart', ul(['<strong>Regelversorgung:</strong> Die Standardlösung. Hier ist der Eigenanteil am niedrigsten.', '<strong>Gleichartige Versorgung:</strong> Zum Beispiel Keramik statt Metall. Die Mehrkosten rechnet die Praxis privat nach GOZ ab.', '<strong>Andersartige Versorgung:</strong> Zum Beispiel Implantat statt Brücke. Die gesamte Leistung wird privat abgerechnet, die Kasse zahlt den Festzuschuss dazu.', '<strong>Vergleich:</strong> Bitten Sie um einen Vergleichsplan mit Regelversorgung. So sehen Sie, was die Wunschversorgung zusätzlich kostet.'])),
   ('Teil 3: Privatanteil', ul(['<strong>Steigerungsfaktor:</strong> Über dem 2,3-fachen Satz braucht es eine schriftliche, auf Sie bezogene Begründung (<a class="underline" href="/goz-steigerungsfaktor/">GOZ-Faktor erklärt</a>).', '<strong>GOZ-Beträge:</strong> Der Euro-Betrag einer Position ergibt sich aus Punktzahl, Punktwert (5,62421 Cent) und Faktor. Er lässt sich nachrechnen.', '<strong>Material und Labor:</strong> Meist nur geschätzt. Fragen Sie nach einer Aufstellung und ob ein anderes Labor günstiger wäre.', '<strong>Eigenanteil:</strong> Liegt er weit über dem Festzuschuss, lohnt eine Zweitmeinung (Zahnärztekammer, KZV oder Krankenkasse, meist kostenlos).'])),
   ('Warnsignale', ul(['Faktor 3,5 ohne Begründung im Plan.', 'Bonus fehlt, obwohl das Bonusheft lückenlos ist.', 'Laborkosten als Pauschale ohne Aufstellung.', 'Sie sollen eine Vereinbarung über mehr als den 3,5-fachen Satz unterschreiben, ohne die Kosten zu verstehen.'], warn=True)),
  ],
  faq=[('Muss ich den Heil- und Kostenplan selbst bei der Kasse einreichen?', 'Viele Praxen reichen ihn elektronisch ein. Fragen Sie nach, ob und wann das passiert ist, vor allem wegen der Zuschuss-Senkung 2027.'), ('Was ist der Unterschied zwischen BEMA und GOZ?', 'BEMA ist die Gebührenordnung der Kassenleistungen, GOZ die Gebührenordnung für private Leistungen. Beim Zahnersatz kommen oft beide in einem Plan vor.'), ('Kann ich den Plan ablehnen?', 'Ja. Sie können eine andere Versorgung besprechen, eine Zweitmeinung einholen oder einen Plan bei einer anderen Praxis anfordern.')],
  cta='Keine Zeit für 12 Punkte?'),
 dict(slug='goz-steigerungsfaktor',
  title='GOZ-Faktor 2,3 oder 3,5: Wann ist der Steigerungsfaktor erlaubt? | Zahnplan-Check',
  h1='GOZ-Steigerungsfaktor 2,3 oder 3,5: Wann ist er erlaubt?',
  desc='Was der GOZ-Steigerungsfaktor bedeutet, wann über 2,3 eine Begründung nötig ist und was über 3,5 gilt. Mit Rechenbeispiel und Fragen an die Praxis.',
  intro='Im privaten Teil des Heil- und Kostenplans steht hinter jeder GOZ-Position ein Faktor, oft 2,3 oder 3,5. Er bestimmt, wie teuer die Leistung wird. Hier steht, was erlaubt ist und wann Sie nachfragen sollten.',
  sections=[
   ('So entsteht der Betrag', p('Jede GOZ-Leistung hat eine Punktzahl. Punktzahl mal Punktwert (5,62421 Cent) ergibt den Einfachsatz. Dieser wird mit dem Faktor multipliziert. Beispiel GOZ 2210 (Vollkrone, 1678 Punkte): Einfachsatz rund 94,37 €, beim 2,3-fachen rund 217,06 €, beim 3,5-fachen rund 330,31 €.')),
   ('Die drei Stufen', table(['Faktor', 'Was gilt'], [['1,0 bis 2,3', 'Regelspanne. Keine Begründung nötig.'], ['über 2,3 bis 3,5', 'Nur mit schriftlicher Begründung, die sich auf Ihren Fall bezieht (z. B. besondere Schwierigkeit oder Zeitaufwand).'], ['über 3,5', 'Nur mit einer schriftlichen Vereinbarung vor der Behandlung, die Sie unterschreiben.']]) + p('Eine Begründung wie „erhöhter Aufwand“ ohne Bezug zu Ihrem Fall reicht in der Regel nicht.')),
   ('Was Sie tun können', ul(['Fragen Sie nach der Begründung für jeden Faktor über 2,3, schriftlich.', 'Bitten Sie um eine Abrechnung zum 2,3-fachen Satz, wenn keine besondere Schwierigkeit vorliegt.', 'Unterschreiben Sie eine Vereinbarung über mehr als 3,5 nur, wenn Sie die Mehrkosten in Euro kennen.', 'Bei Zusatzversicherungen: Viele erstatten nur bis 3,5. Klären Sie das vorab.'])),
  ],
  faq=[('Ist der Faktor 3,5 verboten?', 'Nein. Er ist erlaubt, braucht aber eine schriftliche, patientenbezogene Begründung.'), ('Muss die Begründung schon im Kostenplan stehen?', 'Spätestens in der Rechnung muss sie stehen. Es ist sinnvoll, schon vor der Behandlung danach zu fragen.'), ('Wie hoch ist der GOZ-Punktwert?', 'Der Punktwert beträgt 5,62421 Cent und gilt seit 1988 unverändert.')],
  cta='Faktoren in Ihrem Plan prüfen lassen?'),
]

def seite(s):
    url = f'{DOMAIN}/{s["slug"]}/'
    toc = ''.join(f'<li><a href="#s{i}" class="hover:text-sky-700">{t}</a></li>' for i, (t, _) in enumerate(s['sections'], 1))
    body = ''
    for i, (t, inner) in enumerate(s['sections'], 1):
        body += f'\n    <section class="mt-12">{h2(i, t)}{inner}</section>'
        if i == 2: body += '\n    ' + CTA.format(titel=s['cta'])
    faq_html = ''.join(f'<details class="bg-white border border-slate-200 rounded-2xl p-5"><summary class="font-bold cursor-pointer">{q}</summary><p class="mt-3 text-slate-600 leading-relaxed">{a}</p></details>' for q, a in s['faq'])
    art = json.dumps({'@context': 'https://schema.org', '@type': 'Article', 'headline': s['h1'], 'inLanguage': 'de', 'datePublished': ISO, 'dateModified': ISO, 'mainEntityOfPage': url, 'publisher': {'@type': 'Organization', 'name': 'Quadratico'}}, ensure_ascii=False)
    faq = json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in s['faq']]}, ensure_ascii=False)
    weitere = ''.join(f'<li><a class="underline hover:text-sky-700" href="/{o["slug"]}/">{o["h1"]}</a></li>' for o in SEITEN if o is not s)
    return f'''<!DOCTYPE html>
<html lang="de" class="scroll-smooth">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(s["title"])}</title>
  <meta name="description" content="{html.escape(s["desc"])}" />
  <link rel="canonical" href="{url}" />
  <meta name="theme-color" content="#0f172a" />
  <link rel="icon" href="/assets/favicon-zahn.svg" type="image/svg+xml" />
  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="Zahnplan-Check" />
  <meta property="og:title" content="{html.escape(s["h1"])}" />
  <meta property="og:description" content="{html.escape(s["desc"])}" />
  <meta property="og:url" content="{url}" />
  <link rel="preload" href="/assets/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="stylesheet" href="/assets/site.css" />
  <script type="application/ld+json">{art}</script>
  <script type="application/ld+json">{faq}</script>
</head>
<body class="bg-slate-50 text-slate-900 font-sans antialiased">
  <header class="sticky top-0 z-40 bg-white/85 backdrop-blur-md border-b border-slate-200/80">
    <div class="max-w-5xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
      <a href="/" class="flex items-center gap-2.5">
        <img src="/assets/favicon-zahn.svg" alt="" class="w-9 h-9 rounded-xl" />
        <span class="whitespace-nowrap font-extrabold tracking-tight text-base sm:text-lg">Zahnplan-Check</span>
      </a>
      <a href="/#kaufen" class="inline-flex items-center gap-2 whitespace-nowrap bg-slate-900 hover:bg-sky-600 text-white text-sm font-semibold px-4 py-2.5 rounded-xl shadow-sm transition-all">Plan prüfen lassen</a>
    </div>
  </header>
  <main class="max-w-3xl mx-auto px-4 sm:px-6 py-12 sm:py-16">
    <span class="inline-block text-xs font-bold uppercase tracking-wider text-sky-700 bg-sky-100 px-3 py-1 rounded-full">Ratgeber · {DATUM}</span>
    <h1 class="mt-4 text-3xl sm:text-4xl font-extrabold tracking-tight leading-tight">{s["h1"]}</h1>
    <p class="mt-5 text-slate-600 sm:text-lg leading-relaxed">{s["intro"]}</p>
    <nav class="mt-8 bg-white border border-slate-200 rounded-2xl p-5" aria-label="Inhalt">
      <div class="text-xs font-bold uppercase tracking-wider text-slate-500">Inhalt</div>
      <ol class="mt-3 list-decimal pl-5 space-y-1.5 text-sm font-medium text-slate-700">{toc}</ol>
    </nav>{body}
    <section class="mt-12">
      <h2 class="text-2xl font-extrabold tracking-tight text-slate-900">Häufige Fragen</h2>
      <div class="mt-5 space-y-3">{faq_html}</div>
    </section>
    <section class="mt-12 text-sm text-slate-600">
      <h2 class="text-lg font-bold text-slate-900">Weitere Ratgeber</h2>
      <ul class="mt-3 space-y-2">{weitere}</ul>
      <p class="mt-6 text-xs text-slate-400">Allgemeine Information, keine medizinische oder rechtliche Beratung. Stand {DATUM}.</p>
    </section>
  </main>
  <footer class="bg-white border-t border-slate-200 py-8">
    <div class="max-w-5xl mx-auto px-4 sm:px-6 flex flex-wrap gap-x-5 gap-y-2 justify-center text-sm text-slate-500">
      <a href="/" class="hover:text-slate-900">Zahnplan-Check</a>
      <a href="/#impressum" class="hover:text-slate-900">Impressum</a>
      <a href="/#datenschutz" class="hover:text-slate-900">Datenschutz</a>
      <a href="/#agb" class="hover:text-slate-900">AGB</a>
    </div>
  </footer>
</body>
</html>
'''

if __name__ == '__main__':
    for s in SEITEN:
        d = os.path.join(BASE, s['slug']); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w').write(seite(s))
        print('geschrieben:', d)
