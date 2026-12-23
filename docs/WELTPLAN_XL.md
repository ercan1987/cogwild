# Cogwild – Weltplan „Klapperklippen XL“ (Entwurf zur Freigabe)

Ziel laut Auftrag (überarbeitet nach Feedback: Dichte bleibt, eigenständige Gebiete, viel mehr Tiefe): eine nahtlose Welt, **10× so breit** (ca. 1,4 × 1,1 km statt 140 m), **5× so hoch** (bis ca. 340 m statt 68 m),
**3× so tiefer Untergrund** (bis ca. −25 m statt −8 m), stark asymmetrisch, mit echten Aufgaben, Gegnern, Geheimgängen und Leben –
bei gleichem Leistungsbudget (60.000 Dreiecke, 120 Draw Calls pro Bild).

## 1. Grundidee: eigenständige, dichte Gebiete statt offener Fläche

**Dichte bleibt Pflicht.** Die 1,4 km werden nicht als offene Landschaft gebaut, sondern als **Kammern**: eigenständige Gebiete
in Banjo-Größe (ca. 150–220 m), dazwischen massive Gebirgswände, Schluchten und Meer, die nicht frei begehbar sind.
Verbunden werden die Gebiete über **geführte Wege**, die selbst kleine Level sind (Schluchtpfad, Wurzeltunnel, Stollen,
Minenbahn, Seilbahn, Aufzug, Luftschiff). Grobkarte: `docs/weltplan_karte.png`.

Lehren aus den Vorbildern:
- **Banjo-Kazooie/Tooie:** geschichtete Level mit viel Vertikalität, versteckten Ecken und Rätseln; Tooie verbindet Welten untereinander (Abkürzungen, Rückwege).
- **Yooka-Laylee:** Welten wachsen nachträglich (neue Abschnitte nach Fähigkeiten) – das übernehmen wir.
  Was dort kritisiert wurde, vermeiden wir: zu große, leere Flächen und flache, durchschaubare „Pfade“.
- **Nuts & Bolts:** eine lebendige Hub-Stadt mit Aufgaben-Gebern, Rennen und Herausforderungen als Belohnungsquelle.

| Gebiet | Charakter | Höhe | Familie / Fähigkeit |
|---|---|---|---|
| **Kurbelhain (Hub)** | Dorf mit Inseluhr (60 m), Bolzos Laden, Aufgaben-Geber | 0–60 m | – |
| **Klapperklippen** | heutige Insel, über den Strandweg angebunden | −8–68 m | Bruno (vorhanden) |
| **Tick-Tack-Moor** | Pfahldorf, Mangroven, Teile unter Meeresniveau | −10–90 m | Oma Rosi: Enterhaken, Gleitkappe |
| **Glimmerschlucht** | Canyon mit See, Wasserfällen, Höhlenwänden | −15–120 m | – |
| **Rostwald** | Riesenbäume, Baumdörfer, Wurzelhöhlen | −8–100 m | – |
| **Bimmelberg** | Gebirge außen, Gipfel 340 m mit Riesenglocke, Gletscher | 60–340 m | Mira: Federschuhe |
| **Glockenwerk** | **im** Berg: 4 Innen-Etagen, Wichtel-Minenstadt | 30–250 m | – |
| **Fabrik der Baronin** | Plateau, Schlote bis 150 m, Ölsee, Fließbänder | −10–150 m | Tante Lotte: Taucherglocke |
| **Tiefenwerk** | Untergrund unter Hub und Fabrik, 3 Ebenen | −25–0 m | – |
| **Wolkenreich** | Himmelsinseln über Glimmerschlucht und Bimmelberg | 200–340 m | – |
| **Rostturm (Finale)** | eigene Insel im Nordwesten, Turm 300 m | 0–300 m | – |

## 2. Tiefe in alle Richtungen (Regeln für jedes Gebiet)

**Ausführliche Gebietsplanung mit Ebenen, Wegen, Uhrzeit-Zuständen, Pip-Ebene, Fahrten, Aufgaben und Ausbaustufen:
`docs/WELTPLAN_GEBIETE.md`, Schnitte: `docs/weltplan_schnitte.png`.
Rätsel- und Aufgabenketten mit Abhängigkeiten: `docs/WELTPLAN_RAETSEL.md`, Grafen `docs/raetsel_moor.png`, `docs/raetsel_glockenwerk.png`.**

Bisher war die Insel im Kern eine Fläche mit aufgesetzten Felszylindern. Künftig gilt in **jedem** Gebiet:

