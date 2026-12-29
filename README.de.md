<p align="center"><img src="https://raw.githubusercontent.com/DanStasiak/blattwaechter/main/custom_components/blattwaechter/brand/icon@2x.png" width="130" alt="Blattwächter"></p>
<p align="center"><img src="https://raw.githubusercontent.com/DanStasiak/blattwaechter/main/docs/mascot-faces.png" width="360" alt="The Blattwächter guardian in five moods"></p>

# Blattwächter für Home Assistant

🇬🇧 [English version](README.md)

**Dein KI-Mitgärtner für Home Assistant.** Eine KI sieht sich deine Pflanze jeden Tag an, liest deine Sensoren und sagt dir, wie es ihr geht und was als Nächstes zu tun ist. Dazu kommt alles, was ein Anbau braucht: Samen, Pflanzungen von Tag 1 bis zur Ernte, Pflegelog, Fotos, Live-Werte und Diagramme.

Deutsch und Englisch, hell und dunkel, für Handy und Desktop. Die KI wählst du: ein Cloud-Dienst oder ein Modell bei dir zu Hause.

<p align="center"><img src="https://raw.githubusercontent.com/DanStasiak/blattwaechter/main/docs/phone-dark-de.webp" width="300" alt="Blattwächter auf dem Handy"></p>

## Installieren
1. Öffne in Home Assistant den Marketplace, füge `https://github.com/DanStasiak/blattwaechter` über den Link hinzu (Typ: Integration) und installiere **Blattwächter**.
2. Starte Home Assistant neu.
3. Einstellungen → Geräte & Dienste → Integration hinzufügen → **Blattwächter**.

Ohne Marketplace: Kopiere `custom_components/blattwaechter` in deinen Ordner `config/custom_components` und starte neu.

## Der KI-Mitgärtner
1. **Er schaut hin.** Einmal am Tag oder wenn du auf **KI fragen** tippst, sieht die KI ein frisches Bild der Pflanzenkamera.
2. **Er kennt die Pflanze.** Dazu bekommt sie Tageszahl, Temperatur, Luftfeuchte, Boden und Licht, die letzten Wasser- und Düngergaben, deine neuesten Notizen und ihr eigenes letztes Urteil.
3. **Er sagt es dir.** Gesund, im Auge behalten oder braucht Hilfe, mit dem Grund in einfachen Worten und einem kleinen nächsten Schritt.
4. **Er führt das Tagebuch.** Die tägliche Prüfung schreibt einen Eintrag und speichert ihr Bild. Das kannst du ausschalten.
5. **Der Wächter zeigt es.** Sein Gesicht ändert sich mit dem Urteil. Ein Blick genügt.

