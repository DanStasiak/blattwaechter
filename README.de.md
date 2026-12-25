<p align="center"><img src="https://raw.githubusercontent.com/DanStasiak/blattwaechter/main/custom_components/blattwaechter/brand/icon@2x.png" width="130" alt="Blattwächter"></p>
<p align="center"><img src="https://raw.githubusercontent.com/DanStasiak/blattwaechter/main/docs/mascot-faces.png" width="360" alt="The Blattwächter guardian in five moods"></p>

# Blattwächter für Home Assistant

🇬🇧 [English version](README.md)

Ein Pflanzentagebuch in der Seitenleiste von Home Assistant: deine Samentüten, jede Pflanzung von Tag 1 bis zur Ernte, Fotos, Pflegelog und Diagramme aus deinen eigenen Sensoren. Deutsch und Englisch, hell und dunkel, für Handy und Desktop. Ohne Cloud und ohne Konto.

<p align="center"><img src="https://raw.githubusercontent.com/DanStasiak/blattwaechter/main/docs/phone-dark-de.webp" width="300" alt="Blattwächter auf dem Handy"></p>

## Installieren
1. Öffne in Home Assistant den Marketplace, füge `https://github.com/DanStasiak/blattwaechter` über den Link hinzu (Typ: Integration) und installiere **Blattwächter**.
2. Starte Home Assistant neu.
3. Einstellungen → Geräte & Dienste → Integration hinzufügen → **Blattwächter**.

Ohne Marketplace: Kopiere `custom_components/blattwaechter` in deinen Ordner `config/custom_components` und starte neu.

## Was es kann
- **Ein Wächter mit Launen:** Er lächelt, wenn alles gut ist, wird aufmerksam, wenn heute gedüngt werden muss, und lässt die Blätter hängen, wenn dich eine Pflanze braucht.
- **Sorten:** Samentüten mit Restbestand, Shop, Angaben, Merkmalen, Notizen und Wunschliste.
- **Pflanzungen:** je eine Seite mit Tageszähler, Erntefenster, Wachstum, Trocknung, Lagerung und Ergebnis.
- **Pflegelog:** Wasser und Dünger mit Dosis und pH-Wert, dazu ein Hinweis auf der Seite, wann die nächste Düngung fällig ist.
- **Deine Sensoren:** Wähle je Pflanzung Temperatur, Luftfeuchte, Boden, Licht und Kamera. Du siehst Live-Werte und Diagramme der ganzen Pflanzung. Das VPD wird berechnet.
- **Fotos:** hochladen oder mit der Kamera aufnehmen. Orts- und Kameradaten werden vorher entfernt.
- **Ausrüstung:** was du hast und welche Pflanzung es nutzt.
- **Sichere Kopie:** eine kleine Datei über eine Pflanzung zum Weitergeben, ohne Orte, Preise oder Sensoren.

## Auf dem Desktop
Wähle unten auf der Seite **In eigenem Fenster öffnen**. Das Tagebuch füllt dann ein eigenes Fenster, ohne die Seitenleiste von Home Assistant.

## Automationen
Die Aktionen `blattwaechter.take_photo`, `blattwaechter.add_care` und `blattwaechter.add_entry` schreiben ins Tagebuch. Die Kennung einer Pflanzung steht auf ihrer Seite.

## Gut zu wissen
- Alle im Haus können das Tagebuch lesen, ändern können es nur Administratoren. Eine Option beschränkt es ganz auf Administratoren.
- Diagramme brauchen Sensoren mit Langzeitstatistik (`state_class`).
- Fotos werden ohne Anmeldung unter einer zufälligen 128-Bit-Adresse ausgeliefert, wie hochgeladene Bilder in Home Assistant selbst. Wer die genaue Adresse hat, kann das Foto öffnen.
- Das Tagebuch ist Teil deiner Home-Assistant-Backups. Unten auf der Seite kannst du es auch in eine Datei sichern und wiederherstellen.

## Aus demselben Haus
[Luftwächter für Home Assistant](https://github.com/DanStasiak/luftwaechter-ha) achtet auf die Luft in deinen Räumen, dazu gibt es ein [Windows-Widget](https://github.com/DanStasiak/airguard-widget).

## Unterstützen
Problem gefunden? [Issue eröffnen](https://github.com/DanStasiak/blattwaechter/issues). Wenn es dir gefällt, kannst du mir [einen Kaffee spendieren](https://buymeacoffee.com/dstasiak).
