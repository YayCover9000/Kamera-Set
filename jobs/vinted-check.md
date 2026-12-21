# Job: Vinted-Check (low token, standardisiert)

Modell: haiku/sonnet-klein. Ziel: neue Vinted-Angebote prüfen und kurz bewerten.

## Ablauf
1. `python3 -I jobs/vinted_fetch.py` ausführen: ruft die Suchen aus `jobs/suchen.txt` ab (nur Seite 1, max. 20 Treffer, Kategorie Objektive, Titelfilter). Bei 403 wiederholt das Skript selbst; Vinted braucht einen Browser-User-Agent, die Domain `www.vinted.de` muss freigegeben sein. Priorität: erst Tele, dann Makro.
2. Pro Treffer nur extrahieren: Titel, Preis, Zustand, Link. Keine Beschreibungen/Bilder laden, außer Treffer ist Kandidat.
3. Gegen `jobs/bewertung.md` bewerten.
4. Ergebnis anhängen an `jobs/ergebnisse/YYYY-MM-DD.md`, nur Treffer mit Urteil ✅ (Schnäppchenmodus, siehe `bewertung.md`; 🤔 weglassen). Bereits gemeldete Links (in früheren Ergebnissen) überspringen.
5. Jeden ✅-Treffer mit ⭐ am Zeilenanfang markieren (`⭐ ✅ | ...`) und in `SUCHLISTE.md` unter „Top-Funde offen“ eintragen (Modell, Preis, Link, Datum). Vorhandene Einträge beim Lauf prüfen: Link nicht mehr abrufbar/verkauft → streichen. Der Nutzer tippt auf „Merken“ direkt in Vinted (kein Login/Zugriff auf sein Konto).
6. Optional bei neuem ⭐-Fund: Zeile in `uebersicht/objektive.csv` ergänzen/aktualisieren und `python3 uebersicht/erzeuge_uebersicht.py` ausführen (erzeugt `VERGLEICH.md` + Grafik; braucht matplotlib). Bei Kauf/Verkauf eines Objektivs Status in der CSV auf `habe` bzw. entfernen.
7. Commit + Push auf den Arbeitsbranch.

## Ausgabeformat (je Treffer, eine Zeile)
`[⭐ bei ✅] ✅|🤔 | Modell | Preis | Zustand | Link | 1 Satz Begründung`
