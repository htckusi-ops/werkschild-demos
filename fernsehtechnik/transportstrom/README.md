# Transportstrom zerlegen

Wie fahren mehrere Fernsehprogramme in einem einzigen Datenstrom, und was passiert, wenn Pakete fehlen?

## So geht es

    ./versuche.sh                          alle Versuche nacheinander
    python3 tswerk.py                      Hilfe zu den einzelnen Werkzeugen
    python3 tswerk.py blick DATEI.ts       eine eigene Aufnahme ansehen
    python3 tswerk.py zaehler DATEI.ts     fehlende Pakete suchen

## Was dabei herauskommt

- Ein Multiplex mit drei Programmen und seinem Inhaltsverzeichnis.
- Drei Fassungen mit fehlenden Paketen. Der Zähler meldet bei wenigen Verlusten gleich viele Sprünge wie fehlende Pakete, bei vielen etwas weniger (geprüft: 5 zu 5, 97 zu 97, 863 zu 884).
- Eine verschlossene Fassung: 0 von 300 Bildern lesbar. Mit dem richtigen Schlüssel sind es wieder 300, und die Datei ist bitgleich.

## Wie es funktioniert

1. FFmpeg erzeugt Testbilder und Töne und mischt sie zu einem Strom aus Paketen von je 188 Byte.
2. `tswerk.py` liest den Kopf jedes Pakets: Startzeichen, Adresse (PID), Schloss-Zeichen und Zähler.
3. Für den Verlust lässt es zufällig Bildpakete weg. Der Zähler jeder Adresse läuft von 0 bis 15, eine Lücke fällt darum auf. Messgeräte prüfen dasselbe unter dem Namen `Continuity_count_error` ([ETSI TR 101 290](https://www.etsi.org/deliver/etsi_tr/101200_101299/101290/01.04.01_60/tr_101290v010401p.pdf)).
4. Das Schloss verschlüsselt nur den Inhalt der Pakete. Die Adresse bleibt lesbar, sonst fände der Empfänger sein Programm nicht.

## Dateien

| Datei | Zweck |
|---|---|
| `versuche.sh` | alle Versuche, schreibt nach `ergebnis/` |
| `tswerk.py` | ansehen, Pakete weglassen, Sprünge zählen, schliessen und öffnen |

## Voraussetzungen

Linux, FFmpeg mit libx264, Python ab 3.10 mit `cryptography`:

    sudo apt install ffmpeg python3-cryptography

## Grenzen

- Das Schloss ist ein **Lehrmodell**. Es öffnet nur, was es selbst verschlossen hat, und ist nicht das Verfahren eines Senders. Für echten Schutz taugt es nicht, denn der Schlüssel steht im Programm.
- Es werden nur Tabellen gelesen, die in ein einzelnes Paket passen.
- Fehlen direkt nacheinander mehrere Pakete, zählt das als ein Sprung.
