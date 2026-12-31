# Fremde Videos sicher übernehmen

Was überlebt in einer Videodatei «neu verpacken», und was überlebt «neu codieren»?

## So geht es

    ./versuche.sh

## Was dabei herauskommt

- Ein angehängtes Archiv verschwindet schon beim neu Verpacken, eine Notiz im Dateikopf erst, wenn man sie ausdrücklich weglässt.
- Text, der in den Tondaten selbst steckt, übersteht das neu Verpacken. Erst neu Codieren entfernt ihn.
- Eine Abspielliste, die sich als Video ausgibt, lädt ohne feste Formatvorgabe weitere Dateien nach.

## Wie es funktioniert

1. Das Skript erzeugt ein Testvideo und hängt ein ZIP-Archiv mit einem kurzen Text an.
2. Es verpackt und codiert die Datei neu und sucht danach jedes Mal den Text.
3. Dasselbe folgt mit einem Anhang in einer MKV-Datei, mit einer falsch benannten Datei, mit einem Text im Ton und mit einer Abspielliste.

## Dateien

| Datei | Zweck |
|---|---|
| `versuche.sh` | alle Versuche, schreibt nach `ergebnis/` |
| `ton.py` | schreibt einen festen kurzen Text in einen Ton und liest ihn wieder |

## Voraussetzungen

Linux, FFmpeg mit libx264, Python ab 3.10:

    sudo apt install ffmpeg

## Grenzen

- Es ist **kein Schadcode** dabei. Versteckt werden nur Texte wie «ZETTEL-IM-ANHANG».
- Ein Virenscanner kann `doppelt.mov` trotzdem melden, weil die Datei zugleich Video und ZIP-Archiv ist. Bitte nicht auf fremden Systemen ausprobieren.
- Neu codieren ersetzt weder Updates noch einen abgeschotteten Rechner. Auch das Programm, das die Datei öffnet, kann Lücken haben.
