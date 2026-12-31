# Ein Funksignal sichtbar machen

Warum verträgt Satellitenfernsehen viel Rauschen, das Kabel aber nur wenig?

## So geht es

    python3 funksignal.py qpsk             4 Punkte
    python3 funksignal.py 8psk             8 Punkte
    python3 funksignal.py 256qam           256 Punkte
    python3 funksignal.py vergleich        alle drei beim gleichen Rauschen
    python3 funksignal.py tabelle          nur Zahlen

Mit `--von 35 --bis 12` legen Sie das Rauschen fest, mit `--dauer 10` die Länge. `--bild` schreibt nur ein PNG.

## Was dabei herauskommt

Ein Film mit drei Ansichten: links die Punkte, rechts oben die Welle, darunter das Spektrum. Falsch gelesene Zeichen sind rote Kreuze. Anteil falscher Zeichen, ohne Fehlerschutz:

| Signal über Rauschen | 4 Punkte | 8 Punkte | 256 Punkte |
|---|---|---|---|
| 28 dB | 0,0 % | 0,0 % | 1,2 % |
| 20 dB | 0,0 % | 0,0 % | 45 % |
| 12 dB | 0,0 % | 3,1 % | 86 % |
| 8 dB | 1,1 % | 17 % | 93 % |

## Wie es funktioniert

1. **Zeichen wählen.** Jedes Zeichen ist ein Punkt in einer Ebene. Der Abstand zur Mitte ist die Stärke der Welle, der Winkel ihre Phase. Bei 4 Punkten trägt ein Zeichen 2 Bit, bei 8 Punkten 3, bei 256 Punkten 8.
2. **Rauschen dazugeben.** Jeder Punkt wird zufällig etwas verschoben. 12 dB heisst: Das Signal hat rund 16-mal so viel Leistung wie das Rauschen.
3. **Lesen wie ein Empfänger.** Es gilt der nächstgelegene erlaubte Punkt. Je enger die Punkte liegen, desto öfter ist es der falsche.
4. **Welle und Spektrum zeichnen.** Das Spektrum zeigt die Leistung über der Frequenz. Der rote Strich ist der Abstand zum Rauschen.
5. **Film ausgeben.** Die Einzelbilder gehen direkt an FFmpeg.

## Dateien

| Datei | Zweck |
|---|---|
| `funksignal.py` | rechnet und zeichnet, schreibt in den aktuellen Ordner |

## Voraussetzungen

FFmpeg, Python ab 3.10 mit `numpy` und `Pillow`:

    sudo apt install ffmpeg python3-numpy python3-pil

## Grenzen

- Ein echter Sender schickt Fehlerschutz mit, der viele Fehler repariert. Hier fehlt er absichtlich.
- Echos, Verzerrungen und die echte Zuordnung der Bit zu den Punkten sind weggelassen.
- Die Welle ist stark verlangsamt. In Wirklichkeit passen viel mehr Schwingungen in ein Zeichen.
