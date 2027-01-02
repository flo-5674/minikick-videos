# Minikick – Regelbuch für die wöchentlichen Läufe

Dieses Dokument ist die einzige Gedächtnisquelle für automatische Läufe. Florian (Kanalinhaber, schreibt Deutsch)
hat am 17.12.2026 erlaubt, dass Claude den Kanal **ohne Einzelfreigabe** führt – **immer nur eine Woche im Voraus**,
nach Auswertung der Vorwoche. Diese Regeln gelten strikt.

## 1. Kanal
- YouTube **Minikick**, Handle **@MinikickStories**, Kanal-ID UCOzteKV_TMuJBZQq8o0MC1w. Titel/Texte **Englisch**.
- Zielgruppe Kinder 5–9 (Formate gern auch für 3–9 verständlich).
- Figuren: **Maple** (Fuchs, `fox`), **Hoot** (Eule, `owl`), **Pip** (Chamäleon, `chameleon`), **Fips** (Frosch, `frog`),
  der kleine Stern (`star`). Weitere Tiere: cow, duck, sheep, pig, chick, dog (animals.py / animals2.py).

## 2. Unverrückbare Regeln
1. **Keine Sprache, kein Text zum Lesen**, keine KI-Stimmen. Nur Musik, Geräusche, Symbole (?, !, Herzen, Zahlen).
2. **„KI-generiert“** unten rechts, ohne Hintergrund (passiert automatisch in `render_safe` / `render_wide`).
3. **Shorts-sicheres Layout**: immer `make_safe_bg` + `render_safe` (nichts in YouTube-UI-Zonen). Sonderformate
   (Maschine) haben eigenen Renderer mit `ki_label_safe`.
4. Metricool youtubeData: `madeForKids: true`, `isAiGeneratedContent: false`, `privacy: public`, `type: short`
   (Zusammenschnitt `type: video`). Kategorie FILM_ANIMATION, Lern-Formate EDUCATION.
5. **Höchstens 2 Shorts pro Tag.** Zeiten krumm/variiert: **ca. 10 Uhr (9:50–10:20)** und **ca. 15 Uhr (14:45–15:15)**.
   Nie zwei Mal dieselbe Minute in einer Woche.
6. **Tageszeit passend**: um 10 und 15 Uhr nur Videos, die **tagsüber** spielen (KIND day/snow/rain).
   Nacht-/Dämmerungsvideos nur **Sonntagabend ca. 18:15–18:45** (Dämmerung bevorzugt, `--dusk`).
7. **Samstag 9:00** langer 16:9-Wochenzusammenschnitt (`type: video`) der Geschichten/Rätsel der Woche
   (keine Zählvideos, keine Maschine, kein Teich-Format). Werkzeug: `compile_week2.py`.
8. **Jede Folge eine eigene Geschichte** – keine 1:1-Kopien. Varianten = andere Tiere/Farben/Orte/Jahreszeit/Pointe.
9. **Nichts löschen**, keine bereits veröffentlichten Videos anfassen, Kanal-Einstellungen nicht ändern.
   Keine Higgsfield-Generierung. Keine fremde Musik – nur eigene Melodien oder traditionelle, gemeinfreie Lieder.
10. Nur **eine Woche** einplanen (Montag bis Sonntag der laufenden Woche). Nie mehrere Wochen auf Vorrat.

## 3. Formate und Werkzeuge (engine/)
| Format | Skript | Neue Folge machen |
|---|---|---|
| Wer ist im Busch? | `bush_gen.py <key>` | Eintrag in `EPISODES` (kind, r1, r2, tiny, melody, finale, out). Tiere in `CAST`/`TINY`, neue Tiere in animals2.py |
| Wo ist Pip? | `pip01_hide.py`, `pip02_winter.py` | Kopie anpassen: `ROUNDS` (Farbe + Versteck), KIND, Melodie, Ausgabepfad |
| Fips (Teich) | `frog01_fly.py` | neue Geschichte am Teich (eigener Hintergrund, siehe `__main__`) |
| Die Maschine | `perfect_machine.py`, `machine02_xmas.py` | Kettenreaktion; Ziel/Belohnung, Melodie (12 Dominos), Deko variieren |
| Maple & Hoot Geschichten | `ep01…ep09_*.py` | 25–32 s, Hook in den ersten 2 s, Problem → Wendung → Pointe → Herzen |
| Zählen mit Maple | `count_series.py <n> --safe [--dusk]` | Folgen 1–6 vorhanden; neue Objekte in `EPISODES` ergänzen |

Struktur jedes Shorts (Florians Notizen): **Hook in den ersten Sekunden → Steigerung → Höhepunkt mit Witz → Loop**,
Dreieck aus Schnitt/Witz/Musik rund ums Storytelling. Länge 17–30 s.