- **Mindestens 8 Ebenen übereinander:** Wasser/Untergrund – Boden – Simse/Wände – Dächer/Baumkronen – Gipfel – Himmel. Jede Ebene ist begehbar und hat Aufgaben.
- **Räume in Räumen:** Berge, Bäume, Türme und Wracks sind **hohl** und von innen erkundbar (Höhlen, Schächte, Wendeltreppen, Werkstätten). Hinter Wasserfällen, unter Brücken, in Wänden liegen Nischen.
- **Echte 3D-Felsen:** statt gestapelter Zylinder ein neues Gelände-Verfahren mit Überhängen, Bögen, Grotten und Durchbrüchen (Felsform aus Volumen, daraus das Modell, auf das Budget reduziert).
- **Wege führen, Schleifen belohnen:** jedes Gebiet hat einen klaren Hauptweg nach oben (Sichtachse zum Wahrzeichen) und 3–4 Schleifen/Abkürzungen zurück; Stürze landen meist eine Ebene tiefer, nicht am Start.
- **Wachsende Gebiete:** neue Fähigkeiten öffnen in alten Gebieten weitere Abschnitte (Yooka-Prinzip) – Geheimgänge, die vorher nur sichtbar waren.
- **Dichte-Messung:** Aktion in < 8 m an ≥ 90 % aller Punkte, ≥ 3 Interessenpunkte pro Blickfeld, 8–12 echte Aufgaben je Gebiet.

## 2b. Technik: Nachladen und Leistung

- **Ein Gebiet = eine Zelle**, die geladen wird, wenn man sich ihr nähert; die Verbindungswege sind eigene kleine Zellen.
  Weil Gebirge die Gebiete trennen, ist immer nur ein Gebiet plus Nachbarweg sichtbar – das hält das Budget.
- **Fernsicht:** vereinfachtes Insel-Modell (ca. 6.000 Dreiecke) für Gipfel und Wahrzeichen am Horizont.
- **Budget bleibt:** max. 60.000 Dreiecke / 120 Draw Calls pro Bild, gemessen an 60+ Punkten (Test `kk2_budget` wird erweitert).
- **Download:** voraussichtlich ca. 30–60 MB; Ladebildschirm am Start, danach Nachladen ohne Stopp.
- Gegner, Tiere und Maschinen laufen nur im geladenen Gebiet.

## 3. Echte Aufgaben (Beispiele, je Region 6–10)

Jede Aufgabe endet mit einem Zahnrad, einer Fähigkeit, einem Familienmitglied oder einem Geheimgebiet:

- **Moor:** Uhrwerk-Krokodil Moorbert zur Uhr bringen (Begleitaufgabe), Pfahldorf vor Moskito-Schwarm verteidigen, Nebel-Labyrinth mit Glühwürmchen-Spur, Floß-Stromschnelle (Zeitrennen).
- **Bimmelberg:** Lawinen-Aufstieg (rollende Schneebälle ausweichen), Ziegenbock-Rennen zum Gipfel, Riesenglocke in drei Stockwerken neu aufhängen, Schlittenabfahrt vom Gletscher.
- **Glockenwerk (im Berg):** Minenstadt der Schraubwichtel retten, Zahnrad-Aufzüge reparieren, Dampfdruck-Rätsel, Minenwagen-Fahrt durch den Berg.
- **Fabrik:** Fließband-Parcours, Schlot-Aufstieg mit Dampfstößen, Ölsee entgiften (Taucherglocke), Sabotage der Baronin-Maschine.
- **Tiefenwerk:** Kristall-Echo-Rätsel, unterirdischer See mit Strömungen, dunkle Gänge nur mit Glühkäfer-Laterne.
- **Rostwald:** Baumwipfel-Rennen, verschollene Holzfäller finden, Wurzel-Labyrinth.
- **Bosse:** Kapitän Rostzange (vorhanden), Sumpfkönig Moorbert, Glockengeist/Gletscherkoloss, Baronin von Rost (Finale).

## 4. Belohnungen und Sammelsachen