**Einschalten:** Richte eine KI-Integration ein, die einen [AI Task](https://www.home-assistant.io/integrations/ai_task/) anbietet und Bilder lesen kann, und mache sie in Home Assistant zum Standard für KI-Aufgaben. Öffne dann in Blattwächter eine Pflanzung → **Einstellungen und Sensoren**, wähle die Kamera und setze den Haken bei der täglichen Prüfung.

**Gut zu wissen:** Die KI berät nur. Sie schaltet kein Gerät, gießt nicht und düngt nicht. Sie kann sich irren, also sieh dir die Pflanze an, bevor du handelst. Bild und Messwerte gehen an den KI-Dienst, den du gewählt hast, und der kann dafür Geld verlangen. Liefert die Kamera kein Bild, sagt dir die Seite, seit wann. Ohne KI funktioniert alles andere genauso.

## Was es kann
- **Ein Wächter mit Launen:** Er lächelt, wenn alles gut ist, wird aufmerksam, wenn heute gedüngt werden muss, und lässt die Blätter hängen, wenn dich eine Pflanze braucht.
- **Wachstumsstufen als Bild:** Keimling, Jungpflanze, Streckung, Blüte, Knospen oder Früchte, erntereif. Du siehst auf einen Blick, wo deine Pflanze steht.
- **Sorten:** Samentüten mit Restbestand, Shop, Angaben, Merkmalen, Notizen und Wunschliste.
- **Pflanzungen:** je eine Seite mit Tageszähler, Erntefenster, Wachstum, Trocknung, Lagerung und Ergebnis.
- **Zielbereiche:** für Temperatur, Luftfeuchte, VPD und Wassertank. Werte außerhalb werden markiert, und der Wächter wird aufmerksam.
- **Bedienen am selben Ort:** Tippe auf einen Live-Wert für den Verlauf oder um Lampe, Lüfter oder Befeuchter mit der Bedienung von Home Assistant zu schalten.
- **Pflegelog:** Wasser und Dünger mit Dosis und pH-Wert, dazu ein Hinweis auf der Seite, wann die nächste Düngung fällig ist.
- **Deine Sensoren:** Wähle je Pflanzung Temperatur, Luftfeuchte, CO2, Boden, Licht, Wassertank, die Sensoren beim Trocknen und eine Kamera. Du siehst Live-Werte und Diagramme der ganzen Pflanzung. Das VPD wird berechnet.
- **Fotos:** hochladen oder mit der Kamera aufnehmen. Orts- und Kameradaten werden vorher entfernt.
- **Ausrüstung:** was du hast und welche Pflanzung es nutzt.
- **Sichere Kopie:** eine kleine Datei über eine Pflanzung zum Weitergeben, ohne Orte, Preise oder Sensoren. Schalte dafür neben der Suche die **Teilen-Ansicht** ein und öffne die Pflanzung.

## Auf deinen Dashboards
Blattwächter hat seine eigene Seite und passt außerdem auf jede Seite deines Home Assistant. Bearbeite ein Dashboard, füge eine Karte hinzu, nimm **Blattwächter** und wähle eine Pflanzung.

<p align="center"><img src="https://raw.githubusercontent.com/DanStasiak/blattwaechter/main/docs/cards-de.webp" width="820" alt="Die Karten von Blattwächter, Wasserwächter und Luftwächter auf einem Dashboard"></p>

Die Karte zeigt die Live-Kamera, das letzte Foto oder den Zeitraffer, die Wachstumsstufe als Zeichnung, die Ernte, das Urteil der KI, das Klima mit kleinen Kurven, das nächste Düngen und deine Geräte. Tippe auf einen Wert für den Verlauf oder auf den Namen, um die App zu öffnen. Ohne Pflanzung zeigt sie alles, was gerade wächst.

**Hast du schon eine Seite voller Karten?** [So ersetzt du alte Karten durch unsere](https://github.com/DanStasiak/wasserwaechter/blob/main/docs/PANELS.de.md) zeigt, was du ersetzt, was du behältst und wie nichts verloren geht.

**Drei Wächter, eine Karte.** Mit [Wasserwächter](https://github.com/DanStasiak/wasserwaechter) und [Luftwächter](https://github.com/DanStasiak/luftwaechter-ha) bekommt die Karte die Reiter **Pflanze**, **Wasser** und **Luft**. Jeder Wächter hat auch eine eigene Karte.

```yaml
type: custom:blattwaechter-card
planting: tomato.g1   # Id oder Name; weglassen für die Kurzform
# picture: false   stage: false   verdict: false   climate: false
# family: false    devices: false  tabs: false     language: de
```

Dürfen nur Administratoren das Tagebuch sehen, bleibt die Karte für alle anderen leer.

<p align="center"><img src="https://raw.githubusercontent.com/DanStasiak/blattwaechter/main/docs/stages-de.webp" width="760" alt="Die sechs Wachstumsstufen: Keimling, Jungpflanze, Streckung, Blüte, Knospen oder Früchte, erntereif"></p>

**Die Wachstumsstufe** reicht von Keimling, Jungpflanze und Streckung bis Blüte, Knospen oder Früchte und erntereif. Blattwächter findet sie über das Erntefenster, das Foto der täglichen KI-Prüfung, den Namen der aktuellen Phase und das Blütedatum. Stimmt sie nicht? Wähle sie selbst unter Einstellungen und Sensoren.

## Auf dem Desktop
Wähle unten auf der Seite **In eigenem Fenster öffnen**. Das Tagebuch füllt dann ein eigenes Fenster, ohne die Seitenleiste von Home Assistant.

## Umzug in ein anderes Home Assistant
1. Öffne im alten unten auf der Seite **Deine Daten: Export und Import** und wähle **Alles exportieren**.
2. Wähle im neuen **Aus einem anderen Blattwächter importieren** und nimm diese Datei.
3. Heißen Sensoren oder Kameras dort anders, zeigt Blattwächter sie an und du wählst die neuen.

Die Datei enthält alles: Sorten, Pflanzungen, Logs, Fotos, Ausrüstung, Sensorauswahl und Einstellungen. Sie ist nicht verschlüsselt, behandle sie also vertraulich.

## Sensoren einrichten
1. Öffne eine Pflanzung und tippe neben *Klima jetzt* auf **Sensoren ändern** (oder neben *KI fragen* auf **Einstellungen**).
2. Jede Zeile sagt, wofür der Sensor ist, welcher genutzt wird und welchen Wert er gerade hat. Tippe auf **Wählen** oder **Ändern**, gib einen Teil des Namens ein und nimm den richtigen.
3. Die Abschnitte **Grenzen und Warnungen**, **Düngen** und **KI-Mitgärtner und Zustand** schalten den Rest ein.

Das Fragezeichen auf der Seite beantwortet „Wie geht das …“ Schritt für Schritt, bringt dich zur richtigen Einstellung und erklärt, was jeder Wert bedeutet.

## Die Einstellungen einer Pflanzung finden
1. Tippe unter *Wächst gerade* auf **Pflanzung öffnen**, oder tippe auf **Pflanzungen** und wähle eine.
2. Bleib oben auf ihrer Seite. Tippe unter der Tageszahl, neben **KI fragen**, auf **Einstellungen**. **Einstellungen und Sensoren**, etwas weiter unten, öffnet dasselbe Fenster.
3. Tippe auf eine Überschrift, um den Teil zu öffnen, zum Beispiel **KI-Mitgärtner und Zustand**. **Speichern** behält deine Änderungen, **Abbrechen** lässt alles, wie es war.

Auf einem breiten Bildschirm scrollt die Liste links für sich. Um die Seite zu bewegen, halte die Maus über die rechte Seite.

## Die Knöpfe fehlen?
- **Die Teilen-Ansicht ist an.** Das sagt dir eine Leiste oben: Tippe darin auf **Ausschalten**. Die Teilen-Ansicht ist dafür da, die Seite jemandem zu zeigen. Sie blendet Preise, Sensoren, Orte und alles zum Bearbeiten aus und löscht nichts. Jeder Browser merkt sie sich selbst. Sie kann also am Computer an sein und auf dem Handy aus.
- **Du darfst nur lesen.** Ändern können nur Administratoren von Home Assistant. Melde dich mit einem Administrator-Konto an.
- **Die Pflanzung ist beendet.** *KI fragen* und die Einstellungen daneben gibt es nur bei laufenden Pflanzungen. Nimm **Einstellungen und Sensoren**.

## Aktualisieren
Neue Versionen erscheinen als Leiste auf der Seite (für Administratoren): **Jetzt aktualisieren**, dann **Home Assistant neu starten**. Der übliche Weg über Einstellungen → Updates geht auch.

**Hat es geklappt?** Die genutzte Version steht ganz unten auf der Seite. Vergleiche sie mit den [Änderungen](CHANGELOG.md). Noch die alte? Starte Home Assistant neu und lade dann die Seite neu.

## Entitäten und Blueprints
Jede laufende Pflanzung ist ein Gerät mit drei Entitäten: **Zustand** (gesund, im Auge behalten, braucht Hilfe), **Tag** und **Aufmerksamkeit** (an, wenn dich etwas braucht, mit den Gründen als Attribut). Fertige Blueprints: [Pflanze braucht Aufmerksamkeit](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FDanStasiak%2Fblattwaechter%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fblattwaechter%2Fattention.yaml), [Zustand geändert](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FDanStasiak%2Fblattwaechter%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fblattwaechter%2Fhealth_changed.yaml), [täglicher Pflanzenbericht](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FDanStasiak%2Fblattwaechter%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fblattwaechter%2Fdaily_report.yaml).

## Mit den anderen Wächtern
<p align="center"><img src="https://raw.githubusercontent.com/DanStasiak/blattwaechter/main/docs/family.webp" width="720" alt="Die Wächter nebeneinander"></p>

**Eine Leiste für alle.** Ist mehr als ein Wächter installiert, bringt dich die Leiste oben von einem zum nächsten. Die kleinen Gesichter zeigen, wie es dort steht, und ein oranger oder roter Punkt heißt: Schau mal nach. Die Sprache, die du dort wählst, gilt für alle in diesem Browser.

Jede App läuft allein. Zusammen können sie mehr:
- **[Wasserwächter](https://github.com/DanStasiak/wasserwaechter):** Wähle in den Einstellungen seiner Zone die Pflanzung. Seine Warnungen stehen dann an der Pflanze, trockene Erde wird nur einmal gemeldet, du siehst, wann die Pflanze Wasser braucht, jedes Gießen kommt ins Pflegeprotokoll, und nach der Ernte wird die Zone still. Geht es einer Pflanze in seit einem Tag nasser Erde nicht gut, heißt es: nicht gießen.
- **[Luftwächter](https://github.com/DanStasiak/luftwaechter-ha):** Solange eine Ernte trocknet, sagt sein Raum, wie feucht die Luft ist und was hilft. Bei Kälte rät er zu kurzem Lüften, wo Pflanzen wachsen. Blattwächter findet den Raum aus den Sensoren der Pflanze; stimmt er nicht, wähle ihn unter **Einstellungen und Sensoren → Die Pflanzung → Raum**.
- **[Spawächter](https://github.com/DanStasiak/spawaechter)** kümmert sich um den Whirlpool: Frost, Kosten und Pflege. Mit Pflanzen hat er nichts zu tun, aber er teilt Leiste, Aussehen und Sprache.
- **[Stromwächter](https://github.com/DanStasiak/stromwaechter)** achtet auf Solaranlage, Batterie, Gefrierschränke und den Verbrauch in der Nacht und meldet sich, wenn Strom verloren geht. Auch er arbeitet allein.
- **Die KI** sieht auch die letzten Gießvorgänge und die Raumluft.

Für Entwickler: [die gemeinsame Sprache](docs/FAMILY.md) (englisch).

> **Was meinst du?** Eine App über allen Wächtern, mit einer Liste „Jetzt tun“ fürs ganze Haus: Bisher ist das nur eine Idee. Sieh dir die Vorschau an und sag mir mit einem Klick, ob du sie nutzen würdest: [stasiak.net](https://www.stasiak.net/de.html#hauswaechter). Sie würde einen kleinen Betrag kosten, die Wächter bleiben kostenlos.

## Automationen
Die Aktionen `blattwaechter.take_photo`, `blattwaechter.add_care`, `blattwaechter.add_entry` und `blattwaechter.set_health` schreiben ins Tagebuch. Die Kennung einer Pflanzung steht auf ihrer Seite.

`blattwaechter.ai_check` fragt die KI und gibt das Urteil zurück, zum Beispiel für eine Nachricht, wenn eine Pflanze Hilfe braucht. Ein Beispiel steht in der [englischen Anleitung](README.md#automations).

## Gut zu wissen
- Alle im Haus können das Tagebuch lesen, ändern können es nur Administratoren. Eine Option beschränkt es ganz auf Administratoren.
- Diagramme brauchen Sensoren mit Langzeitstatistik (`state_class`).
- Fotos brauchen eine Anmeldung. Die Seite nutzt signierte Links, die zu deiner Anmeldung gehören und nach einem Tag enden. Ist das Tagebuch nur für Administratoren, sind es auch seine Fotos.
- Das Tagebuch ist Teil deiner Home-Assistant-Backups.

## Aus demselben Haus
[Luftwächter für Home Assistant](https://github.com/DanStasiak/luftwaechter-ha) achtet auf die Luft in deinen Räumen, dazu gibt es ein [Windows-Widget](https://github.com/DanStasiak/airguard-widget).

## Unterstützen
Problem gefunden? [Issue eröffnen](https://github.com/DanStasiak/blattwaechter/issues). Wenn es dir gefällt, kannst du mir [einen Kaffee spendieren](https://buymeacoffee.com/dstasiak) oder [PayPal nutzen](https://paypal.biz/DanStasiak).

<p align="center"><a href="https://www.stasiak.net"><img src="https://www.stasiak.net/brand/banner-github.png?v=5" width="640" alt="Dan Stasiak: Home Assistant tools, 3D prints, smart caravan"></a></p>