## 4. Umgebung einrichten (frischer Lauf)
```bash
git clone https://github.com/flo-5674/minikick-videos.git /home/claude/minikick-videos
mkdir -p /home/claude/shorts/out/week /root/.fonts
ln -sfn /home/claude/minikick-videos/engine /home/claude/shorts/engine
cp /home/claude/minikick-videos/fonts/*.ttf /root/.fonts/ && fc-cache -f
pip install --break-system-packages cairocffi numpy pillow   # ffmpeg muss vorhanden sein
```
Skripte erwarten `/home/claude/shorts/engine` und schreiben nach `/home/claude/shorts/out/...`.

## 5. Qualitätsprüfung vor dem Einplanen (Pflicht)
1. Standbilder ansehen (`--still`, `still_safe(..., ui=True)` zeigt die YouTube-Zonen): nichts verdeckt, Figuren nicht
   abgeschnitten/überlappend, keine schwebenden Teile, Blickrichtungen stimmen, Tiere laufen vorwärts.
2. Mindestens 4 Frames aus dem fertigen MP4 (`ffmpeg -ss T -i f.mp4 -frames:v 1`) ansehen.
3. Ton: `ffmpeg -af volumedetect` → mean ca. −18…−21 dB, max ≤ −0,3 dB.
4. Dauer 17–32 s (Shorts), Format 1080×1920.
5. Lieber eine Folge weniger als eine schlechte.

## 6. Hosting und Einplanen
- MP4 nach `videos/<KW>/Name.mp4` committen (git user „Minikick“), `git -c push.negotiate=true push origin main`.
- URL: `https://raw.githubusercontent.com/flo-5674/minikick-videos/main/videos/<KW>/Name.mp4` (vorher mit curl auf 200 prüfen).
- Metricool: blogId **8905980**, Zeitzone **Europe/Berlin**, `providers: [{"network":"youtube"}]`, autoPublish true.
  Zählvideos: `videoCoverMilliseconds: 1800`. Titel enden auf ` #shorts`. Text: 1–2 Sätze + 5–6 Hashtags.
- Nach `updateScheduledPost` ändert sich die id, die uuid bleibt.
- Geparkte Entwürfe (draft:true) gibt es evtl. noch – nicht löschen.

## 6b. Thumbnail + Beitrag zum Wochenzusammenschnitt (Florian lädt selbst hoch)
- Jede Woche für den Samstags-Zusammenschnitt: **Thumbnail 1280×720 PNG** und **Beitragsbild 1080×1080 PNG** im
  bewegten Stil (Figuren springen/fliegen, Bewegungslinien, Strahlenkranz, leicht gekippter Horizont, Konfetti/Funkeln,
  kein Text; Beitragsbild zusätzlich runder oranger Play-Button – KEIN YouTube-Logo nachbauen).
  Vorlage: `engine/thumb_template.py` (Funktion `scene(W, H, out, play)`; Motive auf die Geschichten der Woche anpassen).
  Auch in klein (320×180) prüfen: Figuren erkennbar, nichts abgeschnitten.
