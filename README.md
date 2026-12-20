# Cogwild – Rusty & Pip

Ein farbenfroher **3D-Collect-a-thon-Plattformer** in Godot 4.8 (HTML5), inspiriert von den N64-Klassikern von Rareware (Banjo-Kazooie, Donkey Kong 64). Figuren, Welt, Musik, Sounds und Grafik sind komplett eigenständig.

**Jetzt im Browser spielen:** https://ercan1987.github.io/cogwild/

## Die Geschichte
Die Baronin von Rost hat die goldenen Zahnräder der Großen Inseluhr gestohlen. Bleibt die Uhr stehen, rostet die ganze Insel ein. Der Honigdachs **Rusty** und der freche Blechflügel-Spatz **Pip** (immer in Rustys Werkzeugkasten-Rucksack) holen sie zurück. Unterwegs befreien sie Rustys Familie, die mitspielen kann. Pip begleitet dabei jedes Familienmitglied.

## Spielprinzip
| Banjo-Kazooie | Cogwild |
|---|---|
| Jiggies | **Goldene Zahnräder**: öffnen Uhrwerk-Tore zu neuen Welten |
| Noten | **Schrauben**: öffnen Schrauben-Tore |
| Jinjos | **Aufzieh-Roboter**: 5 pro Welt, alle gerettet = Zahnrad |
| Honigwaben | **Ölkännchen**: Energie (Zahnrad-Segmente) |
| Eier | **Muttern**: Pip spuckt sie als Munition |
| Bottles lehrt Moves | **Opa Kurbel** (Schildkröte mit Aufziehschlüssel) |

**DK64-Elemente:** mehrere spielbare Familienmitglieder, farbige Schrauben pro Figur (gelb = Rusty, blau = Bruno), Figuren-Pads (Spring-Pad nur für Rusty, Buddel-Pad nur für Bruno), Tausch-Fässer, Bonus-Fass-Minispiel, Felsen nur für Bruno und ein spielbarer Retro-Automat (*Bolt Blaster*).

## Inhalt des Prototyps
- **Kurbelhain** (Hub): Rustys Gießkannen-Haus, Tutorial mit Opa Kurbel, Spielautomat, Uhrwerk-Tor, Schrauben-Tor und Rostturm
- **Klapperklippen** (Welt 1): Windmühle, Steilklippe, tiefer See, schwebende Insel, Strand mit Sandburg, Bürgermeister Muschel, Brunos Käfig. 10 Zahnräder, 100 Schrauben, 5 Roboter
- Moves: Springen, Krallenhieb, Rolle, Picken, Flattern, Salto-Sprung, Bohrer-Stampfer, Tauchen, Muttern-Spucker
- Brabbel-Dialoge mit animierten 3D-Porträts, dynamische Musik (wechselt nahtlos unter Wasser), Speichern im Browser

## Steuerung
| Aktion | Tastatur | Gamepad |
|---|---|---|
| Laufen | WASD / Pfeile | linker Stick |
| Springen (halten = Flattern) | Leertaste | A |
| Angriff / Rolle / Picken | J / Linksklick | X |
| Ducken (+ Springen = Salto, in der Luft = Stampfer) | Shift / C | Trigger |
| Muttern spucken | K / Rechtsklick | Y |
| Reden / Benutzen | F / Enter | B |
| Kamera | Q / E, Maus | rechter Stick |
| Pause | Esc / P | Start |

## Entwickeln
- Godot **4.8** (GL Compatibility) öffnen, Projektordner laden.
- Web-Build: `GODOT=/pfad/zu/godot ./build_web.sh` → exportiert nach `docs/` (GitHub Pages).
- Musik & Sounds neu erzeugen: `python3 tools/gen_audio.py` (numpy, scipy, ffmpeg).
- Automatischer Testlauf mit Screenshots: `godot --path . -- --test=autotest`

## Rechtliches
Mechaniken und Genre sind nicht geschützt. Es werden **keine** Namen, Figuren, Grafiken, Musik oder Sounds von Rare oder Nintendo verwendet. Schrift: *Lilita One* (SIL Open Font License, siehe `assets/fonts/OFL.txt`).
