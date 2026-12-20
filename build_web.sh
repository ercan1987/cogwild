#!/usr/bin/env bash
# Exportiert den Web-Build nach docs/ (GitHub Pages) und hängt eine Versionsnummer an index.pck,
# damit Browser nach einem Update nicht die alte Version aus dem Cache laden.
set -e
GODOT="${GODOT:-godot}"
BUILD_ID="$(date +%Y%m%d%H%M%S)"
sed -i "s|^html/head_include=.*|html/head_include=\"<script>(function(){var v='${BUILD_ID}';var f=window.fetch;window.fetch=function(u,o){if(typeof u==='string'\&\&/\\\\.pck\$/.test(u)){u+='?v='+v;}return f.call(this,u,o);};})();</script>\"|" export_presets.cfg
mkdir -p docs
"$GODOT" --headless --path . --export-release "Web" docs/index.html
sed -i 's|</title>|</title>\n<meta name="claude:search" content="Cogwild – Rusty \& Pip: ein farbenfroher 3D-Collect-a-thon-Plattformer im Browser im Stil der N64-Klassiker. Ein Honigdachs und ein frecher Spatz sammeln goldene Zahnräder, Schrauben und Aufzieh-Roboter, lernen neue Moves und befreien Rustys Bruder Bruno.">|' docs/index.html
rm -f docs/*.import
touch docs/.gdignore
echo "Build $BUILD_ID exportiert."