- **Zahnräder:** ca. 86 (Spec: 44) – je Gebiet 6–10, Hub 4. Tore zwischen Regionen kosten Zahnräder (Spec-Prinzip „~70 %-Regel“).
- **Neue Fähigkeiten:** über die Familie wie in der Spec (Enterhaken, Gleitkappe, Federschuhe, Taucherglocke) – jede öffnet neue Wege und Geheimgänge in schon besuchten Regionen.
- **Familienmitglieder:** Oma Rosi, Mira, Tante Lotte (Bruno ist da); sie ziehen nach Kurbelhain, der Hub wächst sichtbar.
- **Geheimgebiete & Bonus:** versteckte Räume hinter rissigen Wänden, Unterwasser-Grotten, Himmelsinseln; Bolzo tauscht Schlüssel gegen Upgrades und Kostüme.
- **Minispiele:** Minenwagen-Rennen, Floß-Stromschnelle, Schlittenabfahrt, Zielschießen, Glocken-Memory, Ziegenbock-Rennen.
- **Neue Sammelsachen (Vorschlag):** *Bauplan-Seiten* (versteckt, schalten Bolzos Sonder-Upgrades frei) und *Glühkristalle* im Untergrund (Munition für Pips Schleuder / Licht). Schrauben (100 je Region), Roboter, Schlüssel, Ölkannen bleiben wie in der Spec.

## 5. Gegner (ca. 14 Arten + Bosse)

Vorhanden: Rostkäfer, Krabben-Kanone, Möwen-Drohne. Neu: Sumpf-Schnapper, Propeller-Moskito, Torf-Golem, Bimmel-Bock,
Lawinen-Roller, Eis-Fledermaus, Kristall-Krabbler, Funken-Ratte, Fließband-Wächter, Dampf-Geschütz, Ölschleim, Rostritter (Elite).
Jede Region mischt 3–5 Arten; harte Stellen haben Honig davor.

## 6. Leben überall – auch im Berg

Dörfer mit Figuren (Pfahldorf im Moor, Wichtel-Minenstadt im Berg, Baronin-Arbeiter in der Fabrik), Tiere je Region
(Frösche, Libellen, Bergziegen, Fledermäuse, Fische, Möwen), arbeitende Maschinen (Aufzüge, Förderbänder, Mühlräder).

## 7. Meilensteine (jeder wird getestet und veröffentlicht)

1. ✅ **M0 Technik-Probe** (fertig, siehe `docs/M0_MOORPROBE.md`, spielbar unter `/probe/`): Rätsel-Baukasten 2.0 (Tragen/Einsetzen, Wasser-Logik, Getriebe, Weltuhr) mit einer kompletten Probe-Kette (Schleusen → Tresor → Hemmung → Uhr); Gebiets-Nachladen, Fernsicht, neues 3D-Felsverfahren (Überhänge, Höhlen, hohler Berg), Uhrzeiger-Zustände (Ebbe/Flut, Nacht), Pip-Röhre (Technik fertig, Einsatz ab Welt 3) – an einem Probe-Abschnitt gemessen.
2. **M1 Großform:** alle Gebiete und Verbindungswege als begehbare Rohform mit allen Ebenen, Wahrzeichen als Silhouetten.
3. **M2 Kurbelhain** (Hub) + Anbindung Klapperklippen, Speichern/Laden.
4. **M3 Tick-Tack-Moor** inkl. Oma Rosi.
5. **M4 Bimmelberg außen** bis 340 m inkl. Eisspitzen.
6. **M5 Glockenwerk** (im Berg) inkl. Mira.
7. **M6 Fabrik der Baronin** inkl. Tante Lotte.
8. **M7 Tiefenwerk** (Untergrund bis −25 m) + Minenbahn.
9. **M8 Rostwald + Wolkenreich.**
10. **M9 Rostturm-Finale**, Bolzo, Minispiele, Geheimgebiete.
11. **M10 Feinschliff:** Balance, Leistung, Durchspiel-Tests aller Aufgaben.

Realistisch ist das ein Projekt über viele Arbeitssitzungen; nach jedem Meilenstein ist eine spielbare Version online.

## 8. Abweichungen von CLAUDE.md / Spec v2 (brauchen deine Freigabe)

- Spec-Säule 2 „Dichte statt Weite“ bleibt erhalten: jedes Gebiet ist Banjo-groß (150–220 m) und dicht; nur die Gesamtwelt ist 1,4 km breit.
- Getrennte Welten mit Toren werden Gebiete einer Insel; Tore bleiben als Zahnrad-Schranken auf den Verbindungswegen.
- Zahnrad-Gesamtzahl steigt von 44 auf ca. 86; zwei neue Sammelsachen (Bauplan-Seiten, Glühkristalle).
- Neue Systeme über die Spec hinaus: Uhrzeiger-Kurbeln (Tageszeit/Gezeiten), Fahrten, Prüfungskammern, Auftragsketten.
- Phasen-Disziplin: Hub und Speichern (Spec-Phase 4) kommen in M2, Familie und weitere Welten werden vorgezogen.
