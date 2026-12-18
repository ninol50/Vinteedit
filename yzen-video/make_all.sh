#!/bin/bash
# Génère les vidéos de episodes/*.json dans videos/ (+ versions sans voix)
# Usage : VOICES_DIR=/chemin/voix ./make_all.sh [episodes/xx.json ...]
set -e
cd "$(dirname "$0")"; mkdir -p videos/sans-voix
eps=("$@"); [ ${#eps[@]} -eq 0 ] && eps=(episodes/*.json)
for ep in "${eps[@]}"; do
  n=$(basename "$ep" .json); b=build/$n
  python3 build_audio.py "$b" "$ep" >/dev/null
  BUILD=$b OUT=videos/yzen-$n.mp4 node render.js full >/dev/null 2>&1
  ffmpeg -y -v error -i videos/yzen-$n.mp4 -i $b/music.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -shortest videos/sans-voix/yzen-$n.mp4
  echo "$n : $(ffprobe -v error -show_entries format=duration -of csv=p=0 videos/yzen-$n.mp4) s"
done
