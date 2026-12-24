# Changelog

Jede Version steht hier zuerst auf Deutsch, direkt darunter auf Englisch.
*Each version is listed in German first, followed by English.*

## [1.8.0] — 2026-12-24

### Neu

* **QR-Codes** als neuer Knopf im Bereich *Hinzufügen*. Folgende Inhaltsarten,
  die passenden Felder erscheinen je nach Wahl: **Link**, **freier Text**,
  **WLAN-Zugang**, **Kontaktdaten**, **Termin** und **Position**.

  Ein erstellter QR-Code lässt sich über denselben Knopf ändern, wenn er
  ausgewählt ist.

  QR-Codes brauchen Platz: Link, freier Text und WLAN-Zugang gehen ab 12 mm
  Band, Kontaktdaten und Termine ab 18 mm. Der Dialog rechnet beim Tippen mit
  und informiert, wie viel Platz verbleibt.

  **Bei WLAN beachten:** Das Passwort steht aktuell als Klartext im QR-Code
  und in der gespeicherten `.ptle`-Datei.

  Die Größe lässt sich stufenlos ziehen. Unter zwei Druckpunkten je Modul
  wird das Lesen unzuverlässig — der Dialog zeigt den Wert in Druckpunkten an.

### Geändert

* **Barcodes und QR-Codes werden ohne Kantenglättung gezeichnet.** Der
  Thermodruck kennt nur Schwarz und Weiß; ein grau geglätteter Modulrand
  wurde beim Schwellwert zufällig zur einen oder anderen Seite gerundet.
  Gestauchte Barcodes lesen sich dadurch deutlich besser.

* Das Paket braucht jetzt **python3-qrcode**. Es liegt in den Paketquellen
  von Ubuntu, Mint und Debian und wird bei der Installation mitgeholt.

### New *(English)*

* **QR codes** as a new button in the *Add* area. The following content
  types, with the matching fields appearing for each: **link**, **plain
  text**, **Wi-Fi access**, **contact details**, **appointment** and
  **position**.

  A QR code that has been created can be edited with the same button while
  it is selected.

  QR codes need room: link, plain text and Wi-Fi access work from 12 mm tape,
  contact details and appointments from 18 mm. The dialog works it out as you
  type and reports how much room is left.

  **Note on Wi-Fi:** the password is currently stored as plain text in the
  QR code and in the saved `.ptle` file.

  The size can be dragged freely. Below two print dots per module reading
  becomes unreliable — the dialog shows the figure in print dots.

### Changed *(English)*

* **Barcodes and QR codes are drawn without anti-aliasing.** Thermal
  printing knows only black and white, and a smoothed grey module edge was
  rounded one way or the other at random by the threshold. Squeezed barcodes
  read considerably better for it.

* The package now requires **python3-qrcode**. It is in the Ubuntu, Mint and
  Debian repositories and is pulled in on installation.

## [1.7.1] — 2026-12-14

### Behoben

* **Knöpfe in Dialogen standen in der falschen Sprache.** Wer TuxLabel auf
  Englisch stellte, bekam beim Schließen mit ungespeicherten Änderungen
  trotzdem Knöpfe in der Sprache seines Systems.

  Grund war das GTK-Plattformthema, das auf Mint und Ubuntu üblich ist: Es
  liefert die Beschriftungen von Standardknöpfen selbst und richtet sich
  dabei nach dem System, nicht nach TuxLabel. Die Knöpfe sind jetzt
  durchgehend selbst beschriftet.

* Der **Zahlenwert im Barcode-Hinweis** verwendete im Deutschen, Spanischen
  und Französischen einen Punkt statt eines Kommas.

### Fixed *(English)*

* **Dialog buttons appeared in the wrong language.** With TuxLabel set to
  English, closing with unsaved changes still showed buttons in the
  language of the system.

  The cause is the GTK platform theme used on Mint and Ubuntu: it supplies
  the labels of standard buttons itself and follows the system rather than
  TuxLabel. All buttons now carry labels of our own.

* The **figure in the barcode hint** used a full stop instead of a comma in
  German, Spanish and French.

## [1.7.0] — 2026-11-27

### Neu

