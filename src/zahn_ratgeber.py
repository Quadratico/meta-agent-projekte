#!/usr/bin/env python3
"""Erzeugt die Ratgeber-Seiten für zahnplan-check.com.
Aufruf (im Repo-Ordner): python3 src/zahn_ratgeber.py
Danach CSS neu bauen (siehe README), falls neue Tailwind-Klassen dazukommen.
Die Euro-Beträge stehen in src/festzuschuesse.csv (amtliche Tabellen des G-BA)."""
import csv, json, os, html

BASE = 'zahnersatz-kostenplan-check'
DOMAIN = 'https://zahnplan-check.com'
VEROEFFENTLICHT = '2026-12-07'  # Stand einer Seite, falls sie kein eigenes 'stand' hat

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

# Festzuschüsse: Kurztexte je Befund (maßgeblich ist der Wortlaut der Festzuschuss-Richtlinie)
BEFUNDE = [
 ('Kronen und Stiftaufbauten', [
  ('1.1', 'Zahn stark zerstört, Krone nötig, je Zahn'),
  ('1.2', 'Zahn mit großen Defekten, Teilkrone nötig, je Zahn'),
  ('1.3', 'zusätzlich: Verblendung im sichtbaren Bereich (Zähne 15–25 und 34–44), je Verblendung'),
  ('1.4', 'Wurzelbehandelter Zahn, vorgefertigter Stiftaufbau aus Metall, je Zahn'),
  ('1.5', 'Wurzelbehandelter Zahn, gegossener Stiftaufbau aus Metall, je Zahn')]),
 ('Brücken (Lücken zwischen Zähnen)', [
  ('2.1', 'Ein fehlender Zahn, je Lücke'),
  ('2.2', 'Zwei nebeneinander fehlende Zähne, je Lücke'),
  ('2.3', 'Drei nebeneinander fehlende Zähne, je Kiefer'),
  ('2.4', 'Frontzahnlücke mit vier nebeneinander fehlenden Zähnen, je Kiefer'),
  ('2.5', 'Weitere Lücke mit einem fehlenden Zahn direkt neben einer anderen Lücke'),
  ('2.6', 'Zuschlag bei schräg zueinander stehenden Pfeilerzähnen, je Lücke'),
  ('2.7', 'zusätzlich: Verblendung im sichtbaren Bereich (Zähne 15–25 und 34–44), je Verblendung')]),
 ('Teilprothesen (größere Lücken, verkürzte Zahnreihe)', [
  ('3.1', 'Alle übrigen Lücken oder fehlende Zähne am Ende der Zahnreihe, je Kiefer'),
  ('3.2', 'zusätzlich: Verankerung an Restzähnen (Teleskopkronen), je Eckzahn oder erstem kleinen Backenzahn, höchstens zweimal je Kiefer')]),
 ('Wenige Restzähne oder zahnloser Kiefer', [
  ('4.1', 'Höchstens 3 Restzähne im Oberkiefer'),
  ('4.2', 'Zahnloser Oberkiefer (Totalprothese)'),
  ('4.3', 'Höchstens 3 Restzähne im Unterkiefer'),
  ('4.4', 'Zahnloser Unterkiefer (Totalprothese)'),
  ('4.5', 'Zuschlag, wenn eine Metallbasis nötig ist, je Kiefer'),
  ('4.6', 'zusätzlich: Verankerung mit Teleskopkronen bei höchstens 3 Restzähnen, je Ankerzahn'),
  ('4.7', 'Zuschlag: Verblendung einer Teleskopkrone im sichtbaren Bereich, je Ankerzahn'),
  ('4.8', 'zusätzlich: Verankerung mit Wurzelstiftkappen bei höchstens 3 Restzähnen, je Ankerzahn'),
  ('4.9', 'Zuschlag, wenn die Kieferlage schwer zu bestimmen ist (Stützstiftregistrierung)')]),
 ('Übergangsprothesen (endgültige Versorgung noch nicht möglich)', [
  ('5.1', 'Nach Verlust von bis zu 4 Zähnen, je Kiefer'),
  ('5.2', 'Nach Verlust von 5 bis 8 Zähnen, je Kiefer'),
  ('5.3', 'Nach Verlust von mehr als 8 Zähnen, je Kiefer'),
  ('5.4', 'Zahnloser Kiefer, je Kiefer')]),
 ('Reparatur, Erweiterung, Unterfütterung', [
  ('6.0', 'Prothese reparieren ohne Abdruck und ohne Zahntechnik, je Prothese'),
  ('6.1', 'Prothese reparieren ohne Abdruck, mit Zahntechnik, je Prothese'),
  ('6.2', 'Prothese reparieren mit Abdruck, Kunststoffbereich, je Prothese'),
  ('6.3', 'Prothese reparieren, gegossener Metallbereich, je Prothese'),
  ('6.4', 'Prothese um 1 Zahn erweitern, Kunststoffbereich, je Prothese'),
  ('6.4.1', 'jeder weitere Zahn, Kunststoffbereich'),
  ('6.5', 'Prothese um 1 Zahn erweitern, gegossener Metallbereich, je Prothese'),
  ('6.5.1', 'jeder weitere Zahn, gegossener Metallbereich'),
  ('6.6', 'Teilprothese unterfüttern, je Prothese'),
  ('6.7', 'Totalprothese oder Deckprothese unterfüttern, je Kiefer'),
  ('6.8', 'Krone oder Brücke wieder befestigen, je Zahn'),
  ('6.8.1', 'Adhäsivbrücke wieder befestigen, je Flügel'),
  ('6.9', 'Verblendung im sichtbaren Bereich reparieren oder erneuern, je Verblendung'),
  ('6.10', 'Innen- oder Außenteil einer Teleskopkrone erneuern, je Zahn')]),
 ('Vorhandener Zahnersatz auf Implantaten', [
  ('7.1', 'Krone auf Implantat erneuern bei Einzelzahnlücke, je Krone'),
  ('7.2', 'Größere Versorgung auf Implantaten erneuern, je Krone, Brückenanker oder Brückenglied, höchstens viermal je Kiefer'),
  ('7.3', 'Verblendung (Facette) reparieren, je Facette'),
  ('7.4', 'Festsitzenden Zahnersatz wieder befestigen, je Krone oder Brückenanker'),
  ('7.5', 'Prothese auf Implantaten erneuern, je Prothese'),
  ('7.6', 'Zuschlag bei stark abgebautem, zahnlosem Kiefer, je Verbindungselement, höchstens viermal je Kiefer'),
  ('7.7', 'Totalprothese zu einer Prothese auf Implantaten umbauen, je Prothese')]),
]
STUFEN = ['ohne_bonus', 'bonus_5', 'bonus_10', 'haertefall']
with open('src/festzuschuesse.csv', encoding='utf-8') as f:
    BETRAEGE = {(r['jahr'], r['befund']): {k: float(r[k]) for k in STUFEN} for r in csv.DictReader(f)}

