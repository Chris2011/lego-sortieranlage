#!/usr/bin/env bash
# Rendert den Film neu: erst 3D ohne Text, dann Text auf Deutsch und Englisch.
# Aufruf im Ordner video: bash film.sh [nur-text]
set -e
B=${BUENDEL:-buendel}; F=film3d-anlage.mp4; Z=lego-sortieranlage
r() { npx remotion render "$B" "$@" --log=error; }
npx remotion bundle src/index.jsx --out-dir "$B" --log=error
[ "$1" = nur-text ] || { r Anlage3D "public/$F" --concurrency=${KERNE:-2} --jpeg-quality=95 --crf=14; cp "public/$F" "$B/public/"; }
for s in de en; do r "Anlage-$s" "../out/$Z-$s.mp4" --concurrency=4 --jpeg-quality=92 --crf=19; echo "$Z $s fertig"; done