* **Barcodes** als neuer Knopf im Bereich *Hinzufügen*: Nummer eingeben,
  Art wählen, fertig. Zur Wahl stehen **Code 128** für beliebig lange
  Nummern und Buchstaben sowie **EAN-13** für Handelsartikel. Die Nummer
  kann unter den Balken stehen oder weggelassen werden.

  Die Prüfziffer errechnet TuxLabel selbst; bei EAN-13 genügen zwölf Ziffern.
  Ist ein Barcode ausgewählt, ändert derselbe Knopf diesen. Auf schmalem Band
  weist ein Dialog darauf hin, dass die Balken zum Scannen ggf. zu niedrig
  werden.

  Die Größe der Ziffern unter den Balken stellt die Schriftgrößen-Auswahl
  der Werkzeugleiste ein, wie bei einem Textfeld. Angeboten werden nur
  Größen, die auf dem Element auch Platz haben.

### New *(English)*

* **Barcodes** as a new button in the *Add* area: enter a number, pick a
  type, done. **Code 128** takes numbers and letters of any length, **EAN-13**
  covers retail articles. The number can be shown below the bars or left out.

  TuxLabel calculates the check digit itself; twelve digits are enough for
  EAN-13. With a barcode selected, the same button edits it. On narrow tape
  a dialog points out that the bars may be too short to scan.

  The size of the digits below the bars is set with the font-size box in the
  toolbar, just as for a text box. Only sizes that actually fit the element
  are offered.

## [1.6.3] — 2026-11-13

### Behoben

* **Nach dem Ausschalten des Kabelfähnchen-Modus blieb das Etikett zu lang.**
  Es behielt die Fähnchenlänge, und *Auto* half nicht. Jetzt springt die Länge
  auf die Auto-Länge des verbliebenen Inhalts zurück; bei manueller Länge
  bleibt sie stehen.
  Betroffen waren alle Versionen seit **1.0.0**.
  Beigetragen von boinappi.

### Fixed *(English)*

* **The label stayed too long after leaving cable-flag mode.** It kept the
  flag length, and *Auto* did not help. The length now drops back to the auto
  length of the remaining content; with a manual length it stays as it was.
  All versions back to **1.0.0** were affected.
  Contributed by boinappi.

## [1.6.2] — 2026-11-13

### Behoben

* **Im Kabelfähnchen-Modus mit Spiegelung kam kein Etikett.** War *Spiegeln*
  eingeschaltet, brach der Druck ohne Meldung ab.
  Betroffen waren alle Bandbreiten seit **1.2.1**.

  Ursache war ein Fehler aus dem Umbau des Druckbereichs in 1.2.1: Die
  Spiegelung rechnete noch mit einer Größe, die es seitdem nicht mehr gibt.
  Fähnchen *ohne* Spiegelung war nie betroffen, deshalb fiel es lange nicht
  auf.

* **Absturz des Renderns ohne Fehlermeldung.** Ging beim Aufbereiten des Bildes
  etwas schief, schloss sich der Druckdialog nicht und es erschien keine
  Fehlermeldung. Jetzt kommt ein Fehlerdialog mit dem Grund.

* **Zentrieren im Fähnchen-Modus** bezog sich auf das ganze Etikett, der Text
  landete in der Wickelzone. Jetzt wird auf dem linken Fähnchen zentriert.

### Fixed *(English)*

* **No label came out in cable-flag mode with mirroring.** With *Mirror*
  enabled, printing aborted without a message.
  All tape widths were affected, going back to **1.2.1**.

  The cause was a mistake from reworking the printable area in 1.2.1: the
  mirroring still referred to a measurement that no longer exists. Flag mode
  *without* mirroring was never affected, which is why this went unnoticed
  for so long.

* **Render crash without an error message.** If something went wrong while
  preparing the image, the print dialog simply stayed open and no error
  message appeared. An error dialog now gives the reason.

* **Centring in cable-flag mode** used the whole label, so the text ended up in
  the wrapping zone. It is now centred on the left flag.

## [1.6.1] — 2026-11-07

### Behoben