def euro(v): return f'{v:,.2f}'.replace(',', ' ').replace('.', ',').replace(' ', '.')
def eur(v): return euro(v) + '&nbsp;€'
def summe(jahr, codes, stufe): return round(sum(BETRAEGE[(jahr, c)][stufe] for c in codes), 2)
def fz_tabelle(jahr):
    """Alle Befunde eines Jahres. Auf dem Handy steht der Text über den vier Beträgen, sonst daneben."""
    kopf = '<th scope="col" class="hidden sm:table-cell text-left align-bottom font-bold px-4 py-3">Befund</th>' + ''.join(f'<th scope="col" class="text-right align-bottom font-bold px-3 py-2.5 sm:py-3">{h}</th>' for h in ['ohne Bonus', 'Bonus 5&nbsp;Jahre', 'Bonus 10&nbsp;Jahre', 'Härtefall'])
    zeilen = ''
    for titel, befunde in BEFUNDE:
        zeilen += f'<tr class="block sm:table-row border-t border-slate-200 bg-slate-50"><th scope="colgroup" colspan="5" class="block sm:table-cell text-left font-bold text-slate-900 px-3 sm:px-4 py-2.5">{titel}</th></tr>'
        for nr, text in befunde:
            zahlen = ''.join(f'<td class="text-right whitespace-nowrap tabular-nums text-slate-900 px-3 pb-2.5 sm:py-2.5">{euro(BETRAEGE[(jahr, nr)][s])}</td>' for s in STUFEN)
            zeilen += f'<tr class="grid grid-cols-4 sm:table-row border-t border-slate-100 align-top"><td class="col-span-4 text-slate-600 px-3 sm:px-4 pt-2.5 pb-1 sm:py-2.5"><strong class="text-slate-900">{nr}</strong> {text}</td>{zahlen}</tr>'
    return f'<div class="mt-5 bg-white border border-slate-200 rounded-2xl"><table class="block sm:table w-full text-sm"><caption class="sr-only">Festzuschüsse {jahr} in Euro je Befund</caption><thead class="block sm:table-header-group sticky top-16 z-10 text-slate-700"><tr class="grid grid-cols-4 sm:table-row bg-slate-100 rounded-t-2xl">{kopf}</tr></thead><tbody class="block sm:table-row-group">{zeilen}</tbody></table></div>'
