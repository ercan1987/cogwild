#!/usr/bin/env bash
# Exportiert den Web-Build nach docs/ (GitHub Pages) und legt die Unterseiten an: docs/trainingsplatz/, docs/probe/ (Moorprobe M0),
# die Figurenbühnen, docs/grafik/ (Grafikprobe), docs/welt1/ (Welt 1 im neuen Look) und docs/berg/ (Klapperklippen 3.0 – der Berg).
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
# Unterseiten (das Level wählt src/core/boot.gd nach der Adresse): Sie enthalten nur eine kleine index.html, die Spiel und Daten
# aus dem Hauptordner lädt (<base href="../">). So liegt der große Export nur einmal auf dem Server statt einmal je Unterseite.
SEITEN="trainingsplatz probe marlo odette helden grafik welt1 berg flug"
for s in $SEITEN; do
mkdir -p "docs/$s"
rm -f "docs/$s"/index.*
sed -e 's|<head>|<head>\n<base href="../">|' -e "s|href=\"manifest.webmanifest\"|href=\"$s/manifest.webmanifest\"|" docs/index.html > "docs/$s/index.html"
grep -q '<base href="../">' "docs/$s/index.html" || { echo "Unterseite $s: <base> fehlt"; exit 1; }
done
# Web-App-Manifest: auf dem Handy „Zum Startbildschirm“ -> startet im Vollbild und quer (auch iPhone)
for d in docs $(for s in $SEITEN; do echo "docs/$s"; done); do
if [ "$d" = docs ]; then icons=""; else icons="../"; fi
cat > "$d/manifest.webmanifest" <<JSON
{"name": "Cogwild", "short_name": "Cogwild", "start_url": "./", "display": "fullscreen", "orientation": "landscape",
 "background_color": "#1e1828", "theme_color": "#1e1828",
 "icons": [{"src": "${icons}index.icon.png", "sizes": "256x256", "type": "image/png"}, {"src": "${icons}index.apple-touch-icon.png", "sizes": "180x180", "type": "image/png"}]}
JSON
done
touch docs/.gdignore
echo "Build $BUILD_ID exportiert (docs/ und die Unterseiten: $SEITEN)."
