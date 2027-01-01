# Codecs vergleichen

Wie viel Bild bleibt bei gleicher Datenmenge übrig: MPEG-2, H.264 oder HEVC?

## So geht es

    ./codecs.sh mein-video.mp4                 die ersten 2 Sekunden
    ./codecs.sh mein-video.mp4 30              ab Sekunde 30
    ./codecs.sh mein-video.mp4 30 592 312      andere Stelle vergrössern (Bildpunkte von links und oben)

## Was dabei herauskommt

- Eine Tabelle mit tatsächlicher Datenrate und gemessener Qualität bei 4, 8 und 12 Mbit/s.
- `ergebnis/lupe.png`: derselbe kleine Ausschnitt viermal, stark vergrössert: Original, MPEG-2, H.264, HEVC.

Im Video war es ein Wasserfall. MPEG-2 brauchte dort rund 8 Mbit/s für die Qualität, die HEVC mit rund 4 Mbit/s erreichte. Zum Nachmachen: Video «Pwll Uffern» (CC0, Wikimedia Commons), `./codecs.sh Pwll_Uffern_Video_Afon_Pysgotwr.webm 0.3`. Mit deinem Video fallen die Zahlen anders aus.

## Wie es funktioniert

1. Das Video wird auf 1280 × 720 mit 25 Bildern umgerechnet und unkomprimiert abgelegt. Das ist die Vorlage.
2. Jeder Codec bekommt dieselbe Datenmenge.
3. Die Qualität wird Bild für Bild gegen die Vorlage gerechnet (PSNR in Dezibel, höher ist näher am Original).
4. Für die Lupe wird aus einem Bild ein Ausschnitt von 96 × 96 Bildpunkten ohne Glätten fünffach vergrössert. So bleiben die Klötzchen sichtbar.

## Dateien

| Datei | Zweck |
|---|---|
| `codecs.sh` | Vergleich und Lupe, schreibt nach `ergebnis/` |

## Voraussetzungen

Linux, FFmpeg mit libx264 und libx265:

    sudo apt install ffmpeg

## Grenzen

- Am meisten sieht man bei viel Bewegung, zum Beispiel Wasser oder Laub.
- PSNR ist ein Rechenwert und ersetzt das Auge nicht.
- Zwei Sekunden sind wenig, und die Encoder der Sender arbeiten anders. Das Ergebnis zeigt die Richtung, keine allgemeingültige Zahl.