* **Der Bandverbrauch in der Fußzeile war zu niedrig.** Angezeigt wurde nur
  die Länge des Etiketts. Jeder Schnitt kostet zusätzlich rund 2,5 cm: Der
  Druckkopf sitzt diese Strecke vor der Schneide, und der Drucker schiebt sie
  vor jedem Etikett vor und schneidet sie als Schnipsel ab. Die Anzeige
  rechnet das jetzt mit, der Hinweistext zeigt die Aufteilung.

  Ein 65-mm-Etikett verbraucht damit rund 9,5 statt der bisher angezeigten
  7,0 cm — nachgemessen auf dem PT-P700 mit 12-mm-Band.

### Geändert

* **Ohne »Automatisch schneiden« wird jetzt auch der Bandvorschub
  abgeschaltet.** Der Treiber kennt beides getrennt; TuxLabel hat bisher nur
  das Schneiden gesetzt und den Vorschub auf dem Systemstandard gelassen.
  Nun werden beide Werte ausdrücklich gesendet, sodass das Ergebnis nicht
  mehr davon abhängt, was in den CUPS-Vorgaben des jeweiligen Rechners steht.

### Fixed *(English)*

* **The tape consumption in the status bar was too low.** It only showed the
  length of the label. Every cut costs about 2.5 cm on top: the print head
  sits that far before the cutter, so before each label the printer advances
  the tape by that distance and trims it off as a scrap. The figure now
  includes it, and the tooltip shows the breakdown.

  A 65 mm label therefore uses about 9.5 cm rather than the 7.0 cm shown
  before - measured on the PT-P700 with 12 mm tape.

### Changed *(English)*

* **With "Auto Cut" switched off, the tape feed is now switched off too.**
  The driver keeps the two apart; TuxLabel used to set only the cutting and
  leave the feed at the system default. Both values are now sent explicitly,
  so the result no longer depends on what the CUPS defaults on a given
  machine happen to say.

## [1.6.0] — 2026-11-06

### Geändert

* **Weniger Bandverschnitt.** Der Drucker braucht an beiden Enden etwas
  Vorlauf, sonst schneidet er den Inhalt an. Dieser Vorlauf ist von 10 auf
  5 mm verkleinert — ein 65-mm-Etikett verbraucht damit rund 70 statt 75 mm
  Band. Nachgemessen auf dem PT-P700 mit 12-mm-Band.

### Neu

* **Bandverbrauch in der Fußzeile.** Unten links steht jetzt dauerhaft, wie
  viel Band der Druck tatsächlich braucht — schon beim Entwerfen, nicht erst
  im Druckdialog. Dass etwas mehr herauskommt als das Etikett lang ist, liegt
  am Vorlauf; bisher sah das wie ein Fehler aus.

### Changed *(English)*

* **Less wasted tape.** The printer needs a short lead-in at both ends, or it
  clips the content. That lead-in is down from 10 mm to 5 mm, so a 65 mm label
  now uses about 70 mm of tape instead of 75 mm. Measured on the PT-P700 with
  12 mm tape.

### New *(English)*

* **Tape consumption in the status bar.** The bottom left now permanently
  shows how much tape the print will use — while designing, not just in the
  print dialog. The extra length comes from the lead-in; until now it looked
  like a fault.

## [1.5.0] — 2026-10-28

### Neu

* **Hinweis auf neue Versionen.** Auf Wunsch sieht TuxLabel beim Start nach,
  ob auf GitHub eine neuere Version vorliegt, und zeigt sie als anklickbaren
  Text in der Statusleiste — ein Klick öffnet die Release-Seite. Keine
  Popup-Fenster, und die Anzeige lässt sich für eine Version ausblenden.

  Gefragt wird einmal beim ersten Start. Lehnt man ab, baut TuxLabel wie
  bisher **überhaupt keine Netzwerkverbindung** auf. Umstellen lässt sich das
  jederzeit unter *Datei → Einstellungen*, und *Hilfe → Nach Updates suchen*
  prüft auf Zuruf.

  Nachgesehen wird höchstens einmal am Tag. Übertragen wird dabei nichts über
  dich, und TuxLabel aktualisiert sich nicht selbst — das `.deb` wird wie beim
  ersten Mal per Doppelklick installiert.

### Geändert

* Die **getesteten Druckermodelle** stehen jetzt in der README. Neben dem
  PT-P700 ist das PT-2430PC von einem Nutzer als einwandfrei funktionierend
  gemeldet.