def fz_beispiele(stufe):
    """Häufige Fälle: Zuschuss 2026, 2027 und Unterschied."""
    faelle = [('Krone im Seitenzahnbereich', ['1.1']), ('Krone mit Verblendung', ['1.1', '1.3']), ('Brücke oder Implantat für 1 fehlenden Zahn', ['2.1']), ('Brücke für 2 fehlende Zähne nebeneinander', ['2.2']), ('Teilprothese mit 2 Teleskopkronen, je Kiefer', ['3.1', '3.2', '3.2']), ('Totalprothese Oberkiefer', ['4.2']), ('Totalprothese Unterkiefer', ['4.4'])]
    kopf = '<th scope="col" class="text-left align-bottom font-bold px-3 sm:px-4 py-3">Bonusheft 5&nbsp;Jahre</th>' + ''.join(f'<th scope="col" class="text-right align-bottom font-bold px-2 sm:px-4 py-3">{h}</th>' for h in ['Bewilligt 2026', 'Bewilligt ab&nbsp;2027', 'Sie zahlen mehr'])
    zeilen = ''
    for name, codes in faelle:
        a, b = summe('2026', codes, stufe), summe('2027', codes, stufe)
        zeilen += f'<tr class="border-t border-slate-100"><td class="text-slate-700 px-3 sm:px-4 py-3">{name}</td>' + ''.join(f'<td class="text-right whitespace-nowrap tabular-nums px-2 sm:px-4 py-3 {farbe}">{euro(x)}</td>' for x, farbe in ((a, 'text-slate-700'), (b, 'text-slate-700'), (a - b, 'font-bold text-rose-700'))) + '</tr>'
    return f'<div class="mt-5 bg-white border border-slate-200 rounded-2xl overflow-hidden"><table class="w-full text-xs sm:text-sm"><caption class="sr-only">Festzuschuss in Euro für häufige Fälle, 2026 und 2027</caption><thead class="bg-slate-50 text-slate-700"><tr>{kopf}</tr></thead><tbody>{zeilen}</tbody></table></div>'

CTA = '''<aside class="mt-12 bg-slate-900 text-white rounded-3xl p-7 sm:p-9 shadow-xl relative overflow-hidden">
      <div class="pointer-events-none absolute -top-24 -right-24 w-72 h-72 rounded-full bg-sky-500/20 blur-3xl"></div>
      <div class="relative">
        <h2 class="text-xl sm:text-2xl font-extrabold tracking-tight">{titel}</h2>
        <p class="mt-3 text-sm sm:text-base text-slate-300 leading-relaxed">Der Zahnplan-Check rechnet Ihren Festzuschuss mit der amtlichen Tabelle nach, prüft GOZ-Faktoren und Laborkosten und gibt Ihnen fertige Rückfragen an die Praxis. Bericht als PDF in wenigen Minuten, 39 €.</p>
        <a href="/#kaufen" class="mt-6 inline-flex items-center gap-2 bg-sky-500 hover:bg-sky-400 text-slate-950 font-extrabold py-3.5 px-6 rounded-xl shadow-lg transition-all">Kostenplan prüfen lassen →</a>
      </div>
    </aside>'''

