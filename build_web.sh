#!/usr/bin/env bash
# Exportiert den Web-Build nach docs/ (GitHub Pages) und zusätzlich nach docs/trainingsplatz/.
# Der alte Prototyp liegt unverändert unter docs/prototyp/.
# Eine Versionsnummer am index.pck verhindert, dass Browser nach einem Update die alte Version laden.
set -e
GODOT="${GODOT:-godot}"
BUILD_ID="$(date +%Y%m%d%H%M%S)"
sed -i "s|^html/head_include=.*|html/head_include=\"<script>(function(){var v='${BUILD_ID}';var f=window.fetch;window.fetch=function(u,o){if(typeof u==='string'\&\&/\\\\.pck\$/.test(u)){u+='?v='+v;}return f.call(this,u,o);};})();</script>\"|" export_presets.cfg
mkdir -p docs
"$GODOT" --headless --path . --export-release "Web" docs/index.html
sed -i 's|</title>|</title>\n<meta name="claude:search" content="Cogwild – Kurbels Trainingsplatz mit Baukasten-Showroom: 3D-Collectathon-Plattformer im Stil der N64-Klassiker. Rusty der Honigdachs und Pip der Spatz springen, flattern, stampfen Schalter und sammeln Schrauben.">|' docs/index.html
rm -f docs/*.import
mkdir -p docs/trainingsplatz
cp docs/index.* docs/trainingsplatz/
touch docs/.gdignore
echo "Build $BUILD_ID exportiert (docs/ und docs/trainingsplatz/)."