* Die Installationsanleitung warnt davor, dass Verknüpfungen aus einer
  früheren Installation aus dem Quellcode die des `.deb`-Pakets verdecken —
  ein Update schien dadurch wirkungslos.

### New *(English)*

* **Notice for new versions.** If you want it, TuxLabel checks at startup
  whether a newer version is available on GitHub and shows it as clickable
  text in the status bar — one click opens the release page. No pop-up
  windows, and the notice can be hidden for a given version.

  You are asked once on first start. If you decline, TuxLabel makes **no
  network connection at all**, exactly as before. The setting can be changed
  at any time under *File → Settings*, and *Help → Check for updates* checks
  on demand.

  The check runs at most once a day. No data about you is transmitted, and
  TuxLabel does not update itself — the `.deb` is installed by double-clicking
  it, just like the first time.

### Changed *(English)*

* The **tested printer models** are now listed in the README. Besides the
  PT-P700, the PT-2430PC has been reported by a user as working flawlessly.
* The installation instructions now warn that shortcuts from an earlier
  install from source shadow those of the `.deb` package, which made an update
  look ineffective.

## [1.4.0] — 2026-10-14

### Neu

* **Sicherheitsrand einstellbar.** Die rosa getönten Streifen an Anfang und
  Ende des Etiketts halten Platz für die Schnitttoleranz frei. Unter
  *Datei → Einstellungen* lassen sie sich jetzt zwischen 0 und 10 mm
  einstellen — Vorgabe bleiben 2 mm, 0 schaltet sie ab.

  Der Rand bestimmt außerdem, wie weit die Auto-Länge über den Inhalt
  hinauswächst und worauf sich »horizontal zentrieren« bezieht. Die Änderung
  wirkt sofort auf dem Etikett.

* Die **Hilfe** erklärt jetzt, wozu der Sicherheitsrand da ist.

### New *(English)*

* **Configurable safety margin.** The pink strips at the start and end of the
  label keep space free for the cutting tolerance. Under *File → Settings*
  they can now be set between 0 and 10 mm — the default stays 2 mm, and 0
  switches them off.

  The margin also determines how far the automatic length grows beyond the
  content, and what "centre horizontally" refers to. A change takes effect on
  the label immediately.

* The **help** now explains what the safety margin is for.

## [1.3.0] — 2026-10-14

### Neu

* **Warnung vor dem Drucken, wenn Inhalt übersteht.** Ragt ein Textfeld oder
  Bild über den druckbaren Bereich hinaus — quer zum Band oder über das
  Etikettenende —, fragt TuxLabel vor dem Druck nach und nennt die
  betroffenen Elemente. Gedruckt wird nur auf Bestätigung.

  Bisher wurde überstehender Inhalt wortlos abgeschnitten. Auf einem langen
  Etikett mit vielen Feldern fällt das leicht erst auf dem fertigen Band auf.

### New *(English)*

* **Warning before printing when content overflows.** If a text box or image
  extends beyond the printable area — across the tape or past the end of the
  label — TuxLabel asks before printing and names the items concerned.
  Printing continues only on confirmation.

  Overflowing content used to be cut off silently, which on a long label with
  many fields is easy to miss until the tape comes out.

## [1.2.1] — 2026-10-14

### Behoben

* **Auf 24-mm-Band fehlte der untere Teil des Etiketts.** Inhalt im unteren
  Bereich wurde nicht gedruckt, obwohl der Editor ihn als innerhalb des
  druckbaren Bereichs anzeigte.

  Der Druckkopf des PT-P700 erreicht nicht die volle Bandbreite und sitzt
  außerdem nicht mittig. TuxLabel ging von einer größeren, mittigen Fläche
  aus und legte den Inhalt teils dorthin, wo der Drucker ihn nicht erreicht.

  Für 24-mm-Band sind jetzt 16,8 mm druckbar statt 17,5 mm, und der Bereich
  liegt an der richtigen Stelle. **Bestehende Etiketten** mit Inhalt am
  unteren Rand zeigen diesen nun außerhalb des druckbaren Bereichs — er muss
  einmal nach oben gerückt werden, danach druckt er vollständig. Für alle
  anderen Bandbreiten ändert sich nichts.

