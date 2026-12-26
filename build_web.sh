#!/usr/bin/env bash
# Exportiert den Web-Build nach docs/ (GitHub Pages) und zusätzlich nach docs/trainingsplatz/, docs/probe/ (Moorprobe M0), die Figurenbühnen, docs/grafik/ (Grafikprobe) und docs/welt1/ (Welt 1 im neuen Look).
# Der alte Prototyp liegt unverändert unter docs/prototyp/.
# Eine Versionsnummer am index.pck verhindert, dass Browser nach einem Update die alte Version laden.
set -e
GODOT="${GODOT:-godot}"
BUILD_ID="$(date +%Y%m%d%H%M%S)"
# head_include aus tools/web/head_include.html (Touch-Gesten aus, Vollbild beim ersten Tippen, Web-App, Versionsnummer am .pck)
python3 - "$BUILD_ID" <<'PY'
import re, sys
head = open("tools/web/head_include.html").read().replace("__BUILD__", sys.argv[1]).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "")
cfg = open("export_presets.cfg").read()
cfg = re.sub(r'^html/head_include=.*$', lambda m: 'html/head_include="' + head + '"', cfg, flags=re.M)
open("export_presets.cfg", "w").write(cfg)
PY
mkdir -p docs
rm -rf .godot/exported   # sonst landen veraltete, zwischengespeicherte Szenen im Build
"$GODOT" --headless --path . --export-release "Web" docs/index.html
sed -i 's|</title>|</title>\n<meta name="claude:search" content="Cogwild – Welt 1 Klapperklippen: 3D-Collectathon-Plattformer im Stil der N64-Klassiker. Marlo der Otter und Odette die Papageiendame sammeln Goldene Zahnräder, tauchen zum Wrack und klettern auf den Leuchtturm.">|' docs/index.html
rm -f docs/*.import
mkdir -p docs/trainingsplatz docs/probe docs/marlo docs/odette docs/helden docs/grafik docs/welt1
cp docs/index.* docs/trainingsplatz/
cp docs/index.* docs/probe/
cp docs/index.* docs/marlo/
cp docs/index.* docs/odette/
cp docs/index.* docs/helden/
cp docs/index.* docs/grafik/
cp docs/index.* docs/welt1/
# Web-App-Manifest: auf dem Handy „Zum Startbildschirm“ -> startet im Vollbild und quer (auch iPhone)
for d in docs docs/trainingsplatz docs/probe docs/marlo docs/odette docs/helden docs/grafik docs/welt1; do
cat > "$d/manifest.webmanifest" <<'JSON'
{"name": "Cogwild", "short_name": "Cogwild", "start_url": "./", "display": "fullscreen", "orientation": "landscape",
 "background_color": "#1e1828", "theme_color": "#1e1828",
 "icons": [{"src": "index.icon.png", "sizes": "256x256", "type": "image/png"}, {"src": "index.apple-touch-icon.png", "sizes": "180x180", "type": "image/png"}]}
JSON
done
touch docs/.gdignore
echo "Build $BUILD_ID exportiert (docs/, docs/trainingsplatz/, docs/probe/, docs/marlo/, docs/odette/, docs/helden/, docs/grafik/ und docs/welt1/)."
