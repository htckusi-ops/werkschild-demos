#!/usr/bin/env bash
# Versuche aus dem Video «DVB zerlegt», mit künstlichen Testbildern. Alles entsteht im Ordner «ergebnis».
set -euo pipefail
hier=$(cd "$(dirname "$0")" && pwd); mkdir -p "$hier/ergebnis"; cd "$hier/ergebnis"
ts() { python3 "$hier/tswerk.py" "$@"; }
ff() { ffmpeg -v error -y -nostdin "$@"; }
bilder() { { ffmpeg -hide_banner -nostdin -i "$1" -map 0:v:0 -f null - 2>&1 || true; } | { grep -o 'frame= *[0-9]*' || true; } | tail -1 | tr -dc 0-9 | sed 's/^$/0/'; }
bildcodec=(-r 25 -s 1280x720 -pix_fmt yuv420p -c:v libx264 -preset fast -g 25 -bf 2)

echo "== 1. Ein Programm, ein Multiplex mit drei Programmen"
ff -f lavfi -t 12 -i "mandelbrot=s=480x270:r=25" -f lavfi -t 12 -i "sine=440:r=48000" -map 0:v -map 1:a \
   "${bildcodec[@]}" -b:v 5M -maxrate 6M -bufsize 6M -c:a mp2 -ac 2 -b:a 192k -f mpegts programm.ts
ff -i programm.ts -f lavfi -t 12 -i "testsrc2=s=1280x720:r=25" -f lavfi -t 12 -i "smptehdbars=s=1280x720:r=25" \
   -f lavfi -t 12 -i "sine=440:r=48000" -map 0:v -map 3:a -map 1:v -map 3:a -map 2:v -map 3:a \
   "${bildcodec[@]}" -b:v 4M -maxrate 5M -bufsize 5M -c:a mp2 -ac 2 -b:a 192k \
   -program program_num=1:title=Eins:st=0:st=1 -program program_num=2:title=Zwei:st=2:st=3 -program program_num=3:title=Drei:st=4:st=5 \
   -muxrate 18M -f mpegts multiplex.ts
ts blick multiplex.ts

echo; echo "== 2. Pakete weglassen (verlust_*.ts mit einem Player ansehen)"
for p in 0.02 0.2 2; do echo -n "$p Prozent: "; ts verlust programm.ts "verlust_$p.ts" "$p"; echo -n "   gemessen: "; ts zaehler "verlust_$p.ts"; done

echo; echo "== 3. Das Lehr-Schloss"
ts paket programm.ts 401; ts zu programm.ts zu.ts; ts paket zu.ts 401
ts auf zu.ts falsch.ts falsch; ts auf zu.ts auf.ts
echo "Decodierte Bilder: Original $(bilder programm.ts), verschlossen $(bilder zu.ts), falscher Schlüssel $(bilder falsch.ts), geöffnet $(bilder auf.ts)"
cmp programm.ts auf.ts && echo "Original und geöffnete Datei sind bitgleich"