### Geändert

* Der **vertikale Versatz** im Druckdialog wird jetzt für jede Bandbreite
  getrennt gespeichert und lässt sich bis ±6 mm einstellen.

### Fixed *(English)*

* **On 24 mm tape the lower part of the label was missing.** Content near the
  bottom did not print, even though the editor showed it inside the printable
  area.

  The PT-P700's print head does not span the full tape width and is not
  centred on it. TuxLabel assumed a larger, centred area and placed content
  where the printer cannot reach.

  For 24 mm tape the printable height is now 16.8 mm instead of 17.5 mm, and
  it sits in the right place. **Existing labels** with content near the bottom
  now show it outside the printable area; move it up once and it prints in
  full. Nothing changes for the other tape widths.

### Changed *(English)*

* The **vertical offset** in the print dialog is now stored separately for
  each tape width and can be set up to ±6 mm.

## [1.2.0] — 2026-09-30

### Neu

* **Schatten je Textfeld**, ein Knopf in der Werkzeugleiste. Die Schrift
  bekommt einen grauen Schatten, der auch auf dem Band grau erscheint —
  die Buchstaben selbst bleiben scharf. Je größer die Schrift, desto
  deutlicher wirkt der Effekt.

  Der Schatten lässt sich mit allen Schriftrichtungen kombinieren und wird
  in der `.ptle`-Datei gespeichert. Ältere Dateien laden unverändert ohne
  Schatten.

### Geändert

* **Format übertragen** überträgt jetzt auch Schriftrichtung und Schatten.
  Bisher blieben sie beim Zielfeld unverändert stehen.

### New *(English)*

* **Per-text-box shadow**, one button in the toolbar. The text gets a grey
  shadow that also comes out grey on the tape, while the letters themselves
  stay crisp. The larger the font, the clearer the effect.

  The shadow combines with every writing direction and is stored in the
  `.ptle` file. Older files load unchanged, without a shadow.

### Changed *(English)*

* **Format painter** now carries the writing direction and the shadow as
  well. Previously both were left untouched on the target box.

## [1.1.0] — 2026-09-14

### Neu

* **Schriftrichtung je Textfeld.** Für Bänder, die hochkant aufgeklebt werden
  — Kabel, Ordnerrücken, Schalterleisten — gibt es jetzt drei neue
  Einstellungen in der Werkzeugleiste:
  * **Waagerecht** — unverändert
  * **Vertikal** — die Zeichen stehen einzeln aufrecht untereinander.
    Die Kette wächst entlang der Bandlänge, die Textlänge ist also unbegrenzt.
  * **Gekippt** — der ganze Textblock kippt um 90°. Die Zeile läuft quer
    über das Band und muss daher kürzer als dessen druckbare Höhe sein;
    sinnvoll für kurze Texte auf breitem Band.

  Die Einstellung wird in der `.ptle`-Datei gespeichert. Ältere Dateien
  laden unverändert als waagerechter Text.

### New *(English)*

* **Per-text-box writing direction.** For tapes applied vertically — cables,
  folder spines, switch panels — there are now three new settings in the
  toolbar:
  * **Horizontal** — unchanged
  * **Vertical** — the characters sit one below the other, each upright.
    The chain grows along the tape, so the text length is unlimited.
  * **Tilted** — the whole text block is tilted by 90°. The line then runs
    across the tape and must be shorter than its printable height; useful
    for short text on wide tape.

  The setting is stored in the `.ptle` file. Older files load unchanged as
  horizontal text.

## [1.0.1] — 2026-09-06

### Behoben

* **Bandbreite 18 mm war nicht auswählbar.** Die Breite war intern bereits
  vollständig hinterlegt — druckbare Höhe (13,0 mm) und PPD-Name (`tz-18`)
  waren vorhanden —, fehlte aber in der Auswahlliste der Werkzeugleiste.
  TZe-Bänder mit 18 mm ließen sich dadurch nicht bedrucken.

### Fixed *(English)*

* **The 18 mm tape width could not be selected.** Everything else was already
  in place — the printable height (13.0 mm) and the PPD name (`tz-18`) — but
  the width was missing from the toolbar's list, so 18 mm TZe tapes could not
  be printed.

