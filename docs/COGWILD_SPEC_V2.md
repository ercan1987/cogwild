# Cogwild — Optimierte Design-Spezifikation (v2.0)

## Design-Säulen
1. **Alles hat ein Gesicht:** Wahrzeichen, Gegner, Schalter, Sammelobjekte und Häuser tragen das wiederverwendbare `GooglyEyes.tscn`-Modul (blinzelt alle 2–5 s, verfolgt Spieler).
2. **Dichte statt Weite:** Mindestens 3 sichtbare Interessenpunkte pro Blickfeld. Kompakte Welten (~140–160 m Durchmesser) mit starker Vertikalität.
3. **Bewegung ist die Belohnung:** Sprung-Ketten (Rolle -> Sprung -> Picken -> Flattern) und klare Sichtachsen.
4. **Themenpark mit Wahrzeichen:** Jede Welt hat ein weithin sichtbares Haupt-Wahrzeichen als Kompass.
5. **Humor & Audio als Belohnung:** Jedes Zahnrad endet mit Gag, Jingle (3 s) und Brabbel-Kommentar von Pip oder Stichelei der Baronin von Rost.

## Kern-System: „Werkzeug-Familie“ (v2.0-Optimierung)
- **Spielbare Figur:** Immer **Rusty (Honigdachs)** & **Pip (Spatz im Werkzeugkasten)**.
- **Keine Farb-Schrauben / kein DK64-Backtracking:** Alle 100 Schrauben einer Welt sind sofort einsammelbar.
- **Familien-Progression:** Befreite Familienmitglieder ziehen ins Dorf Kurbelhain (sichtbarer Ausbau des Hubs) und rüsten Rustys Werkzeugkasten permanent auf:
  - **Bruno (Welt 1):** Ramm-Faust (Felsen sprengen, graben, schwere Kurbeln) + Pip-Schleuder (ferne Schalter).
  - **Oma Rosi (Welt 2):** Garn-Enterhaken (Ösen/Seilschwung) + Pip-Gleitkappe (langer Gleitflug).
  - **Mira (Welt 3):** Federschuhe (Wandsprung, Turbo-Sprint) + Pip-Solo-Schlüpfen (enge Röhren).
  - **Tante Lotte (Welt 4):** Taucherglocke (unbegrenzte Luft, Strömungen nutzen).
- **Schrott-Schamane Bolzo:** Keine aufwendigen Voll-Verwandlungen. Tauscht **Uhrwerk-Schlüssel** (5 pro Welt) gegen Komfort-Upgrades (Roboter-Piepser, Schrauben-Magnet, Cosmetics).

## Sammel-Ökonomie (Mathematisch bereinigt, ~70%-Regel)
- **Pro Welt:** 10 Goldene Zahnräder, 100 Schrauben (universell), 5 Aufzieh-Roboter (= 1 Zahnrad), 2 Leere Öldosen, 5 Uhrwerk-Schlüssel.
- **Hub Kurbelhain:** 4 Zahnräder (Tutorial, Inseluhr-Spitze, 2 Geheimnisse), 100 Schrauben, 2 Öldosen.
- **Gesundheit:** Start `5 Segmente`. Je `2 Öldosen` = `+1 Segment` (bei 4 Welten + Hub = 10 Öldosen = exakt `10 Segmente` Max).
- **Tor-Kosten (4-Welten-Release-Scope; später auf 6 Welten skalierbar):**
  - Welt 1 (Klapperklippen): 1 Zahnrad / 0 Schrauben
  - Welt 2 (Tick-Tack-Moor): 5 Zahnräder / 60 Schrauben
  - Welt 3 (Bimmelberg): 13 Zahnräder / 160 Schrauben
  - Welt 4 (Fabrik der Baronin): 22 Zahnräder / 270 Schrauben
  - Finale (Rostturm): 31 Zahnräder / 360 Schrauben (von 44 / 500 gesamt ≈ 70 %)

## Welt 1: Klapperklippen (Vertical Slice, ~160 × 160 m)
- **Wahrzeichen:** Leuchtturm im Osten (Muschelhafen).
- **7 Zonen als Rundkurs:**
  1. Ankunftsstrand (Süd): Uhrwerk-Boot, Kurbel-Hügel (Stampfer, Tauchen), Bonus-Fass.
  2. Muschelhafen (Ost): Bürgermeister Muschel, Leuchtturm, Sandburg-Boss-Arena, Krabben-Kanonen.
  3. Windmühlenhügel (Nordost): Terrassen, drehende Windmühlenflügel, Möwen-Drohnen.
  4. Steilklippe (Nord): Simse, Windböen, Kurbel-Hügel (Muttern-Spucker), 3 Zielscheiben.
  5. Tiefer See (West): Versunkenes Wrack, Luftblasen, Seegras-Labyrinth.
  6. Brunos Wiese (Südwest): Brunos Käfig (Vorhängeschloss per Stampfer öffnen -> schaltet Ramm-Faust frei), Buddel-Pads, Spring-Pad zur schwebenden Insel.
  7. Gezeitenhöhle (Mitte/unter Klippe): Abkürzung See <-> Hafen, Felsen per Ramm-Faust sprengbar.
- **10 Zahnräder (Logik-bereinigt):**
  1. Windmühlen-Gipfel (Plattform-Timing)
  2. Roboter-Rettung (alle 5 Aufzieh-Roboter der Insel)
  3. Bonus-Fass (12 Rädchen in 30 s)
  4. Wrack-Truhe (durch Wrack tauchen, Truhe per Unterwasser-Torpedo-Stoß öffnen)
  5. Schatzkarte (Muschels Karte -> mit Ramm-Faust/Graben am richtigen X von 5 buddeln)
  6. Schwebende Insel (Spring-Pad + Flattern über Wolkenpfad)
  7. Zielscheiben (3 Scheiben mit Muttern-Spucker treffen -> via `LogicCounter`)
  8. Boss: Kapitän Rostzange (3 Phasen in Sandburg-Arena; Stampfer auf Panzer wenn Scheren im Sand)
  9. Käferplage (5 Rostkäfer aus Muschels Vorgarten vertreiben -> via `LogicCounter`)
  10. Leuchtturm-Licht (Ramm-Faust dreht Kurbel unten voll auf -> zeitkritischer Turbo-Aufstieg per Rolle/Sprung zur Linse)

## Umsetzungsplan (Vertical Slice zuerst)
- **Phase 1 — Game Feel & Tech-Proof:** `trainingsplatz.tscn` mit finaler StateMachine, `MovementConfig`, höhenstabiler Kamera, Drop Shadow, Gamepad + Maus/WASD, Debug-Overlay & Web-Export-Test.
- **Phase 2 — Baukasten & Rusty/Pip:** Low-Poly Rusty & Pip (800–1.500 Tris, 10 Kern-Animationen), `GooglyEyes.tscn`, ~25 modulare Level-Bausteine, `LogicCounter`, `ScrewPath`.
- **Phase 3 — Vertical Slice (Klapperklippen):** Komplett spielbare Welt 1 inkl. Boss & Playtest.
- **Phase 4 — Hub Kurbelhain & Save-System:** Tutorial-Garten, Dorf mit Inseluhr, Bolzo, Save/Load, Übergang Hub <-> Welt 1.
- **Phase 5 — Polish & Demo-Launch:** Musik-Zonen, Brabbel-Stimmen, Hitstop/Juice, Settings, Itch.io-Demo.