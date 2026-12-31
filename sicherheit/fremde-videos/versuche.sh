#!/usr/bin/env bash
# Versuche aus dem Video «Fremde Videos sicher übernehmen»: Was überlebt «neu verpacken», was überlebt «neu codieren»?
# Alle Dateien entstehen hier selbst. Versteckt werden nur kurze Texte, kein Schadcode.
set -euo pipefail
hier=$(cd "$(dirname "$0")" && pwd); mkdir -p "$hier/ergebnis"; cd "$hier/ergebnis"
ff() { ffmpeg -v error -y -nostdin "$@"; }
hat() { if grep -qa -e "$2" "$1"; then echo drin; else echo weg; fi; }
bild() { ffmpeg -v error -nostdin -i "$1" -map 0:v:0 -c copy -f md5 - | cut -c5-13; }
zeige() { echo "  $1: Archiv $(hat "$2" ZETTEL-IM-ANHANG), Notiz $(hat "$2" NOTIZ-IM-KOPF), Bilddaten $(bild "$2")"; }
nur_bild_ton=(-map 0:v:0 -map 0:a:0 -map_metadata -1)
neu=(-c:v libx264 -c:a pcm_s16le)

echo "== 1. Ein Video, das zugleich ein ZIP-Archiv ist"
ff -f lavfi -i testsrc2=s=640x360:r=25:d=3 -f lavfi -i "sine=440:r=48000:d=3" "${neu[@]}" -metadata comment="NOTIZ-IM-KOPF" video.mov
printf 'ZETTEL-IM-ANHANG' > zettel.txt
python3 -c "import zipfile; zipfile.ZipFile('zettel.zip','w').write('zettel.txt')"
cat video.mov zettel.zip > doppelt.mov
zeige "Original               " doppelt.mov
ff -i doppelt.mov -c copy verpackt.mov;                         zeige "neu verpackt           " verpackt.mov
ff -i doppelt.mov "${nur_bild_ton[@]}" -c copy sauber.mov;      zeige "verpackt, ohne Notizen " sauber.mov
ff -i doppelt.mov "${nur_bild_ton[@]}" "${neu[@]}" codiert.mov; zeige "neu codiert            " codiert.mov

echo; echo "== 2. Anhang in einer MKV-Datei"
ff -i video.mov -c copy -attach zettel.txt -metadata:s:t mimetype=text/plain anhang.mkv
ff -i anhang.mkv -map 0 -c copy alles.mkv; ff -i anhang.mkv "${nur_bild_ton[@]}" -c copy auswahl.mkv
echo "  alle Spuren übernommen: $(hat alles.mkv ZETTEL-IM-ANHANG)"; echo "  nur Bild und Ton:       $(hat auswahl.mkv ZETTEL-IM-ANHANG)"

echo; echo "== 3. Kein Video, nur so benannt"
printf 'Kein Video, nur Text' > film.mp4
if ff -i film.mp4 -c copy film.mov 2>/dev/null; then echo "  angenommen"; else echo "  abgewiesen"; fi

echo; echo "== 4. Text im Ton"
ton() { python3 "$hier/ton.py" "$@"; }
ff -i video.mov -vn -c:a pcm_s16le ton.wav; ton rein ton.wav botschaft.wav
ff -i botschaft.wav -c copy b_verpackt.wav; ff -i botschaft.wav -c:a aac b.m4a; ff -i b.m4a -c:a pcm_s16le b_codiert.wav; ff -i botschaft.wav -af volume=-0.5dB b_leiser.wav
echo "  Original:     $(ton raus botschaft.wav)"; echo "  neu verpackt: $(ton raus b_verpackt.wav)"; echo "  neu codiert:  $(ton raus b_codiert.wav)"; echo "  0,5 dB leiser: $(ton raus b_leiser.wav)"

echo; echo "== 5. Eine Abspielliste, die sich als Video ausgibt"
ff -i video.mov -map 0:v -c copy -f hls -hls_time 10 -hls_segment_filename eigen_%d.ts liste.m3u8
if ff -i liste.m3u8 -c copy l1.mov 2>/dev/null; then echo "  ohne Vorgabe:       geöffnet, die Liste hat eine weitere Datei nachgeladen"; else echo "  ohne Vorgabe:       abgewiesen"; fi
if ff -f mov -i liste.m3u8 -c copy l2.mov 2>/dev/null; then echo "  Format fest «mov»:  geöffnet"; else echo "  Format fest «mov»:  abgewiesen"; fi