- Dazu `Beitrag_Text.txt` (Englisch, 3–5 Zeilen, Emojis, Hinweis auf das Video, 3–4 Hashtags).
- Ablage: `thumbnails/<KW>/Thumbnail_Rueckblick_N.png`, `Beitrag_Rueckblick_N.png`, `Beitrag_Text.txt`, pushen.
- In der Zusammenfassung an Florian immer einen Block **„Für dich zum Hochladen am Samstag (nach 9 Uhr)“** mit den drei
  raw-Links (https://raw.githubusercontent.com/flo-5674/minikick-videos/main/thumbnails/<KW>/...) und den Schritten:
  Thumbnail in YouTube Studio beim Video hochladen; Beitrag über + → Beitrag, Bild + Text, Video verknüpfen.

## 7. Wöchentliche Auswertung (montags, vor dem Planen)
1. Metricool-Analytics für YouTube der letzten 7–14 Tage holen (Aufrufe, Wiedergabezeit/Ø-Wiedergabedauer,
   Abos, Likes pro Video). Erst `getAnalyticsAvailableMetrics`, dann `getAnalyticsDataByMetrics`.
2. Nach Format gruppieren (Busch, Pip, Fips, Maschine, Geschichte, Zählen, Zusammenschnitt) und vergleichen.
3. Entscheidung: Formate mit überdurchschnittlichen Aufrufen/Wiedergabedauer bekommen mehr Plätze, schwache weniger
   (aber jedes Format min. 1× pro 2 Wochen testen, solange Daten dünn sind). Neue Ideen max. 1–2 pro Woche testen.
4. Ergebnis + Begründung in `WEEKLY_LOG.md` anhängen (Datum, Zahlen, Entscheidung, eingeplante Liste).
5. Zum Schluss Florian eine kurze **deutsche** Zusammenfassung schicken (was lief gut/schlecht, was eingeplant ist).

## 8. Jahreszeit
Dezember/Januar: Winter-Optik (KIND "snow", Maple mit Schal) ist gern gesehen. Weihnachten vorbei → ab 27.12. keine
Weihnachtsdeko mehr, Winter/Schnee ist ok. Silvester ohne Feuerwerkslärm (Kinder/Tiere).

## 9. Qualität stetig verbessern (vereinbart 19.12.2026, kein Bezahl-Tool)
Kein OpenArt/keine KI-Video-Generatoren – unser eigener Zeichenstil ist die Marke. Stattdessen pro Wochenlauf
mindestens EINE kleine Verbesserung an Engine oder Formaten einbauen und im WEEKLY_LOG notieren, z. B.:
- lebendigere Animation (Squash & Stretch beim Springen/Landen, mehr Mimik, Blinzeln, Ohren-/Schwanz-Nachschwingen)
- neue Orte/Hintergründe (Wald, Strand, Zuhause/Zimmer, Bauernhof) statt nur Wiese/Schnee
- besserer Sound (mehr Geräusche, abwechslungsreichere eigene Melodien)
Bezahltes Thumbnail-Tool erst nach der Testphase erwägen, und nur wenn die Zahlen hohe Impressionen, aber niedrige Klickrate zeigen.

## 10. Finanzen-Tabelle (seit 19.12.2026)
- Claude Sheet „Minikick Einnahmen und Ausgaben“: https://claude.ai/artifact/RB8YetTbJghbv51TM72X9Y
  (über den Claude-Docs-Connector: erst guide topic.sheets, dann read/update; Blatt „Finanzen“, Tabelle ab Zeile 7,
  Kennzahlen B1:B4 rechnen sich selbst).
- Jede neue Ausgabe oder Einnahme, von der ein Lauf erfährt (z. B. zusätzliche OpenArt-Credits, neues Abo, erste
  YouTube-Einnahmen laut Florian), als neue Zeile unten anhängen: Datum, Art, Kategorie, Beschreibung, Betrag, Status.
  Bestehende Zeilen nie ändern oder löschen, außer Florian bittet darum. Geplante Zahlungen auf „bezahlt“ setzen,
  wenn sie erfolgt sind.
- OpenArt Plus: 298,30 € am 19.12.2026 bezahlt (1. Jahr), Verlängerung 19.12.2027 zu ca. 397,73 € (geplant).

## 11. KI-Clips mit OpenArt (Plus-Abo seit 19.12.2026, 12.000 Credits/Monat)
- Projekt „Personal Project“ (id tJ7fUcQ878nwhbyIqOiJ). Feste 3D-Figuren-Vorlagen (freigegeben von Florian 19.12.),
  in visualReferences als {type:"character", id:<handle>}, im Prompt mit @Name:
  @Maple character:l0G6v9T-A7G_O6sIp_i3 · @Hoot character:gw6-3ShoXKnGg76WitMw · @Fips character:vnENf9YKqsNU_PGS9UFq ·
  @Pip Bluete character:NQjn0myMlhvqWD0Hhz-A (türkis, gelbe Punkte, orange Blüte = Pips Grundform) ·
  @Pip Sonne character:Nes4HdMoq5dBvjUI2Qg8 (orange-gelb gestreift, Blatt-Hut) ·
  @Pip Lila character:e3fq4E-ES_52fSNmI8NI (lila, rosa Bauch, gelbes Halstuch).
  Pip ist ein Gestaltwandler und kann zwischen den drei Formen wechseln. Pip ist NIE grün (zu nah an einer bekannten Filmfigur).
- PFLICHT-CHECK jedes KI-Clips: Ähnelt eine Figur einer bekannten Film-/Serienfigur (z. B. grünes Chamäleon mit
  Riesenaugen)? → Clip verwerfen, nicht veröffentlichen.
- Nachbearbeitung: `python3 engine/ki_finish.py roh.mp4 fertig.mp4` (1080×1920, KI-Label, Ton normalisiert).
- SEIT 19.12.2026 (Florians Entscheidung): ALLE Shorts werden mit OpenArt erstellt, keine gezeichneten 2D-Shorts mehr.
  Nur der Samstags-Zusammenschnitt (16:9, lang) wird weiter SELBST aus den fertigen Clips der Woche gebaut (0 Credits):
  `python3 engine/compile_ki.py out.mp4 clip1.mp4 clip2.mp4 ...` (9:16-Clips mittig auf unscharfem 16:9-Hintergrund).
- Standard pro Short: Vivix W1 element2video, 15 s, 9:16, 720p. Pro Woche 1 Highlight mit Seedance 2.5 element2video
  720p 12 s (~1.560 Credits). Credits bis zum monatlichen Auffüllen (19.) möglichst aufbrauchen, aber nie ins Minus planen.
- OpenArt Plus startet max. 4 Videos gleichzeitig → in Runden zu 4 abschicken, warten, nächste Runde.
- Zähl-Shorts: Prompt mit genau 5 Dingen, die nacheinander erscheinen; danach Frames prüfen und große Zahlen 1–5
  (Fredoka, weiß mit Kontur, oben mittig im sicheren Bereich) mit `engine/count_overlay.py` genau beim Erscheinen einblenden.
  Klappt das Zählen im Clip nicht sauber, als normale Geschichte ohne Zahlen veröffentlichen.
- Ton prüfen: Klingt ein Geräusch unnatürlich (z. B. Niesen), mit text-to-sfx/text-to-music (wenige Credits) neu mischen.
- Upload-Plan: eigene Tabelle „Minikick Upload-Plan“ (Claude Sheets, Artifact 8dca07cb-3759-4512-b4ec-fa692ebc7508, Workbook-Node 224c92f7-a27b, getrennt von den Finanzen!) bei jeder Planung
  aktualisieren (Datum, Uhrzeit, Titel, Inhalt, Figuren, Werkzeug, Credits, Status).
- Stil: „stylized 3D animated feature-film look, cute family-friendly“, KEINE Studio-/Markennamen (nicht „Pixar“,
  „Disney“ …), keine fremden Figuren, keine Sprache, kein Text im Bild, eigene/generische Musik.
- Ergebnis von cdn.openart.ai herunterladen, mit ffmpeg „KI-generiert“-Label unten rechts einbrennen (wie ki_label_safe:
  weiß, dunkle Kontur, ~24 px, rechts unten bei x≈1048-Textbreite, y≈1902 auf 1080×1920), Ton normalisieren
  (loudnorm I=-16), nach GitHub pushen und wie alle Shorts einplanen (madeForKids true). Clip vorher in Frames prüfen:
  Figuren erkennbar? nichts Gruseliges/Verzerrtes? Sonst verwerfen.
- Neue Credit-Käufe in die Finanztabelle (Abschnitt 10).

## 12. Texte (Titel, Beschreibungen, Beiträge) – seit 20.12.2026
- Inhaltlich absolut jugendfrei und familienfreundlich (FSK 0 / PG): keine Gewalt, keine Schimpfwörter, keine nicht jugendfreien Themen.
- Zielgruppe der TEXTE sind ausdrücklich Erwachsene (vor allem junge Frauen/Mütter): professioneller, erwachsener,
  natürlicher Ton auf Augenhöhe. NICHT kindlich, verniedlichend oder belehrend. Kein "for kids", kein "Can YOU…?!",
  keine Großbuchstaben-Ausrufe, sparsam mit Emojis (max. 1 im Text, keine im Titel).
- Titelformat: "<Szene> | <Art> #shorts", z. B. "Where Is Pip? | Hide-and-Seek Animation #shorts".
- Beschreibung: 1–2 sachliche Sätze, was passiert + "wordless"; dazu 4–5 Hashtags wie #animation #wordless #cozy.
- WICHTIG: madeForKids bleibt TRUE. Die Videos selbst (Zeichentrick-Tiere, Zählen, Einschlafen) sind nach
  YouTube/FTC-Kriterien kindgerichtet; eine andere Text-Zielgruppe ändert das nicht. Nur auf Florians ausdrückliche,
  bewusste Entscheidung für ein neues Erwachsenen-Konzept (andere Inhalte) ändern.

## 13. Qualitätscheck vor dem Einplanen (seit 20.12.2026)
- 15 Frames je Clip ansehen (ffmpeg fps=15/Dauer, tile=8x2): KI-Fehler, doppelte Figuren, unschöne Enden (Rücken zur Kamera) → Ende kürzen.
- Lange ruhige Anfänge (>4 s ohne Handlung) mit setpts/atempo 1,5–1,6× beschleunigen statt abschneiden (Geräusche bleiben).
- Zählzahlen dürfen nichts Wichtiges verdecken (count_overlay --end setzen).
- Lautheit messen (ebur128): Ziel −16…−14 LUFS; leiser als −16,5 → loudnorm I=-15 nachziehen.
- Sprache prüfen: `HF_HUB_DISABLE_XET=1` + faster-whisper "base" (Audio per ffmpeg als f32 16 kHz übergeben); echte Wörter → Clip neu oder Ton neu mischen.

## 14. ZÄHLVIDEOS – harte Regel (seit 21.12.2026, nach Fehler bei den Äpfeln)
- Jede eingeblendete Zahl MUSS exakt der Anzahl der Dinge entsprechen, die in dem Moment sichtbar fertig daliegen
  (im Korb, gestapelt …). Nicht nach dem "Fallen"/"Ankommen" schätzen, sondern zählen.
- Zählen NUR auf GROSSEN Ausschnitten (Turm/Korb-Bereich herausschneiden, ≥140 px breit je Bild, 4 Bilder/s) – auf kleinen Vorschaubildern habe ich mich am 21.12. verzählt (4 statt 5). Endzustand zusätzlich in voller Auflösung zählen. Karotte/Deko zählt nicht mit.
- Vorgehen: Timeline mit 0,5-s-Frames samt Zeitstempel bauen (ffmpeg drawtext pts), für JEDES Bild die Anzahl
  notieren, Zahl k erst ab dem ersten Frame mit genau k Dingen zeigen. Danach Kontrollbilder kurz nach jedem
  Zahlenwechsel UND kurz vor dem nächsten ansehen – Zahl und Anzahl müssen bei allen übereinstimmen.
- Während eine Zahl steht, darf KEIN weiteres Ding gesetzt/abgelegt werden – auch keine KI-Wiederholung derselben Bewegung (dann NEU generieren – 3 Varianten parallel mit videoCount 3 – und die sauberste nehmen; Schnitte nur als Notlösung, das Video muss flüssig laufen).
- Zahlen dürfen die gezählten Dinge nicht verdecken (count_overlay --x 0.2 oder 0.8 wählen).
- Wenn das KI-Video nicht sauber genau 1,2,3,4,5 zeigt (z. B. Korb springt von 1 auf 3): KEINE Zahlen, als
  Geschichte veröffentlichen oder neu generieren. Lieber kein Zählvideo als ein falsches.
- Beim ERSETZEN einer Datei gleichen Namens liefert raw.githubusercontent.com (main) bis zu ~5 Min die alte Version → für Metricool immer die Commit-URL nehmen: https://raw.githubusercontent.com/flo-5674/minikick-videos/<commit-hash>/<pfad> und vorher per cmp prüfen.

## 15. Was die KI (Vivix/Seedance) schlecht kann – vermeiden (seit 21.12.2026)
- Mehrere GLEICHE Gegenstände (Kekse auf Blech, Geschenke in Reihe, Äpfel im Korb): Anzahl springt, Dinge tauchen
  aus dem Nichts auf oder wechseln die Farbe. → Geschichten mit EINEM Hauptgegenstand bauen (ein Keks, ein Geschenk, ein Ball).
- Zähl-Videos nur mit strenger Prüfung (Abschnitt 14) und immer 3–4 Varianten generieren.
- Gleiche Figuren doppelt (zwei Enten): im Prompt "only ONE …, it never duplicates" schreiben und prüfen.
- Kamerawechsel innerhalb eines Clips verändern oft Mengen/Positionen → "ONE continuous shot, locked-off static camera" verwenden.
- Prüfen IMMER mit 3 Bildern/s in großer Ansicht (≥200 px breit), Problemstellen mit 6–8 Bildern/s.
- Videos vor dem Einplanen Florian zur Kontrolle schicken (sein Wunsch vom 21.12.).

## 16. Richtungswechsel zu Erwachsenen-Content (beschlossen 21.12.2026)
- Bis einschließlich So 27.12.2026 laufen die bisherigen Kinder-Stil-Shorts wie geplant, madeForKids bleibt TRUE.
- Ab 28.12.2026: Shorts deutlich erwachsener (familienfreundlich/FSK 0, aber Humor/Themen für junge Frauen & Mütter).
  Nur bei diesen neuen, wirklich erwachsenen Shorts madeForKids = false.
- Vor dem 27.12. 20:43: 3–4 Konzepte mit Florian abstimmen und die KW53-Planung (trig_017bqiKiwnbyLxPwJJTR8ez8) umstellen.

## 17. Florians 7 Regeln für die neue Richtung (21.12.2026, handschriftlich)
1. Sei besonders oder du wirst ignoriert → eine Persönlichkeit erschaffen.
2. Videos für den TV kreieren → schlechte Qualität ist dort schwerer zu verstecken (Qualität hoch halten).
3. Lange Formate (wenn möglich).
4. Kopiere nicht deine Nische.
5. Baue keinen Faceless Channel, baue eine Show → Leute müssen zurückkommen wollen (z. B. EP1 / EP2 / EP3).
6. Gehe global.
7. YouTube erkennt zu viele Uploads (Upload-Menge kritisch prüfen).
- (22.12.) Kettenreaktionen/Kugelbahnen meiden: KI hält Physik nicht durch (Kugel springt aus dem Bild und taucht wieder auf, Dominosteine erscheinen aus dem Nichts, Kugel rollt durch Objekte). Bei jedem Video gezielt prüfen: Erscheint/verschwindet ein Objekt? Geht etwas durch ein anderes hindurch?

## 18. TikTok @softlyanimated – Satisfying-Clips (ab 22.12.2026, Probe)
- Konzept: ruhige Satisfying/ASMR-Clips in Pastell (rosa, lavendel, mint, creme), 9:16, 10 s, eine durchgehende Einstellung, KI-Label unten rechts, isAigc=true.
- Modell: Vivix W1 text2video, 10 s 720p = 50 Credits.
- Funktioniert gut: Flüssigkeiten & Cremes (Frosting-Spirale, Paint Pour). Durchgefallen: Kinetic-Sand schneiden (Würfel wächst nach), Seife hobeln (Locken vermehren/verformen sich).
- Plan: 1 Clip/Tag ~19:00 (TikTok-Abendzeit), Tabelle Upload-Plan → Blatt "TikTok".
- (23.12.) TikTok-Rhythmus laut Florian: 2 TikToks/Tag, ~09:00 und ~15:00 (leicht variieren), jedes Video eigene Caption. Upload-Plan: EIN Blatt "Upload-Plan" – YouTube oben (Zeilen 1–10), Zeile 11 leer, TikTok darunter (ab Zeile 12, eigene Kopfzeile), jeweils Spalten A–J.
- (23.12.) Erzeugte Geräusche (text-to-sfx) für Latte Art/Tinte gefielen Florian nicht → stattdessen ruhige Lo-Fi-Musik (tiktok/music/Softly_Musik_1.wav, 60 s, 80 Cr., wiederverwendbar für weitere Clips in verschiedenen Ausschnitten).

## 19. Stand 23.12.2026 (Florian)
- YouTube-Kanal umbenannt in **softlyanimated** (TikTok ebenfalls @softlyanimated). Auf YouTube bleiben die Figuren Maple, Hoot, Fips, Pip.
- ALLE automatischen Wochenplanungen sind beendet (KW53 + KW1 deaktiviert). Ab jetzt wird jede Woche gemeinsam mit Florian geplant – nichts mehr eigenständig erstellen/einplanen.
- Neujahr 28.12.–01.01.: 1 YouTube-Beitrag pro Tag; Ausnahme Silvester 31.12. ~18:30 sanftes Feuerwerk erlaubt. Noch NICHTS erstellen – Florian entscheidet erst, ob Shorts oder längere Videos.
- (23.12.) NEUE REGEL Florian: Alle Shorts sollen für ALLE Altersgruppen (Kinder, Jugendliche, Erwachsene) gleichermaßen spannend und unterhaltsam sein – mit Gag/Überraschung/Pointe, hochwertiger Kinolook; nicht nur 'süß'. Gilt ab sofort für alle zukünftigen Shorts.

## 20. Credit-Sparregeln (23.12.2026, Florian: "besser haushalten")
- Immer nur EINE Variante pro Video erzeugen; zweite nur, wenn die erste bei der Prüfung durchfällt.
- Keine parallelen Alternativ-Versionen "zum Vergleichen" ohne Florians Ja.
- Vor jeder Erstellung Kosten nennen; nichts auf Vorrat erstellen.
- Kürzere Clips: TikTok 10 s (50 Cr.), YouTube 10–12 s statt 15 s.
- Ton: vorhandene Musik (tiktok/music/Softly_Musik_1.wav) wiederverwenden statt neue Sounds zu generieren.
- Wochenbudget bis Aufladung 19.01.2027: ca. 550 Credits/Woche (Stand 23.12.: 2.236 Cr.).
- (23.12.) Text-Overlays sind für die Neujahrs-Serie erlaubt (Florian), Englisch, gesetzt mit engine/text_overlay.py (nie von der KI ins Bild generieren lassen).
- (26.12.) YouTube-Kanal soll 'Maple's Little World' heißen (Florian schrieb 'Mapels little World' – Schreibweise bestätigen). TikTok bleibt softlyanimated. Künftige YouTube-Tags: mapleslittleworld statt softlyanimated. Maple soll in (fast) jedem YouTube-Video vorkommen.
- (27.12.) Geplante Aufgabe 'Upload-Plan täglich aufräumen' (trig_01KkjYfm2nXVjFW3VLBT3VJ4), täglich 20:47 Berlin: löscht veröffentlichte Zeilen (Abgleich Datum+Uhrzeit+Netzwerk mit Metricool PUBLISHED).
- (28.12.) NEUE REGEL Florian: Neue YouTube-Uploads NICHT mehr als 'Für Kinder' markieren (madeForKids=false). Florian entscheidet und setzt die Zielgruppe selbst in YouTube Studio. Inhalte bleiben für alle Altersgruppen.
- (28.12.) ÄNDERUNG madeForKids: Florian will keine Kinder-Markierung mehr. Ab sofort madeForKids=false für alle neuen YouTube-Videos – Voraussetzung: Inhalte bleiben auf Jugendliche/Erwachsene ausgerichtet (All-Ages-Themen, erwachsene Texte, Alltags-/Lebensthemen), keine reinen Kleinkind-Formate (Zählen 1–5, Tierlaute raten). Umgestellt: Part 2/3 (30.12.), Feuerwerk (31.12.), Part 3/3 (01.01.). Damit sind Kommentare bei neuen Videos möglich.
- (28.12.) Mini-Storys (Serien) laufen ab jetzt AUCH auf TikTok (gleiche Datei, 0 Credits, ~gleiche Uhrzeit wie YouTube + 3 Min.). Between the Years 1–3 auf TikTok eingeplant (29.12. 10:04, 30.12. 10:16, 01.01. 11:07).
- (28.12.) TikTok @softlyanimated zeigt ab jetzt die gleichen Mini-Storys wie YouTube (jeweils ein paar Minuten später), keine Satisfying-Clips mehr.

## Upload-Plan Layout (ab 28.12.)
EINE Tabelle A1:J: Datum | Uhrzeit YouTube | Uhrzeit TikTok | Plattform (Dropdown: YouTube + TikTok lila / nur YouTube rot / nur TikTok blau) | Format | Titel | Inhalt · Figuren | Credits | Status | Notiz. TikTok-Zeit = YT + 3 Min. Wochenzusammenschnitte = nur YouTube. Credit-Box L1:M2. Aufraeum-Task angepasst.

## Samstags-Zusammenschnitt (ab 28.12.)
Nur die Mini-Story der Woche (keine Fueller, keine Zaehl-/Weihnachtsclips), aus den fertigen Clips: NOLABEL=1 python3 engine/compile_ki.py out.mp4 clip1 clip2 ... Auf YouTube (type video, 9:00) UND TikTok (9:03).

## §21 Weiterentwicklung (Florian 30.12.)
Jedes neue Projekt bringt mindestens EINE kleine Verbesserung/Experiment (Schnitt, Effekte, Trends, Hook, Sound, Text). Vorher kurz ankuendigen, nachher festhalten, was funktioniert hat. Kostenlose Nachbearbeitung (ffmpeg) bevorzugen; Credit-Experimente nur mit Ansage und im Wochenbudget.

## Learnings Locked Box (30.12.)
- Vivix baut bei 15 s gern Ueberblendungen/Schnitte ein -> immer Frame fuer Frame pruefen.
- "tries to lift the lid" -> Modell oeffnet die Box trotz Schloss. Deckel-Aktionen vermeiden.
- Lesbarer Text auf Requisiten: leeres Requisit generieren, Text/Zeichnung selbst per PIL+Perspektive aufsetzen (Font Caveat).
- Insert-Shots aus Standbildern (Zoom) retten Clips und kosten 0 Credits.
- Ende: engine/tbc_freeze.py (Freeze + Sepia + Pfeil "TO BE CONTINUED").
- Serien-Ende Locked Box: Stil I Schatzkarten-Pfad, engine/tbc_map.py --at <Zeit> --hold 3.8 (vor ki_finish).
- Locked Box Ton-Regel (Florian 30.12.): Geraeusche nur ganz leise, Endmix ca. -28 LUFS (nach ki_finish volume=-11dB).

## §22 Vorlage "The Locked Box" (Basis = Teil 1 v11, Florian 30.12.)
Datei: videos/lockedbox/KI_LockedBox_Teil1_v11.mp4 (23,5 s). Aufbau fuer jeden Teil:
1. Einstieg (~6 s): feste Kamera, Figur kommt ins Bild / wundert sich. Banner "PART X/6" nur 0-1,6 s, Hook-Text oben 0,2-3,2 s (text_overlay_story.py).
2. Weiche Blende 0,4 s in die Haupthandlung: EIN durchgehender Clip, feste Kamera ("STATIC TRIPOD SHOT"), Figur bleibt an einem Ort, keine langen Laufwege.
3. Schnitt in der Bewegung (kein Zoom) auf die Nahaufnahme des Hinweises: leeres Requisit per Nano Banana, Zeichnung + Handschrift (Caveat) selbst aufsetzen.
4. Ende: engine/tbc_map.py (Freeze, warm/leicht entsaettigt, Schatzkarten-Pfad + rotes X, "To be continued..."), STILL, kein Sound.
Ton: Clip-Ton -6 dB mit Crossfades; Waldatmosphaere forest_ambience.wav mit volume=-30.5dB (fast unhoerbar); nach ki_finish volume=-11dB -> Endmix ca. -32 LUFS.
Prompt-Regeln: Deckel/Oeffnen der Box nie erwaehnen; Box als "fixed prop"; Box-Referenz box_ref.png (resource As89p04oT50WJtni97tw).
Kosten Teil 1 gesamt ca. 590 Cr. (viele Versuche); Ziel fuer Folgeteile: 2 Clips + 1 Standbild = ca. 115-170 Cr.

## §23 Learnings aus "Why Your Shorts Get Stuck at 1K Views" (Tested for Creators, 01.01.2027)
- Format/Kanal erklaert den Grossteil der Views -> EIN wiedererkennbares Format (Maples Mini-Story-Serien) durchziehen, nur Twist/Thema variieren.
- Stillstand bei ~1K = schwaches erstes Bild (Swipe im Testpublikum). Premisse muss im ERSTEN Frame klar sein.
- Mute-Test: ohne Ton/Text muss die Situation verstaendlich sein (passt zu "keine Sprache").
- Staerksten Moment zuerst, Kontext danach.
- Posting-Zeit/Tag/Frequenz fast egal -> nicht daran herumoptimieren.
- Kanal-Norm: Median der letzten 20 Shorts; Hits = >=3x Median -> deren Anfang/Thema/Twist analysieren.
- Erst nach 20-30 Shorts ohne Durchbruch das FORMAT wechseln, nicht den Zeitplan.
Ergaenzung §23 (Video komplett angeschaut 01.01., Bildschirmaufnahme + Transkript):
- Gewinner-Formate sind in 1 Sekunde verstaendlich (z. B. "Stadt mit einer seltsamen Regel", "3D-Sketch mit einem klaren Witz"). Unser Format-Satz: "Maple und Freunde loesen kleine Raetsel - jede Folge ein Hinweis."
- Laenge: so lang wie die Story braucht, keine Sekunde laenger (35-60 s war sogar leicht schlechter).
- Nach einem Hit: naechste 5 Shorts im gleichen Format/Art Idee, neuer Twist.
- YouTube bezahlt keinen massenproduzierten Template-Content -> eigene Figuren/Ideen (Maple & Co.), nichts nachbauen.
- Lange Videos sind laut Video der sicherere Verdienstweg (kein 10-Mio-Shorts-Limit) -> Samstags-Zusammenschnitte beibehalten.
- Produktionsstil des Videos: ein Gedanke pro Bild, grosse fette Schrift, Schnitt alle 3-5 s, Kapitel-Leiste unten, Hook = Gegenueberstellung (279 vs 1,5 Mio Views).

## §24 Learnings aus Referenz 2 "How to Make Animated Kids Stories with AI" (01.01.2027)
- Vorproduktion zuerst: Charakterblaetter + Location-Referenz im gleichen Stil, alle Figuren als Referenz taggen ("wer macht was").
- Mehrere Einstellungen pro Generierung, dann im Schnitt verbinden. Continuity: Screenshots der letzten Einstellung als Referenz fuer die naechste (Reihenfolge, Pose, Requisiten-Zustand).
- Crash-Zooms auf Beats (z. B. Schritte/Wecker) verstecken Fehler und bauen Spannung, Reveal aufheben.
- Fehler im Schnitt loesen: spaeter in die Einstellung schneiden, wenn eine Hand den Fehler verdeckt.
- Musik + Erzaehlrhythmus verbinden Einzelclips zu einem Film. Audiospuren ueberlappen, Fades gegen Knackser.
- Wert fuer Zuschauer: Geschichte mit Botschaft (z. B. "anders sein ist nicht gefaehrlich").
- Modell-Preise bei OpenArt (01.01.): MAGI-2 30 s = 1.800 Cr., Wan 3.0 30 s 720p = 1.200 Cr. -> fuer uns zu teuer, Vivix W1 bleibt Standard (~5 Cr./s bei 720p).

## §25 Kein Metricool mehr (Florian 01.01.2027)
Ab sofort KEINE neuen Videos ueber Metricool hochladen/einplanen. Florian laedt selbst hoch. Alle geplanten Posts am 01.01. als Entwurf geparkt. Upload-Plan beendet.

## §26 Kanalanalyse (PDF von Florian, 01.01.2027) - Kernpunkte
- YouTube: 29 Videos, 6 Abos; Shorts-Feed nur ~2 Aufrufe/Short; 68 % der Aufrufe ueber Kanalseite (eigene/Bekannte). Bestes: Christmas Machine (50 Aufrufe, 9 s von 15 s gesehen).
- TikTok: fast 0 Ausspielung (Part 3/3: 0 Aufrufe nach 8 h). Verdacht: Upload ueber externes Tool (Metricool) oder Kontoeinschraenkung -> Kontostatus pruefen, Testvideo direkt in der App (Pip niest), 48 h nichts aendern.
- Empfehlung: 4 Wochen nur 2 Serien "Pip wechselt die Farbe" + "Maple's Machines"; 3-4 Videos/Woche; erste Sekunde hell, grosses Gesicht, laufende Aktion; Ende loopt in den Anfang; Neugier-Titel ("Pip Sneezed... and Turned YELLOW?!"); nichts loeschen, erst nach 7 Tagen bewerten.
- Marke vereinheitlichen (Kanalname, Handle, Tags). "Speziell fuer Kinder" einheitlich + rechtlich korrekt setzen.
- TikTok: Text sitzt zu hoch -> Overlays tiefer (ca. y 420-520 statt 250), ausserhalb der TikTok-Bedienelemente.
- Achtung "Machines": Kettenreaktionen/Physik sind unsere Schwachstelle -> nur einfache Ein-Schritt-Maschinen, klarer Gag.

## §27 Learnings Referenz 3 "0 auf 100.000 Abos in 90 Tagen" (Karima / kaye creatives, 02.01.2027)
- Eine "Kanal-Blase" festlegen (unsere: Maples gemuetliche Welt, kurze animierte Geschichten mit Twist) und INNERHALB davon Formate testen. Keine Themen-Wundertuete.
- Fuer EINE konkrete Person machen: (1) groesster Frust, (2) Traumergebnis, (3) heimlicher Zweifel. Unser Zuschauer (Entwurf): Jugendliche/Erwachsene, abends muede vom Alltag; Frust: Feed voller Laerm/Stress; Traum: 30 s abschalten, schmunzeln, gutes Gefuehl; Zweifel: "Animation ist doch nur fuer Kinder".
- Retention: keine Begruessung, Ergebnis/Gag zuerst; Fuellmaterial raus; nie denselben Gedanken zweimal; jeder Abschnitt endet mit einer offenen Frage/Bruecke zum naechsten.
- Packaging: Titel = Worte, die der Zuschauer wirklich sucht/fuehlt. Thumbnail: kein Bildsalat, in <1 s verstaendlich, EIN Hauptmotiv + EIN unerwartetes Element (Neugier-Luecke), 2-4 grosse kontrastreiche Woerter, Titel nicht wiederholen.
- Ausreisser-Ordner: Thumbnails aus der Nische mit >500k Aufrufen sammeln und deren Aufbau-Logik uebernehmen (nicht kopieren).
- YouTube Studio "Testen und vergleichen": 2-3 Thumbnails/Titel je Video testen lassen.