## [1.0.0] — 2026-07-29

Erste öffentliche Veröffentlichung.

### Enthalten

* **Editor:** Textfelder mit freier Schriftart, -größe und -stil, vier
  Ausrichtungen, Inline-Bearbeitung per Doppelklick; Bilder aus Datei oder
  Zwischenablage; Verschieben per Maus und Pfeiltasten (1 mm bzw. 0,1 mm mit
  `Strg`), Größenänderung über Anfasser; Format übertragen; vertikales und
  horizontales Zentrieren; Rückgängig bis zu 50 Schritte; Einfügen von Datum
  und Uhrzeit.
* **Band und Etikett:** Bandbreiten 3,5 / 6 / 9 / 12 / 24 mm mit Brothers
  druckbaren Höhen, Lineal in Zentimetern, Zoom über `Strg`+Mausrad, feste
  oder automatisch mitwachsende Etikettenlänge.
* **Kabelfähnchen-Modus:** Aufteilung in linkes Fähnchen, Mittelbalken und
  rechtes Fähnchen; Breite des Mittelbalkens aus dem Kabelumfang
  (π × Durchmesser) berechnet, manuell übersteuerbar; optionales Spiegeln der
  linken auf die rechte Hälfte und druckbare Falzlinie.
* **Drucken:** Rendern mit 180 dpi und Übergabe an CUPS über `lp`, Linien- und
  Dithering-Modus, Abgleich der eingestellten mit der am Drucker
  voreingestellten Bandbreite.
* **Dateien:** Format `.ptle` (JSON, Koordinaten in Millimetern, Dateiversion
  1), Verlauf der zuletzt geöffneten Dateien, Warnung bei ungespeicherten
  Änderungen.
* **Oberfläche:** helles und dunkles Design, zur Laufzeit gezeichnete Symbole
  (keine Bilddateien nötig), speicherbare Voreinstellungen mit Rücksetzen auf
  Werkszustand, Hilfe- und Tastenkürzel-Dialog.
* **Sprachen:** Deutsch fest eingebaut; Englisch, Spanisch und Französisch als
  JSON-Dateien; eigene Übersetzungen aus `lang/` oder
  `~/.config/TuxLabel/lang/`; Vorschlag der Systemsprache beim ersten Start.
* **Installation:** `.deb`-Paket für Ubuntu, Linux Mint und Debian;
  `install_shortcut.py` legt bei der Installation aus dem Quellcode
  Anwendungsmenü-Eintrag und Desktop-Verknüpfung an.

### Included *(English)*

* **Editor:** Text boxes with any font, size and style, four alignments,
  inline editing by double-click; images from file or clipboard; moving with
  the mouse and arrow keys (1 mm, or 0.1 mm with `Ctrl`), resizing via
  handles; format painter; vertical and horizontal centring; undo up to 50
  steps; inserting date and time.
* **Tape and label:** Tape widths 3.5 / 6 / 9 / 12 / 24 mm using Brother's
  printable heights, ruler in centimetres, zoom with `Ctrl`+mouse wheel,
  fixed or automatically growing label length.
* **Cable-flag mode:** Splits the tape into a left flag, a centre bar and a
  right flag; the centre bar width is derived from the cable circumference
  (π × diameter) and can be overridden manually; optional mirroring of the
  left half onto the right, plus a printable fold line.
* **Printing:** Rendering at 180 dpi and handover to CUPS via `lp`, line and
  dithering modes, and a check of the configured tape width against the one
  preset on the printer.
* **Files:** `.ptle` format (JSON, coordinates in millimetres, file version
  1), recent-files list, warning about unsaved changes.
* **Interface:** Light and dark theme, icons drawn at runtime (no image files
  required), storable defaults with a reset to factory settings, help and
  keyboard-shortcut dialogs.
* **Languages:** German built in; English, Spanish and French as JSON files;
  custom translations loaded from `lang/` or `~/.config/TuxLabel/lang/`;
  system-language suggestion on first start.
* **Installation:** `.deb` package for Ubuntu, Linux Mint and Debian;
  `install_shortcut.py` adds an application-menu entry and a desktop shortcut
  when installing from source.
