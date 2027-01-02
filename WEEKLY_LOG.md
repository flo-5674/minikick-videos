# Wochen-Log

## KW 52 (21.–27.12.2026) – manuell geplant am 17.12.
- Ausgangslage: Kanal seit ca. 1 Woche online, noch keine belastbaren Zahlen.
- Mix: 2× Busch (neu: Schaf/Schwein/Küken im Schnee; Hund/Ente/Frosch), Pip #2 (Winter-Kugeln), Geschichte 'Der Keksdieb' (Heiligabend), Zählen #3/#4/#6 tagsüber, Zählen #5 Glühwürmchen in Dämmerung (So-Abend), Maschine #2 (Weihnachtsmaschine, So 20.12.), Zusammenschnitt Sa 26.12.
- Bewusst nur 8 Shorts + 1 langes Video: Qualität vor Menge, Formate gleichmäßig testen.
- Eingeplant (Metricool):
  - So 20.12. 10:14 The Christmas Machine (Maschine #2)
  - Mo 21.12. 10:09 Count #3 Snowballs · 14:57 Busch #2 (Schnee: Schaf/Schwein/Küken)
  - Di 22.12. 10:16 Pip #2 (Weihnachtskugeln) · 15:04 Count #4 Balloons
  - Mi 23.12. 09:58 Busch #3 (Hund/Ente/Frosch)
  - Do 24.12. 10:12 The Cookie Thief (ep09)
  - Fr 25.12. 10:07 Count #6 Flowers
  - Sa 26.12. 09:00 Wochenzusammenschnitt 2 (16:9, 2:22 min: Busch 1–3, Pip 1–2, Keksdieb)
  - So 27.12. 18:31 Count #5 Fireflies (Dämmerung)
- Automatische Läufe: So 27.12. 20:43 (plant KW 53) und So 3.1. 20:43 (plant KW 1/2027).

## 19.12.2026 – Umstellung auf neues System (ab 21.12.)
- Pip neu (türkis, gelbe Punkte, orange Blüte) in 2D-Engine; Pip #1/#2, Keksdieb und Zusammenschnitt 2 neu gerendert und in Metricool getauscht.
- 3 KI-Clips (OpenArt) geprüft (keine Ähnlichkeit zu Filmfiguren), mit ki_finish fertiggestellt und geplant:
  - Mi 23.12 15:06 Pip niest (Vivix, 65 Cr)
  - Do 24.12 15:02 Fips & Schneeflocke (Vivix, 65 Cr)
  - So 27.12 18:16 Pip als Baumspitze (Seedance 2.5 720p, 1.300 Cr) – Abendlicht, daher Sonntagabend-Slot

## 19.12.2026 abends – KW52 komplett auf OpenArt umgestellt (Florians Entscheidung)
- Alle noch offenen 2D-Shorts 20.–27.12. durch OpenArt-Clips ersetzt (gleiche Slots): Maschine, Gute Nacht Wald,
  Äpfel zählen (Zahlen 1–5), Busch/Ente, Wo ist Pip (Geschenke), Schneebälle zählen (1–5), Hecke/Schwein, Keksdieb
  (Seedance 12 s), Weihnachtsmorgen-Überraschung (Zählen unsauber → ohne Zahlen), Gute Nacht Pip.
- Zusammenschnitt 2 neu aus den Rohclips (engine/compile_ki.py), Thumbnail + Beitrag neu (engine/thumb_week52_ki.py).
- Credits: Stand 23:15 noch 7.764. Vivix 15 s ≈ 95, Seedance 2.5 720p 12 s ≈ 1.560.
- Neues Profilbild im 3D-Look an Florian geschickt (lädt er selbst hoch).
- Upload-Plan jetzt eigene Tabelle „Minikick Upload-Plan“ (getrennt von Finanzen).
- Wochenplanungen KW53/KW1 als neue geplante Aufgaben mit OpenArt-Zugang angelegt; alte KW53-Aufgabe deaktiviert,
  alte KW1-Aufgabe (trig_01LfVWABqHXvwMNDsRc2UQgM) konnte nicht deaktiviert werden → Florian gefragt.

## 20.12.2026 – QA aller KW52-Videos (Florians Auftrag "prüfen und selbst verbessern")
- Geprüft: Bilder (15 Frames je Clip), Lautheit (EBU R128), Sprache (Whisper: keine echte Sprache), Label, Länge.
- Fixes: Busch/Ente – ruhiger Anfang 1,6× beschleunigt (15→12,3 s); Wo ist Pip – Ende mit Maples Rücken
  abgeschnitten (→10,7 s); Schneebälle – Zahl 5 verdeckte ab ~10 s die Karotte → endet bei 9,7 s;
  Keksdieb, Baumspitze, Niesen – zu leise (−18,6/−17,3/−16,9 LUFS) → auf ≈ −16 LUFS angehoben.
- Zusammenschnitt 2 mit den korrigierten Rohclips neu gebaut.
- Rest ok (kleine KI-Unschärfe beim Schwein ~6,5 s, zweite Ente im Busch – vertretbar).

## 21.12.2026 – Fehler Äpfel-Zählvideo (Florians Feedback)
- "Count the Apples" (veröffentlicht 21.12. 10:09): Äpfel im Korb passten nicht zu den Zahlen. Nicht mehr änderbar.
- Ursache: Zahlen nach dem Fall-Moment gesetzt, nicht nach tatsächlich sichtbarer Anzahl gezählt.
- Schneebälle (22.12.) daraufhin Bild für Bild nachgezählt: Zahlen 3 und 4 kamen zu früh/spät → neu getimt
  (0,3 / 2,9 / 3,9 / 6,4 / 7,4 s) und nach links verschoben, damit sie den Turm nicht verdecken. Neu eingeplant.
- Neue harte Regel PLAYBOOK Abschnitt 14.
- 21.12. 12:20: Florian sah bei Zahl 3 ein doppeltes Aufsetzen (KI-Wiederholung 4,35–5,55 s) → Stück herausgeschnitten (Überblendung 0,2 s), Zahlen neu: 0,3/3,15/3,85/4,95/6,45, Ende 8,4. Regel ergänzt: auch doppelte/wiederholte Bewegungen während einer Zahl sind ein Fehler.
- 21.12. 12:45: Florian will flüssige Videos ohne Schnitt → Schneebälle komplett NEU generiert (4 Versionen: 3× Vivix, 1× Seedance, ~1.590 Credits). Gewählt Vivix-Version 2: jeder Ball genau einmal gesetzt, keine Wiederholung. Zahlen 0,8/2,7/4,5/7,0/10,0, Ende 12,0, Mitte (--x 0.5). Jeder Wechsel kontrolliert. Zusammenschnitt mit neuer Version neu gebaut. Regel: bei KI-Fehlern lieber neu generieren (mehrere Varianten) als schneiden.
- 21.12. 13:30: Florian: es waren nur 4 Schneebälle (ich hatte auf kleinen Bildern falsch gezählt) + verschwindender Ball bei 4,3 s. → 4 neue Varianten (videoCount 4, Prompt 'genau vier'), auf großen Ausschnitten geprüft: Variante c sauber (jeder Ball einmal, nichts verschwindet). Zahlen 1–4 bei 1,3/3,5/7,45/11,3, Ende 13,9, x=0.68. Titel auf '1 to 4'. Zusammenschnitt aktualisiert.
- 21.12. 14:00: Florian will alle Videos zur Kontrolle. Eigene Prüfung (3 fps, groß): Busch (2 Enten) → neu (1 Ente, Variante b, Anfang 1,5×); Keksdieb (Kekszahl springt) → Geschichte auf EINEN Lebkuchen vereinfacht, neu (Variante k2); Weihnachtsmorgen (Geschenke tauchen auf) → ersetzt durch Schlittenfahrt (sled). Zusammenschnitt + Thumbnail/Beitrag mit neuen Clips neu. Alle Videos an Florian zur Kontrolle geschickt.
- 21.12. 19:00: Florians Kontrolle: Hecke (Schwein verschwindet), Keksdieb (Zunge durch Keks), Fips (springt auf Eis, landet in Schnee), Baumspitze (Schnitte). Alle vier als EINE durchgehende Einstellung neu (Vivix, je 2 Varianten, ~600 Credits). Baumspitze auf Mi 23.12. 15:06 vorgezogen (Florian: vor dem 24.), Pip niest auf So 27.12. 10:11. Zusammenschnitt + Bilder neu.
- 21.12. 19:50: Metricool Starter (16 €/Monat) abgeschlossen, in Finanzen eingetragen. Beschluss: 27.12. letzter Tag Kinder-Stil, ab 28.12. Erwachsenen-Content (siehe PLAYBOOK §16).
- 21.12. 23:40: Agenda für 22.12. (Florian): 1) Aussehen der neuen Charaktere, 2) Verhalten/Persönlichkeit der Charaktere, 3) neues Branding. Grundlage: PLAYBOOK §16/§17. Deadline Umstellung KW53-Planung: 27.12. 20:43.
- 22.12.: Florian: Maschine-Short hat Physikfehler (Kugel springt, Dominos erscheinen, Kugel geht durch Steine) – bleibt online. Aus dem Zusammenschnitt entfernt, ebenso Äpfel-Clip (Äpfel vermehren sich im Korb).
- 22.12. 18:40: TikTok verbunden (Metricool zeigt @minikick6; Branding: Softly Animated 🌙 / @softlyanimated). 8 TikTok-Posts angelegt (eigene Posts, nur tiktok-Provider, isAigc=true, tiktokData.title Pflicht = Caption): 22.12. 18:45 Goodnight Forest, dann gleiche Zeiten wie YouTube ohne Wochenrückblick.
- 22.12. 23:00: Florian: TikTok @softlyanimated soll Satisfying-Clips statt YouTube-Kopien zeigen. 4 Proben (200 Cr.): Cupcake ✔, Paint Pour ✔, Sand ✘, Seife ✘. Profilbild-Entwürfe Farbspirale (80 Cr.). TikTok-Blatt im Upload-Plan angelegt (24.–30.12.). Bestehende TikTok-Posts (YouTube-Kopien) noch NICHT ersetzt – wartet auf Freigabe.
- 22.12. 23:15: Alle 9 Satisfying-Clips fertig (tiktok/clips/), an Florian geschickt. Upload-Plan entscheidet Florian am 23.12. früh. Bereits umgestellt: TikTok 24.12. 19:07 Cupcake, 25.12. 18:54 Farbe.
- 23.12. 05:30: TikTok-Plan eingestellt: 9 Satisfying-Clips, 23.12. 09:04 (Farbe) bis 27.12. 08:56 (Seife), 2/Tag. Alte TikTok-Kopien der YouTube-Shorts dabei umgewidmet. Upload-Plan: TikTok in Spalten L–U, separates Blatt gelöscht. Erinnerung 27.12. 09:10.
- 23.12. 05:42: Latte Art + Tinte auf Florians Wunsch gestrichen (Metricool-Posts als Entwurf geparkt, Zeilen im Upload-Plan gelöscht). TikTok jetzt 7 Clips; Lücken 24.12. 15:06 und 25.12. 09:02.
- 23.12. 14:11: TikTok-Titelbilder per videoCoverMilliseconds gesetzt (Cupcake 8,5 s, Glasur 7 s, Sahne 8,5 s, Zen 5 s, Sand 2 s, Seife 1,5 s). Wirkt nur bei TikTok-Business-Konto.
- 23.12. 21:30: YouTube heißt jetzt softlyanimated. Alle Wochenplanungs-Aufgaben deaktiviert. Neujahrs-Idee: 1/Tag 28.12.–01.01. + Feuerwerk 31.12. ~18:30; Format (Shorts oder Videos) offen, noch nichts erstellt.
- 23.12. 22:00: Silvester-Short 31.12. erstellt (Pip leuchtet in Feuerwerksfarben, Vivix, 4 Varianten ~380 Cr.; ruhige Bank-Version verworfen: Kamera bewegt sich, Figuren tauschen Plätze; Variante b: zusätzlicher Mini-Frosch). An Florian zur Kontrolle, noch NICHT eingeplant.
- 23.12. 22:30: TikTok Neujahr-Clips erstellt (6× Vivix ~300 Cr.): Honig 28., Gugelhupf 29., Soft-Ice 30., Wunderkerze 31. (Alternative Glitzer), Sonnenaufgang-Paint-Pour 01.01. An Florian zur Kontrolle, noch nicht eingeplant.
- 23.12. 22:13: TikTok Neujahr eingeplant: 28.12. 15:04 Honig, 29.12. 14:58 Gugelhupf, 30.12. 15:06 Soft-Eis, 31.12. 15:02 Wunderkerze, 01.01. 15:03 Sonnenaufgang (Titelbilder gesetzt). Glitzer nicht verwendet. Upload-Plan Zeilen 20–24.
- 23.12. 22:20: Plan bis 19.01. im Upload-Plan eingetragen (nur Platzhalter 'Thema offen', nichts erstellt): YouTube Mo/Mi/Fr ~10 Uhr + Sa 9:00 Zusammenschnitt (Zeilen 11–22); TikTok Mo–Fr ~15 Uhr neu, Sa/So Best-of (Zeilen 37–53). Credit-Box L1:M5 (geplant ~1.705, Rest ~531).
- 23.12. 22:45: YouTube-Mini-Serie 'Zwischen den Jahren' Teil 1–3 erstellt (je 1 Version, 225 Cr.), englische Text-Overlays (engine/text_overlay.py). Teil 3: Fips meist von hinten – Neuversuch angeboten. Noch nicht eingeplant.
- 23.12. 22:37: Serie eingeplant: Teil 1 28.12. 10:07, Teil 2 30.12. 10:13, Teil 3 01.01. 11:04. Credits jetzt 2.011.
- 26.12. 22:00: Logo 'Maple's Little World' (Maple-Kopf, rund) erstellt (20 Cr.): branding/maple/. Wasserzeichen 150 px, 70 % Deckkraft, oben links (overlay=40:60 bei 1080x1920). Noch nicht in Videos eingebaut.
- 28.12. 22:20: New-Year-Reset-Serie 1–3 (04./06./08.01.) erstellt, je 1 Version (225 Cr.), Maple; zeitgesteuerte EN-Overlays mit engine/text_overlay_seq.py (Banner + 3 Textphasen, Kontur für Lesbarkeit; keine Sonderzeichen wie → – Font kennt sie nicht). Noch nicht eingeplant.
- 28.12. 22:20: TikTok übernimmt ab jetzt die Mini-Storys (wie YouTube). Satisfying-TikToks 29.12.–01.01. als Entwurf geparkt; TikTok-Platzhalter (Thema offen/Best of) aus dem Plan gelöscht. TikTok: Part 1/3 28.12. 22:19, Part 2/3 30.12. 10:16, Part 3/3 01.01. 11:07 (Zeiten aus Florians Plan). Reset 1–3 auf TikTok noch offen (warten auf Freigabe).

