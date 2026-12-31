#!/usr/bin/env bash
# Codec-Vergleich aus dem Video «DVB zerlegt»:  ./codecs.sh VIDEO [STARTSEKUNDE] [X Y]   (2 Sekunden, 1280 x 720)
# Am aussagekräftigsten mit eigenem Material mit viel Bewegung, zum Beispiel Wasser.
# PSNR ist ein Rechenwert in Dezibel, höher ist näher am Original. Er ersetzt das Auge nicht.
set -euo pipefail
[ $# -ge 1 ] || { sed -n '2,4p' "$0"; exit 1; }
hier=$(cd "$(dirname "$0")" && pwd); quelle=$(realpath "$1"); mkdir -p "$hier/ergebnis"; cd "$hier/ergebnis"
ff() { ffmpeg -v error -y -nostdin "$@"; }
ff -ss "${2:-0}" -t 2 -i "$quelle" -an -vf "scale=1280:720,fps=25,setsar=1" -pix_fmt yuv420p original.y4m
printf '%-8s %10s %12s %8s\n' Codec Vorgabe Tatsächlich PSNR
for k in 4000 8000 12000; do for c in mpeg2 h264 hevc; do
  case $c in
    mpeg2) o=(-c:v mpeg2video -b:v ${k}k -maxrate ${k}k -bufsize ${k}k -g 15 -bf 2 -mbd rd -trellis 2);;
    h264)  o=(-c:v libx264 -preset slow -b:v ${k}k -maxrate ${k}k -bufsize ${k}k -g 30);;
    hevc)  o=(-c:v libx265 -preset medium -x265-params "bitrate=$k:vbv-maxrate=$k:vbv-bufsize=$k:keyint=30:log-level=error");;
  esac
  ff -i original.y4m "${o[@]}" $c$k.mkv
  # settb/setpts: beide Seiten nach Bildnummer ausrichten, sonst vergleicht der Filter versetzte Bilder
  p=$(ffmpeg -hide_banner -nostdin -i $c$k.mkv -i original.y4m -lavfi "[0:v]settb=1/25,setpts=N[a];[1:v]settb=1/25,setpts=N[b];[a][b]psnr" -f null - 2>&1 | grep -o ' y:[0-9.]*' | tail -1 | cut -d: -f2)
  printf '%-8s %7s k %9s k %5.1f dB\n' $c $k $(( $(stat -c %s $c$k.mkv) * 8 / 2000 )) "$p"
done; done

# Vergrösserung: je ein Bild aufhellen, 96 x 96 Bildpunkte ausschneiden, ohne Glätten fünffach vergrössern
x=${3:-592}; y=${4:-312}; nr=25; bilder=()
for d in original.y4m mpeg24000.mkv h2644000.mkv hevc4000.mkv; do
  ff -i "$d" -vf "select=eq(n\\,$nr),crop=96:96:$x:$y,eq=brightness=0.05:contrast=1.1,scale=480:480:flags=neighbor" -frames:v 1 "lupe_$d.png"; bilder+=(-i "lupe_$d.png")
done
ff "${bilder[@]}" -filter_complex hstack=inputs=4 -frames:v 1 lupe.png
echo "ergebnis/lupe.png: Original, MPEG-2, H.264, HEVC mit je rund 4 Mbit/s. Andere Stelle: $(basename "$0") VIDEO START X Y"
