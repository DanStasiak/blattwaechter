# Changelog

## 0.11.4
- **Photos need a login now.** Until now anyone who had the exact address of a photo, the time-lapse or the picture of the daily AI check could open it. The page now uses signed links that belong to your login and end after a day. If the journal is for administrators only, that counts for the photos too. Old addresses no longer work.
- Exporting and importing the journal no longer slows down Home Assistant while the file is opened and closed.
- DE: **Fotos brauchen jetzt eine Anmeldung.** Bisher konnte jeder, der die genaue Adresse hatte, ein Foto, den Zeitraffer oder das Bild der täglichen KI-Prüfung öffnen. Die Seite nutzt jetzt signierte Links, die zu deiner Anmeldung gehören und nach einem Tag enden. Ist das Tagebuch nur für Administratoren, gilt das auch für die Fotos. Alte Adressen funktionieren nicht mehr.
- DE: Export und Import des Tagebuchs bremsen Home Assistant beim Öffnen und Schließen der Datei nicht mehr.

## 0.11.3
- **A fifth guardian:** [Stromwächter](https://github.com/DanStasiak/stromwaechter) notices when electricity is lost without anybody seeing it: battery, solar system, freezers and the use at night. If it is installed, the bar at the top takes you there. The help knows it too.
- DE: **Ein fünfter Wächter:** [Stromwächter](https://github.com/DanStasiak/stromwaechter) merkt, wenn unbemerkt Strom verloren geht: Batterie, Solaranlage, Gefrierschränke und der Verbrauch in der Nacht. Ist er installiert, bringt dich die Leiste oben zu ihm. Auch die Hilfe kennt ihn.

## 0.11.2
- **A fourth guardian:** [Spawächter](https://github.com/DanStasiak/spawaechter) looks after the hot tub. If it is installed, the bar at the top takes you there. The help knows it too.
- DE: **Ein vierter Wächter:** [Spawächter](https://github.com/DanStasiak/spawaechter) kümmert sich um den Whirlpool. Ist er installiert, bringt dich die Leiste oben zu ihm. Auch die Hilfe kennt ihn.

## 0.11.1
- The help explains how to replace old dashboard cards with ours, step by step: what to replace, what to keep and how to do it without losing anything.
- DE: Die Hilfe erklärt Schritt für Schritt, wie du alte Dashboard-Karten durch unsere ersetzt: was du ersetzt, was du behältst und wie dabei nichts verloren geht.

## 0.11.0
- **New: a card for your dashboards.** Edit any dashboard, add a card, pick Blattwächter and choose the planting. It shows the camera, the last photo or the time-lapse, the day, the harvest, the verdict of the AI, the climate with small curves, the next feeding and your devices. Without a planting it lists everything that is growing.
- **Three guardians, one card.** With Wasserwächter 0.7 and Luftwächter 0.32 the card gets the tabs Plant, Water and Air. It shows only the ones you have.
- **New: the growth stage as a picture.** Seedling, young plant, stretching, flowering, buds or fruit, ready to harvest: the drawing shows where your plant is, on the card and on its page. Blattwächter finds the stage from the harvest window, the photo of the daily AI check, the name of the current phase and the flowering date. You can also choose it yourself in the settings.
- Long log entries open as one running text. The link stands at the end and changes from *Read more* to *Show less*.
- The attention entity tells the stage as `growth`, for your own automations.
- DE: **Neu: eine Karte für deine Dashboards.** Bearbeite ein Dashboard, füge eine Karte hinzu, nimm Blattwächter und wähle die Pflanzung. Sie zeigt die Kamera, das letzte Foto oder den Zeitraffer, den Tag, die Ernte, das Urteil der KI, das Klima mit kleinen Kurven, das nächste Düngen und deine Geräte. Ohne Pflanzung zeigt sie alles, was gerade wächst.
- DE: **Drei Wächter, eine Karte.** Mit Wasserwächter 0.7 und Luftwächter 0.32 bekommt die Karte die Reiter Pflanze, Wasser und Luft. Sie zeigt nur die, die du hast.
- DE: **Neu: die Wachstumsstufe als Bild.** Keimling, Jungpflanze, Streckung, Blüte, Knospen oder Früchte, erntereif: Die Zeichnung zeigt, wo deine Pflanze steht, auf der Karte und auf ihrer Seite. Blattwächter findet die Stufe über das Erntefenster, das Foto der täglichen KI-Prüfung, den Namen der aktuellen Phase und das Blütedatum. Du kannst sie in den Einstellungen auch selbst wählen.
- DE: Lange Einträge im Log klappen als ein durchgehender Text auf. Der Link steht am Ende und wechselt von *Weiterlesen* zu *Weniger zeigen*.
- DE: Die Entität Aufmerksamkeit nennt die Stufe als `growth`, für deine eigenen Automationen.

## 0.10.0
- New: **choose the room of a planting**, under Settings and sensors, The planting. Luftwächter then gives airing advice that is good for the plants in that room, and the AI knows the air around the plant.
- Blattwächter still finds the room by itself from the sensors and shows which one it found. Choose one only if it is wrong, or if the plant has no sensors. Rooms that Luftwächter watches are marked.
- The page of a planting shows its room, and whether Luftwächter watches the air there. The help explains it.
- DE: Neu: **Wähle den Raum einer Pflanzung**, unter Einstellungen und Sensoren, Die Pflanzung. Der Luftwächter rät in diesem Raum dann so zum Lüften, dass es auch den Pflanzen guttut, und die KI kennt die Luft um die Pflanze.
- DE: Blattwächter findet den Raum weiterhin selbst aus den Sensoren und zeigt, welchen er gefunden hat. Wähle nur dann einen, wenn er falsch ist oder die Pflanze keine Sensoren hat. Räume, die der Luftwächter bewacht, sind gekennzeichnet.
- DE: Die Seite einer Pflanzung zeigt ihren Raum und ob der Luftwächter dort die Luft bewacht. Die Hilfe erklärt es.

## 0.9.1
- Fixed on the iPhone: the empty strip above the bar is gone, and the menu at the bottom is no longer cut off.
- DE: Behoben auf dem iPhone: Der leere Streifen über der Leiste ist weg, und das Menü unten ist nicht mehr abgeschnitten.

## 0.9.0
- **One family, one look.** Blattwächter, Wasserwächter and Luftwächter now look and work like one app: the same header, cards, buttons, windows, fonts and status words. Each keeps its own colour: green for plants, blue for water, violet for air.
- **A bar at the top** takes you from one guardian to the next. It shows only the ones you have installed. The small faces tell you how things stand there, and a dot means: have a look.
- **One language for all.** Choose EN or DE in the bar, and all guardians in this browser follow. Help is always at the right end of the bar.
- The language flags and the question mark moved from the page into the bar.
- DE: **Eine Familie, ein Aussehen.** Blattwächter, Wasserwächter und Luftwächter sehen jetzt aus wie eine App und bedienen sich auch so: gleicher Kopf, gleiche Karten, Knöpfe, Fenster, Schriften und Worte für den Zustand. Jeder behält seine Farbe: Grün für Pflanzen, Blau für Wasser, Violett für Luft.
- DE: **Eine Leiste oben** bringt dich von einem Wächter zum nächsten. Sie zeigt nur die, die du installiert hast. Die kleinen Gesichter sagen, wie es dort steht, und ein Punkt heißt: Schau mal nach.
- DE: **Eine Sprache für alle.** Wähle EN oder DE in der Leiste, und alle Wächter in diesem Browser folgen. Die Hilfe steht immer rechts in der Leiste.
- DE: Die Sprachflaggen und das Fragezeichen sind von der Seite in die Leiste gewandert.

## 0.8.1
- **Share view can no longer hide your buttons unnoticed.** While it is on, a bar stays in sight and says so. **Switch off** in the bar brings all buttons back and takes you to them.
- **New answers in the help** (the question mark): how to open the settings of a planting, what to do when buttons are missing, how Share view works, and how to check that an update worked.
- The help now shows which version you are using. The guides on GitHub explain the same things.
- DE: **Die Teilen-Ansicht kann deine Knöpfe nicht mehr unbemerkt ausblenden.** Solange sie an ist, bleibt eine Leiste im Blick und sagt es dir. **Ausschalten** in der Leiste holt alle Knöpfe zurück und bringt dich zu ihnen.
- DE: **Neue Antworten in der Hilfe** (das Fragezeichen): wie du die Einstellungen einer Pflanzung öffnest, was zu tun ist, wenn Knöpfe fehlen, wie die Teilen-Ansicht funktioniert und wie du prüfst, ob ein Update geklappt hat.
- DE: Die Hilfe zeigt jetzt, welche Version du nutzt. Die Anleitungen auf GitHub erklären dasselbe.

## 0.8.0
- **The daily AI check now keeps the log.** Every day it writes one entry and saves the picture, so the diary and the photos of a plant grow by themselves. The checks have their own fold and do not bury your notes.
- This is on for every plant with a daily check. You can switch it off under Settings and sensors, AI co-grower and health. The pictures are stored in Home Assistant and are part of its backup.
- **You see it when the camera fails.** If the camera gives no picture, the daily check tries three times. Then the page says since when, and what helps. Ask the AI says so as well.
- If the AI does not answer, the page says that too. Until now both only stood in the Home Assistant log.
- The AI reads your own notes, not its earlier checks.
- For automations: the new reason `no_picture`. If you use the blueprint Plant needs attention, import it again, so the message names the reason.
- DE: **Die tägliche KI-Prüfung führt jetzt das Tagebuch.** Jeden Tag schreibt sie einen Eintrag und speichert das Bild. Tagebuch und Fotos einer Pflanze wachsen so von allein. Die Prüfungen haben eine eigene Klappe und verdecken deine Notizen nicht.
- DE: Das gilt für jede Pflanze mit täglicher Prüfung. Ausschalten kannst du es unter Einstellungen und Sensoren, KI-Mitgärtner und Zustand. Die Bilder liegen in Home Assistant und sind Teil seiner Sicherung.
- DE: **Du siehst, wenn die Kamera ausfällt.** Liefert die Kamera kein Bild, versucht es die tägliche Prüfung dreimal. Danach steht auf der Seite, seit wann und was hilft. Auch KI fragen sagt es dir.
- DE: Antwortet die KI nicht, steht das ebenfalls auf der Seite. Bisher stand beides nur im Protokoll von Home Assistant.
- DE: Die KI liest deine eigenen Notizen, nicht ihre früheren Prüfungen.
- DE: Für Automationen: der neue Grund `no_picture`. Nutzt du den Blueprint Pflanze braucht Aufmerksamkeit, importiere ihn neu, damit die Nachricht den Grund nennt.

## 0.7.0
- **When will it need water?** The page of a plant shows the forecast of its linked zone in Wasserwächter 0.5.
- **Set the dry limit once:** leave Needs water below empty, and the start value of the linked zone is used for the marking on the page, if both use the same probe.
- DE: **Wann braucht sie Wasser?** Die Seite einer Pflanze zeigt die Vorhersage ihrer verknüpften Zone aus Wasserwächter 0.5.
- DE: **Trockengrenze nur einmal einstellen:** Lass Braucht Wasser unter leer, dann gilt für die Markierung auf der Seite der Startwert der verknüpften Zone, wenn beide denselben Fühler nutzen.

## 0.6.0
- **Overwatering check:** if a plant does not look well and its soil has been wet for 24 hours, Blattwächter says: do not water, check the roots. It needs a linked zone with a stop value in Wasserwächter 0.4, and a verdict that is not older than three days.
- **The AI co-grower knows more:** with a linked zone it also sees the last five waterings with their effect, the warnings of Wasserwächter, and the air of the room from Luftwächter 0.29. These values go to the AI you chose, without names of rooms.
- For automations: the new reason `too_wet`.
- DE: **Prüfung auf zu viel Wasser:** Geht es einer Pflanze nicht gut und ist ihre Erde seit 24 Stunden nass, sagt Blattwächter: nicht gießen, Wurzeln prüfen. Dafür braucht es eine verknüpfte Zone mit Stoppwert im Wasserwächter 0.4 und ein Urteil, das höchstens drei Tage alt ist.
- DE: **Der KI-Mitgärtner weiß mehr:** Mit einer verknüpften Zone sieht er auch die letzten fünf Gießvorgänge mit ihrer Wirkung, die Warnungen von Wasserwächter und die Raumluft aus Luftwächter 0.29. Diese Werte gehen an die KI, die du gewählt hast, ohne Raumnamen.
- DE: Für Automationen: der neue Grund `too_wet`.

## 0.5.0
- **The guardians talk to each other.** Choose the planting in the zone of Wasserwächter, and its warnings appear here at the plant: empty tank, lost probe, or watered but nothing reached the soil.
- **One alert for dry soil:** if both watch the same probe, only Wasserwächter warns, after the hours you set there. If you get your messages from Blattwächter alone, also set up the attention blueprint of Wasserwächter.
- **Drying guard:** while a harvest dries, Blattwächter warns when the air is too humid (above 65 %, or your own limit). It uses the drying sensor, or the room in Luftwächter, and shows its advice.
- After the harvest there are no more alerts for dry soil and feeding.
- For automations: the event `blattwaechter_phase_changed`, and the new reason `drying_humid`.
- DE: **Die Wächter reden miteinander.** Wähle im Wasserwächter in der Zone die Pflanzung, dann stehen seine Warnungen hier an der Pflanze: Tank leer, Fühler weg oder gegossen, aber in der Erde kam nichts an.
- DE: **Nur eine Meldung bei trockener Erde:** Nutzen beide denselben Fühler, warnt nur noch Wasserwächter, und zwar nach den dort eingestellten Stunden. Wer Nachrichten nur von Blattwächter bekommt, richtet auch den Blueprint von Wasserwächter ein.
- DE: **Trocknungswächter:** Solange eine Ernte trocknet, warnt Blattwächter bei zu feuchter Luft (über 65 % oder deiner eigenen Grenze). Er nutzt den Trocknungssensor oder den Raum im Luftwächter und zeigt dessen Rat.
- DE: Nach der Ernte gibt es keine Meldungen mehr zu trockener Erde und Dünger.
- DE: Für Automationen: das Ereignis `blattwaechter_phase_changed` und der neue Grund `drying_humid`.

## 0.4.2
- If you like the app, you can now also support it via PayPal, next to the coffee link.
- DE: Wenn dir die App gefällt, kannst du sie jetzt auch per PayPal unterstützen, neben dem Kaffee-Link.

## 0.4.1
- **Seeds are easy to find on the phone:** Add a variety and My seeds sit at the top of the first page.
- **On the page of a variety** Edit this variety, Correct the seed count and Add a purchase are now at the top.
- Help: how to add seeds and how to change a variety.
- DE: **Samen findet man am Handy sofort:** Sorte hinzufügen und Meine Samen stehen ganz oben auf der ersten Seite.
- DE: **Auf der Seite einer Sorte** stehen Sorte bearbeiten, Samenanzahl korrigieren und Kauf eintragen jetzt oben.
- DE: Hilfe: wie man Samen hinzufügt und eine Sorte ändert.

## 0.4.0
- **Settings you can read:** five sections instead of one long list. Each sensor says what it is for, which one is used now and its value, with buttons to change or remove it.
- **Lamps, fans and other devices** are picked one by one instead of typed as a list.
- **Help answers "How do I …"** step by step, and a button opens the right part of the settings.
- **What do the readings mean?** The help explains every reading with your value and range, possible causes and what helps, as in Luftwächter.
- Buttons for the sensors, the daily AI check and the settings sit where you need them.
- Fixed: on medium screens the health text was squeezed into a narrow column.
- DE: **Einstellungen, die man versteht:** fünf Abschnitte statt einer langen Liste. Bei jedem Sensor steht, wofür er ist, welcher gerade genutzt wird und sein Wert, mit Knöpfen zum Ändern und Entfernen.
- DE: **Lampen, Lüfter und andere Geräte** wählst du einzeln, statt eine Liste zu tippen.
- DE: **Die Hilfe beantwortet „Wie geht das …“** Schritt für Schritt, und ein Knopf öffnet die richtige Stelle in den Einstellungen.
- DE: **Was bedeuten die Werte?** Die Hilfe erklärt jeden Wert mit deinem Messwert und Bereich, möglichen Ursachen und dem, was hilft, wie in Luftwächter.
- DE: Knöpfe für Sensoren, tägliche KI-Prüfung und Einstellungen stehen dort, wo man sie braucht.
- DE: Behoben: Auf mittelgroßen Bildschirmen war der Text zum Zustand in eine schmale Spalte gequetscht.

## 0.3.0
- **Target ranges** for temperature, humidity, VPD and the water tank: values outside are marked, and the guardian looks alert.
- **Tap a live value** for its history, or to control a lamp, fan or humidifier.
- More sensors per planting: CO2, drying temperature and humidity, water tank level.
- **Entities for automations:** each running planting is a device with health, day and attention.
- Three blueprints: plant needs attention, health changed, daily plant report.
- **Help** on the page (the question mark), and a bar that offers new versions and installs them.
- Diagnostics for bug reports without names, texts or photos, and lines in the system information.
- DE: **Zielbereiche** für Temperatur, Luftfeuchte, VPD und Wassertank: Werte außerhalb werden markiert, und der Wächter wird aufmerksam.
- DE: **Tippe auf einen Live-Wert** für den Verlauf oder um Lampe, Lüfter oder Befeuchter zu bedienen.
- DE: Mehr Sensoren je Pflanzung: CO2, Temperatur und Feuchte beim Trocknen, Füllstand des Wassertanks.
- DE: **Entitäten für Automationen:** Jede laufende Pflanzung ist ein Gerät mit Zustand, Tag und Aufmerksamkeit.
- DE: Drei Blueprints: Pflanze braucht Aufmerksamkeit, Zustand geändert, täglicher Pflanzenbericht.
- DE: **Hilfe** auf der Seite (das Fragezeichen) und eine Leiste, die neue Versionen anbietet und installiert.
- DE: Diagnose für Fehlermeldungen ohne Namen, Texte oder Fotos und Zeilen in den Systeminformationen.

## 0.2.0
- **AI co-grower:** the AI in your Home Assistant looks at the plant's camera picture and readings, once a day or when you tap "Ask the AI". The guardian shows its verdict with his face, with the reason and one next step.
- **Move to another Home Assistant:** export everything to one file, import it from the empty page, and match sensors that have other names there.
- You can also set the health yourself. New actions: `ai_check` and `set_health`.
- DE: **KI-Mitgärtner:** Die KI in deinem Home Assistant sieht sich Kamerabild und Messwerte der Pflanze an, einmal am Tag oder wenn du auf „KI fragen“ tippst. Der Wächter zeigt ihr Urteil mit seinem Gesicht, dazu den Grund und einen nächsten Schritt.
- DE: **Umzug in ein anderes Home Assistant:** alles in eine Datei exportieren, auf der leeren Seite importieren und Sensoren mit anderen Namen zuordnen.
- DE: Du kannst den Zustand auch selbst setzen. Neue Aktionen: `ai_check` und `set_health`.

## 0.1.0
- First version: varieties, plantings, care log, photos, equipment, live values and charts from your sensors, backup file, three actions.
- DE: Erste Version: Sorten, Pflanzungen, Pflegelog, Fotos, Ausrüstung, Live-Werte und Diagramme aus deinen Sensoren, Sicherungsdatei, drei Aktionen.
