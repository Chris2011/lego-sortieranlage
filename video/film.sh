#!/usr/bin/env bash
# Rendert die Filme neu: erst 3D ohne Text, dann Text auf Deutsch und Englisch.
# Aufruf im Ordner video: bash film.sh [Anlage|Turm] [nur-text]
set -e
W=${1:-Anlage}; k=$(echo "$W" | tr AT at); B=${BUENDEL:-buendel}; F=film3d-$k.mp4; Z=../anlage-mit-arm/lego-sortieranlage; [ "$W" = Turm ] && Z=../out/lego-sortierturm
r() { npx remotion render "$B" "$@" --log=error; }
npx remotion bundle src/index.jsx --out-dir "$B" --log=error
[ "$2" = nur-text ] || { r "${W}3D" "public/$F" --concurrency=${KERNE:-2} --jpeg-quality=95 --crf=14; cp "public/$F" "$B/public/"; }
for s in de en; do r "$W-$s" "$Z-$s.mp4" --concurrency=4 --jpeg-quality=92 --crf=19; echo "$Z $s fertig"; done
