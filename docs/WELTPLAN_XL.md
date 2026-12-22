# Cogwild – Weltplan „Klapperklippen XL“ (Entwurf zur Freigabe)

Ziel laut Auftrag: eine nahtlose Welt, **10× so breit** (ca. 1,4 × 1,1 km statt 140 m), **5× so hoch** (bis ca. 340 m statt 68 m),
**3× so tiefer Untergrund** (bis ca. −25 m statt −8 m), stark asymmetrisch, mit echten Aufgaben, Gegnern, Geheimgängen und Leben –
bei gleichem Leistungsbudget (60.000 Dreiecke, 120 Draw Calls pro Bild).

## 1. Grundidee: die Spec-Welten werden Regionen einer großen Insel

Die Spec v2 plant Hub + 4 Welten + Finale als getrennte Levels. Statt dessen werden sie **Regionen einer zusammenhängenden Insel**
(Grobkarte: `docs/weltplan_karte.png`). Inhalte, Familie und Zahnrad-Ökonomie der Spec bleiben erhalten:

| Region | Lage / Charakter | Höhe | Familie / Fähigkeit |
|---|---|---|---|
| **Kurbelhain (Hub)** | Mitte-Süd, Dorf mit Inseluhr (60 m), Bolzos Laden, Trainingsgarten | 0–60 m | – |
| **Klapperklippen** | heutige Insel, als Halbinsel im Südosten angebunden | −8–68 m | Bruno: Ramm-Faust, Pip-Schleuder (vorhanden) |
| **Tick-Tack-Moor** | flacher, nebliger Südwesten, Mangroven, Pfahldorf, Teile unter Meeresniveau | −6–90 m | Oma Rosi: Enterhaken, Pip-Gleitkappe |
| **Rostwald** | Westen, Riesenbäume bis 90 m, Baumdörfer, Wurzelhöhlen | 0–90 m | (Geheimnisse, Minispiel) |
| **Bimmelberg** | Nord-Mitte, mächtiges Gebirge, Gipfel 340 m mit Riesenglocke, Gletscher, Schnee ab 220 m | 20–340 m | Mira: Federschuhe (Wandsprung, Turbo) |
| **Glockenwerk** | **im** Bimmelberg: hohler Berg, 4 Innen-Etagen, Wichtel-Minenstadt, Zahnrad-Aufzüge | 30–250 m | – |
| **Fabrik der Baronin** | Nordost-Plateau (80 m), Schlote bis 150 m, Ölsee, Fließbänder | 0–150 m | Tante Lotte: Taucherglocke |
| **Tiefenwerk** | Untergrund unter Hub, Berg und Fabrik: Kristallhöhlen, unterirdischer See, Minenbahn | −25–0 m | – |
| **Wolkenreich** | Himmelsinseln zwischen den Gipfeln | 200–340 m | – |
| **Rostturm (Finale)** | Insel weit im Nordwesten, Turm 300 m, erst spät erreichbar | 0–300 m | – |

Asymmetrie: steile Ostküste mit Fabrik-Klippen, flacher Sumpf-Westen, Fjorde, ein Fluss vom Gletscher durch einen Canyon
in den Glimmersee und weiter ins Moor. Jede Region hat ein eigenes Wahrzeichen, sichtbar über die ganze Insel
(Inseluhr, Riesenglocke, Fabrik-Schlote, Rostturm, Mangroven-Riesenbaum).

## 2. Technik: Nachladen und Leistung

- **Regionen-Zellen** (ca. 160 × 160 m): Gelände + Inhalt pro Zelle als eigene Szene. Geladen werden die Zelle des Spielers und die Nachbarn,
  entladen wird ab ca. 350 m. Unter Tage und in Innenräumen gelten eigene, kleine Zellen.
- **Fernsicht:** ein stark vereinfachtes Modell der ganzen Insel (ca. 6.000 Dreiecke) ist immer sichtbar, damit Berge und Wahrzeichen am Horizont stehen.
  Nebel ab ca. 150 m, Wahrzeichen-Silhouetten bis 600 m.
- **Budget bleibt:** max. 60.000 Dreiecke / 120 Draw Calls pro Bild – geprüft an 60+ Messpunkten über die ganze Welt (Test `kk2_budget` wird erweitert).
- **Download:** Die Web-Datei wächst voraussichtlich von heute einigen MB auf ca. 30–60 MB; Ladebildschirm am Start, danach Nachladen ohne Stopp.
- Gegner und Tiere laufen nur in geladenen Zellen; weit entfernte Zellen schlafen.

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

- **Zahnräder:** ca. 60 (Spec: 44) – je Region 6–10, Hub 4. Tore zwischen Regionen kosten Zahnräder (Spec-Prinzip „~70 %-Regel“).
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

1. **M0 Technik-Probe:** Zellen-Nachladen, Fernsicht, Messung – mit der heutigen Insel + zwei leeren Regionen.
2. **M1 Großform:** komplette Landmasse begehbar (Küsten, Fluss, Canyon, Grobform aller Berge und Höhlen), Wahrzeichen als Silhouetten.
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

- Spec-Säule 2 „Dichte statt Weite (140–160 m)“: wird ersetzt durch „dichte Regionen in einer großen Welt“ – die Dichte-Regel (Aktion in < 8 m) gilt weiter je Region.
- Getrennte Welten mit Toren werden Regionen einer Insel; Tore bleiben als Zahnrad-Schranken zwischen Regionen.
- Zahnrad-Gesamtzahl steigt von 44 auf ca. 60; zwei neue Sammelsachen (Bauplan-Seiten, Glühkristalle).
- Phasen-Disziplin: Hub und Speichern (Spec-Phase 4) kommen in M2, Familie und weitere Welten werden vorgezogen.