- 28.12. 22:23: Feuerwerk-Short auch auf TikTok, 31.12. 16:00 (Metricool id 490871163, uuid 5663519695555677277, Cover 11 s). Upload-Plan Zeile 18 (rev 30). Florian hat alle Satisfying-TikToks selbst geloescht, TikTok = nur noch Mini-Storys.
- 28.12. 22:26: Upload-Plan auf eine Tabelle umgebaut (rev 31), Aufraeum-Task-Prompt angepasst.
- 28.12. 22:40: Reset 1–3 nach Florians Kritik neu generiert (225 Cr., ~1.541 frei): Poster-Reihe, Giesskanne innen, Abhaken + erwachseneres Lachen. Gleiche Overlays/Timing, _v2-Dateien. Hinweis: KI baut Raum neu; Teil 3 Kamera zoomt ab 8 s, Doppelhaken auf pinkem Zettel. Alte Rohclips in raw/old.
- 28.12. 22:40: Reset v2 freigegeben + eingeplant (commit 5dad72e). YT: 04.01 10:09 (490901431), 06.01 09:56 (490901472), 08.01 10:11 (490901506), madeForKids false. TikTok: 04.01 10:12 (490901530), 06.01 09:59 (490901557), 08.01 10:14 (490901579). Plan rev 56, Credits 1541. Florian hat im Plan Spalten getauscht: F=Notiz, G=Titel, J=Inhalt.
- 28.12. 23:08: Zusammenschnitte nur Ministorys (Florian): 3 = BtY 1-3 + Feuerwerk, 4 = Reset 1-3 v2. Warten auf Freigabe.
- 28.12. 23:13: Zusammenschnitte eingeplant (b62ca6a): ZS3 YT 02.01 9:00 (490952210, type video), TikTok 9:03 (490952280); ZS4 YT 09.01 9:00 (490952247), TikTok 9:03 (490952303). Neue Regel: Samstags-Zusammenschnitt = nur die Mini-Story der Woche, auf YouTube + TikTok. Plan rev 57.
- 28.12. 23:20: Thumbnails 1280x720 fuer ZS3/ZS4 (engine/thumb_ministory.py, aus Standbildern, 0 Cr.) an Florian; er laedt sie selbst hoch.
- 29.12. 11:55: 11 aeltere YT-Shorts (Florians Markierung) als TikTok-Zusatz zwischen den Mini-Storys eingeplant, Weihnachtliche zuerst (commit 54c83a4, week52/KI_*): 29.12 17:04 Baumspitze, 30.12 15:06 pip_hide, 31.12 10:08 sled, 01.01 15:12 cookie, 02.01 19:03 goodnight_forest, 03.01 10:07 Fips Schneeflocke, 04.01 15:09 Pip Niesen v2, 05.01 10:06 bush_duck, 06.01 15:04 hedge_pig, 07.01 10:11 snowballs, 08.01 19:06 goodnight_pip. Metricool ids 491831315..491831627. Plan rev 58 (chronologisch, "nur TikTok").
- 30.12. 13:52: Florian wuenscht kontinuierliche Weiterentwicklung (Schnitt, VFX, Trends) -> PLAYBOOK §21.
- 30.12. 14:25: The Locked Box Teil 1 produziert: Box-Standbild (Nano Banana 20 Cr., videos/lockedbox/box_ref.png, resource As89p04oT50WJtni97tw) + Vivix 15 s 720p (95 Cr.) mit Maple + Box als Bild-Referenz. Clip hatte Ueberblendung bei 7,5 s -> umgeschnitten: harter Schnitt + Feder-Insert (Zoom aus Standbild) als Cliffhanger. Neues Tool engine/text_overlay_story.py (Banner nur kurz, Woerter poppen auf, To be continued). Credits ~1.426. Skript-Doc: f341d92b (Teile 3-6 noch auf Hoot/Schatzkarte umschreiben).
- 30.12. 15:05: Locked Box Teil 1 v2 (20 s): Clip A 15 s element2video (langsam, neugierig, ok) + Zettel-Nahaufnahme (Nano Banana leerer Zettel 20 Cr., Zeichnung+Handschrift selbst: Caveat-Font in fonts/, note_clue1.png) + Freeze-Frame Sepia + Pfeil (engine/tbc_freeze.py, eigener Stopp-Sound). Clip B (12 s, ~75 Cr.) VERWORFEN: Box ging trotz Schloss auf. Lernpunkt: Deckel/Schloss-Handlung nicht beschreiben, sonst oeffnet das Modell die Box. Credits 1.236.
- 30.12. 15:45: Teil 1 v3: Freeze-Ende nach Florians Vorgabe (langsamer Sepia-Uebergang 1,4 s, hoher Kontrast, Filmkorn, Retro-Pfeil "To Be Continued" kursiv, doppelte Kontur). 0 Credits.
- 30.12. 16:00: Teil 1 v4 (22 s): Ende = Nahaufnahme Maples ueberraschtes Gesicht (Nano Banana 20 Cr., face_surprised.png, schneller Push-in) -> Freeze, Look "warm" (leicht entsaettigt, warmes Licht, wenig Korn), Pfeil blendet ein und springt mit Federeffekt rein. tbc_freeze.py: --look warm|sepia. Credits ~1.216.
- 30.12. 16:10: Teil 1 v5 = v3-Basis + neues Ende Stil I "Schatzkarten-Pfad" (engine/tbc_map.py: Freeze, warm/leicht entsaettigt, Pfad zeichnet sich, rotes X ploppt, Text blendet ein, sanftes Glockenspiel). Florian waehlte I aus 9 Vorschauen (TBC_Stile_Vorschau_1-3). 0 Credits.
- 30.12. 16:15: Teil 1 v5 aktualisiert: To-be-continued-Ende ohne Sound (Florian). tbc_map.py Standard --sound none.
- 30.12. 16:20: Teil 1 v6 (29 s): neue Szene Maple nimmt Zettel unter der Schnur hervor, faltet auf, liest (Vivix 8 s, ~40 Cr., Box blieb zu - Prompt ohne Deckel funktioniert). Reihenfolge: Clip A -> Zettel-Szene -> Zettel-Nahaufnahme -> Schatzkarten-Ende (still).
- 30.12. 16:25: Teil 1 v7 (27 s): Kamerafahrt in Clip A 8,6-10,0 s rausgeschnitten (harter Schnitt Totale -> naeher), 0 Cr.
- 30.12. 16:35: Neuer Clip A "Stativ, Maple umkreist Box" (75 Cr.): Kamera 0-6,2 s statisch, danach folgt sie Maple trotzdem (Modellgrenze bei Laufwegen). v8 = neuer Clip 0-6,2 + alter Clip A 10-15 (Antippen) + Zettel-Szene + Nahaufnahme + Schatzkarten-Ende, 25 s. Credits ~1.100.
Learning: Vivix haelt die Kamera nur statisch, solange die Figur nicht weit laeuft. Umkreisen -> Kamera folgt. Fuer statische Requisiten: kurze Wege, Figur bleibt im Bild.
- 30.12. 16:45: Teil 1 v9 (24 s): weiche Uebergaenge (xfade 0,4 s), Zoom auf den Zettel vor der Nahaufnahme, Clip-Ton gedaempft + Crossfades, leise Waldatmosphaere (text-to-sfx 15 s, 17 Cr., forest_ambience.wav, geloopt) mit Ausblenden im Ende. Credits ~1.044.
- 30.12. 16:50: v9 aktualisiert: Waldatmosphaere 12 dB leiser (volume=9dB statt 21dB auf forest_ambience.wav).
- 30.12. 17:00: Teil 1 v10 (27 s): neuer durchgehender Clip "Antippen + Zettel nehmen + lesen" (Vivix 15 s statisch, 75 Cr., raw/v10_tapnote.mp4, Box blieb zu, Kamera stand). Aufbau: Tuer/Umschauen (v8_clipA 0-6,6) -> Blende -> v10_tapnote mit Zoom auf Zettel -> Nahaufnahme -> Schatzkarten-Ende. Waldatmosphaere nochmal leiser (volume=2dB). Credits ~970.
- 30.12. 17:05: Teil 1 v11 (23,5 s): Zoom ersetzt durch Schnitt in der Bewegung (bei 11,5 s im tapnote-Clip, als Maple den Zettel hochhebt) direkt auf die Nahaufnahme. 0 Cr.
- 30.12. 17:10: Teil 1 v11 FINAL (Florian: "Video ist perfekt"). Gesamtton auf ca. -28 LUFS abgesenkt (nur leise Geraeusche). Vorlage fuer Teile 2-6: Ton leise (~-28 LUFS), Waldatmosphaere volume=-8.5dB, Schnitt in der Bewegung, Schatzkarten-Ende still.
- 30.12. 17:15: Teil 1 v11: Waldatmosphaere nochmal 70% leiser (volume=-8.5dB statt 2dB), Rest gleich. Endmix ca. -30 LUFS.
- 30.12. 17:18: Waldatmosphaere nochmal 60% leiser (volume=-16.5dB).
- 30.12. 17:22: Waldatmosphaere nochmal 80% leiser (volume=-30.5dB).
- 30.12. 17:25: Teil 1 v11 offiziell Basis/Vorlage fuer Teile 2-6 -> PLAYBOOK §22.
- 01.01. 16:45: Video "Why Your Shorts Get Stuck at 1K Views" ausgewertet (ueber Transkript-Zusammenfassung, Video selbst nicht abrufbar) -> PLAYBOOK §23.
- 01.01. 17:30: Teil 1 v12 (22 s) nach Video-Learnings: Start mit Nahaufnahme Box+Schloss (Zoom-out in 1,3 s), Tuer-Teil gekuerzt (0-5 s), Label "CLUE 1/6" auf Zettel bis Ende. 0 Cr.
- 01.01. 19:10: Florian: Locked-Box-Serie gestrichen, Fokus auf Zeitschleife. "Maple's Monday Loop" produziert (42,6 s): Schlafzimmer-Referenz + Wecker-Standbild (Nano Banana 2x20), 6 Vivix-Clips a 8 s (6x40), Wecker-Anzeige MON/TUE selbst gerendert, Crash-Zoom+Piepen auf Wecker, Zurueckspul-Effekt zwischen Loops, Farben pro Loop grauer, Loop 6 warm. videos/mondayloop/build_loop.py.
- 01.01. 18:50: Florian: keine Videos mehr ueber Metricool hochladen.
- 01.01. 18:55: Upload-Plan beendet (Florian). Alle 17 noch geplanten Metricool-Posts (02.-09.01., YT+TikTok) als Entwurf geparkt, nichts geht mehr automatisch raus. Aufraeum-Task nicht mehr vorhanden (in der App geloescht). Ab jetzt: fertige Videos an Florian, er laedt selbst hoch.
- 01.01. 18:56: Florian hat Part 3/3 selbst direkt in TikTok eingeplant (Test: direkter Upload vs. Metricool). Morgen Aufrufe vergleichen (Metricool-Version: 0 Aufrufe nach 8 h).
- 02.01. 10:05: Zusammenschnitt Between the Years Teil 1-3 hochkant (36 s, weiche Blenden) fuer Florians eigenen Upload: videos/newyear/Between_the_Years_Teil1-3.mp4