SEITEN = [
 dict(slug='festzuschuss-2027', stand='2026-12-27',
  title='Festzuschuss Zahnersatz 2027: Tabelle mit allen Beträgen | Zahnplan-Check',
  h1='Festzuschuss für Zahnersatz 2027: alle Beträge und was sich ändert',
  desc='Alle Festzuschüsse für Zahnersatz 2027 in Euro: die amtliche Tabelle mit 48 Befunden, ohne Bonus, mit 5 und 10 Jahren Bonusheft, im Vergleich zu 2026. Mit Beispielen und Checkliste.',
  intro='Für Bewilligungen ab dem 1. Januar 2027 zahlen die gesetzlichen Krankenkassen bei Kronen, Brücken und Prothesen 10 Prozentpunkte weniger dazu. Der Gemeinsame Bundesausschuss (G-BA) hat die neuen Euro-Beträge am 17.&nbsp;Dezember 2026 beschlossen. Hier finden Sie <a class="underline" href="#tabelle">die Tabelle mit allen Beträgen</a>, Beispiele und was jetzt zu tun ist.',
  sections=[
   ('Die neuen Prozentsätze', p('Der Festzuschuss richtet sich nach dem Befund und wird als Prozentsatz der Regelversorgung gezahlt. Mit dem GKV-Beitragssatzstabilisierungsgesetz sinken alle Stufen außer dem Härtefall um 10 Prozentpunkte:') + table(['Bonusheft', 'Bewilligt bis 31.12.2026', 'Bewilligt ab 01.01.2027'], [['ohne Bonus', '60 %', '50 %'], ['5 Jahre lückenlos', '70 %', '60 %'], ['10 Jahre lückenlos', '75 %', '65 %'], ['Härtefall', '100 %', '100 %']]) + p('In Euro sind das rund 14 % weniger ohne Bonus, 11 % weniger mit 5 Jahren und 10 % weniger mit 10 Jahren Bonusheft. Härtefälle bekommen gut 3 % mehr, weil die Beträge der Regelversorgung 2027 steigen.')),
   ('Häufige Fälle in Euro', fz_beispiele('bonus_5') + p(f'Beträge in Euro. Beispiel mit mehreren Befunden: drei Kronen, eine davon verblendet, Bonusheft 5 Jahre. Bei Bewilligung 2026 zahlt die Kasse <strong>{eur(summe("2026", ["1.1"] * 3 + ["1.3"], "bonus_5"))}</strong>, ab 2027 nur noch <strong>{eur(summe("2027", ["1.1"] * 3 + ["1.3"], "bonus_5"))}</strong>. Der Eigenanteil steigt um <strong>{eur(summe("2026", ["1.1"] * 3 + ["1.3"], "bonus_5") - summe("2027", ["1.1"] * 3 + ["1.3"], "bonus_5"))}</strong>, ohne dass sich an der Behandlung etwas ändert.')),
   ('Tabelle: alle Festzuschüsse 2027', '<div id="tabelle" class="scroll-mt-20"></div>' + p('Beträge in Euro für Bewilligungen <strong>ab dem 1. Januar 2027</strong>. Die Befundnummern stehen in Ihrem Heil- und Kostenplan. Gibt es mehrere Befunde, werden die Beträge addiert.') + fz_tabelle('2027') + '<details class="mt-5 bg-white border border-slate-200 rounded-2xl p-5"><summary class="font-bold cursor-pointer">Zum Vergleich: alle Beträge 2026 (für Bewilligungen bis 31.12.2026)</summary>' + fz_tabelle('2026') + '</details>' + '<p class="mt-4 text-xs text-slate-500 leading-relaxed">Quelle: Festzuschuss-Richtlinie des G-BA, <a class="underline" href="https://www.g-ba.de/beschluesse/8221/" target="_blank" rel="noopener">Beschluss vom 17.12.2026</a>, gültig ab 01.01.2027, sofern das Bundesgesundheitsministerium nicht widerspricht. Beträge 2026: Festzuschuss-Richtlinie in der bis 31.12.2026 geltenden Fassung. Die Kurztexte sind von uns, maßgeblich ist der Wortlaut der Richtlinie. Nicht aufgeführt sind die Befunde 8.1 bis 8.6 (nicht abgeschlossene Behandlungen), dafür gibt es nur anteilige Beträge.</p>'),
   ('Warum das Bewilligungsdatum zählt', p('Maßgeblich ist der Tag, an dem Ihre Krankenkasse den Heil- und Kostenplan bewilligt, nicht der Tag der Behandlung. Wer die Bewilligung bis zum 31. Dezember 2026 hat, behält den höheren Zuschuss, wenn der Zahnersatz innerhalb von sechs Monaten eingesetzt wird. Für spätere Bewilligungen gelten die neuen Beträge, auch wenn der Plan schon 2026 ausgestellt wurde.')),
   ('Was Sie jetzt tun sollten', ul(['<strong>Plan ist bis 31.12.2026 bewilligt:</strong> Achten Sie auf die sechs Monate. Läuft die Bewilligung ab, gelten bei einer neuen die niedrigeren Beträge.', '<strong>Plan ist noch nicht bewilligt:</strong> Reichen Sie ihn sofort ein. Bewilligt die Kasse erst ab 2027, stimmt der Zuschuss in einem Plan von 2026 nicht mehr und Ihr Eigenanteil steigt. Bitten Sie die Praxis dann um einen aktualisierten Plan.', '<strong>Bonus prüfen:</strong> Sind 5 oder 10 Jahre im Plan eingetragen? Fehlt der Eintrag, verlieren Sie 10 bis 15 Prozentpunkte.', '<strong>Härtefall prüfen:</strong> Bei geringem Einkommen zahlt die Kasse weiterhin 100 % der Regelversorgung.', '<strong>Rest des Plans prüfen:</strong> Steigerungsfaktoren, Laborkosten, Eigenanteil. Eine Bewilligung verpflichtet Sie noch nicht zur Behandlung.'])),
  ],
  faq=[('Gelten die neuen Beträge auch, wenn der Plan schon 2026 bewilligt wurde?', 'Nein. Maßgeblich ist das Bewilligungsdatum. Ein bis zum 31. Dezember 2026 bewilligter Plan behält die alten Beträge, solange die Bewilligung gültig ist (in der Regel sechs Monate).'), ('Mein Plan ist von 2026, aber noch nicht bewilligt. Stimmt der Zuschuss noch?', 'Nur wenn die Krankenkasse ihn bis zum 31. Dezember 2026 bewilligt. Bei einer späteren Bewilligung gelten die Beträge 2027. Der Zuschuss ist dann niedriger als im Plan eingetragen und Ihr Eigenanteil höher.'), ('Sind die Beträge für 2027 endgültig?', 'Der Gemeinsame Bundesausschuss hat sie am 17. Dezember 2026 beschlossen. Sie gelten ab dem 1. Januar 2027, sofern das Bundesgesundheitsministerium nicht widerspricht.'), ('Ändert sich auch der Härtefall?', 'Der Prozentsatz nicht: Härtefälle erhalten weiterhin 100 % der Regelversorgung. In Euro ist das 2027 gut 3 % mehr als 2026.'), ('Kann ich den Plan bewilligen lassen und später entscheiden?', 'Ja. Die Bewilligung verpflichtet nicht zur Behandlung. Sie sichert nur den Zuschuss für die Gültigkeitsdauer.')],
  cta='Stimmt der Zuschuss in Ihrem Plan?'),
 dict(slug='heil-und-kostenplan-pruefen', stand='2026-12-27',
  title='Heil- und Kostenplan prüfen: 12 Punkte vor der Zahnbehandlung | Zahnplan-Check',
  h1='Heil- und Kostenplan prüfen: 12 Punkte vor der Zahnbehandlung',
  desc='So prüfen Sie Ihren Heil- und Kostenplan für Zahnersatz: Befunde, Bonus, Festzuschuss, Versorgungsart, GOZ-Faktoren, Laborkosten. Mit Warnsignalen und Rückfragen an die Praxis.',
  intro='Der Heil- und Kostenplan (HKP) ist für Laien schwer zu lesen: Befundnummern, BEMA- und GOZ-Positionen, Faktoren und geschätzte Laborkosten. Mit diesen 12 Punkten erkennen Sie, ob der Plan stimmig ist und wo Sie nachfragen sollten.',
  sections=[
   ('Teil 1: Kassenanteil', ul(['<strong>Befunde:</strong> Jeder geplante Zahn sollte mit einer Befundnummer (z. B. 1.1 für eine Krone) eingetragen sein. Fehlende Befunde bedeuten fehlenden Zuschuss.', '<strong>Bonus:</strong> Ist das Bonusheft (5 oder 10 Jahre) vermerkt? Ohne Eintrag gibt es 10 bzw. 15 Prozentpunkte weniger.', '<strong>Festzuschuss:</strong> Der Betrag lässt sich mit der <a class="underline" href="/festzuschuss-2027/#tabelle">amtlichen Tabelle</a> nachrechnen. Abweichungen sollten Sie klären.', '<strong>Datum:</strong> Für Bewilligungen ab 01.01.2027 gelten niedrigere Zuschüsse. Steht in einem noch nicht bewilligten Plan der Betrag von 2026, steigt Ihr Eigenanteil (<a class="underline" href="/festzuschuss-2027/">mehr dazu</a>).'])),
   ('Teil 2: Versorgungsart', ul(['<strong>Regelversorgung:</strong> Die Standardlösung. Hier ist der Eigenanteil am niedrigsten.', '<strong>Gleichartige Versorgung:</strong> Zum Beispiel Keramik statt Metall. Die Mehrkosten rechnet die Praxis privat nach GOZ ab.', '<strong>Andersartige Versorgung:</strong> Zum Beispiel Implantat statt Brücke. Die gesamte Leistung wird privat abgerechnet, die Kasse zahlt den Festzuschuss dazu.', '<strong>Vergleich:</strong> Bitten Sie um einen Vergleichsplan mit Regelversorgung. So sehen Sie, was die Wunschversorgung zusätzlich kostet.'])),
   ('Teil 3: Privatanteil', ul(['<strong>Steigerungsfaktor:</strong> Über dem 2,3-fachen Satz braucht es eine schriftliche, auf Sie bezogene Begründung (<a class="underline" href="/goz-steigerungsfaktor/">GOZ-Faktor erklärt</a>).', '<strong>GOZ-Beträge:</strong> Der Euro-Betrag einer Position ergibt sich aus Punktzahl, Punktwert (5,62421 Cent) und Faktor. Er lässt sich nachrechnen.', '<strong>Material und Labor:</strong> Meist nur geschätzt. Fragen Sie nach einer Aufstellung und ob ein anderes Labor günstiger wäre.', '<strong>Eigenanteil:</strong> Liegt er weit über dem Festzuschuss, lohnt eine Zweitmeinung (Zahnärztekammer, KZV oder Krankenkasse, meist kostenlos).'])),
   ('Warnsignale', ul(['Faktor 3,5 ohne Begründung im Plan.', 'Bonus fehlt, obwohl das Bonusheft lückenlos ist.', 'Laborkosten als Pauschale ohne Aufstellung.', 'Sie sollen eine Vereinbarung über mehr als den 3,5-fachen Satz unterschreiben, ohne die Kosten zu verstehen.'], warn=True)),
  ],
  faq=[('Muss ich den Heil- und Kostenplan selbst bei der Kasse einreichen?', 'Viele Praxen reichen ihn elektronisch ein. Fragen Sie nach, ob und wann das passiert ist. Das Datum der Bewilligung entscheidet, ob die Zuschüsse von 2026 oder die niedrigeren von 2027 gelten.'), ('Was ist der Unterschied zwischen BEMA und GOZ?', 'BEMA ist die Gebührenordnung der Kassenleistungen, GOZ die Gebührenordnung für private Leistungen. Beim Zahnersatz kommen oft beide in einem Plan vor.'), ('Kann ich den Plan ablehnen?', 'Ja. Sie können eine andere Versorgung besprechen, eine Zweitmeinung einholen oder einen Plan bei einer anderen Praxis anfordern.')],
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
    iso = s.get('stand', VEROEFFENTLICHT)
    datum = '.'.join(reversed(iso.split('-')))
    toc = ''.join(f'<li><a href="#s{i}" class="hover:text-sky-700">{t}</a></li>' for i, (t, _) in enumerate(s['sections'], 1))
    body = ''
    for i, (t, inner) in enumerate(s['sections'], 1):
        body += f'\n    <section class="mt-12">{h2(i, t)}{inner}</section>'
        if i == 2: body += '\n    ' + CTA.format(titel=s['cta'])
    faq_html = ''.join(f'<details class="bg-white border border-slate-200 rounded-2xl p-5"><summary class="font-bold cursor-pointer">{q}</summary><p class="mt-3 text-slate-600 leading-relaxed">{a}</p></details>' for q, a in s['faq'])
    art = json.dumps({'@context': 'https://schema.org', '@type': 'Article', 'headline': s['h1'], 'inLanguage': 'de', 'datePublished': VEROEFFENTLICHT, 'dateModified': iso, 'mainEntityOfPage': url, 'publisher': {'@type': 'Organization', 'name': 'Quadratico'}}, ensure_ascii=False)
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
    <span class="inline-block text-xs font-bold uppercase tracking-wider text-sky-700 bg-sky-100 px-3 py-1 rounded-full">Ratgeber · Stand {datum}</span>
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
      <p class="mt-6 text-xs text-slate-400">Allgemeine Information, keine medizinische oder rechtliche Beratung. Stand {datum}.</p>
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
