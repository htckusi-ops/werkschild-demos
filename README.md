# WerkSchild-Demos

Skripte aus den Videos des Kanals [WerkSchild](https://www.youtube.com/@WerkSchild) zum Nachmachen. Die Ordner sind nach **Themen** sortiert.

*Scripts from the WerkSchild videos, sorted by topic. Descriptions are in German.*

## Themen

| Ordner | Was du damit ausprobieren kannst |
|---|---|
| [`fernsehtechnik/transportstrom`](fernsehtechnik/transportstrom) | Programme zu einem Multiplex mischen, Pakete verlieren, ein Lehr-Schloss anbringen |
| [`fernsehtechnik/codec-vergleich`](fernsehtechnik/codec-vergleich) | MPEG-2, H.264 und HEVC bei gleicher Datenmenge vergleichen, Klötzchen vergrössern |
| [`fernsehtechnik/funksignal`](fernsehtechnik/funksignal) | Film eines Funksignals: Punkte, Welle und Spektrum bei steigendem Rauschen |
| [`heimnetz/sonos-s1-samba`](heimnetz/sonos-s1-samba) | Alte Sonos-Lautsprecher am NAS, ohne SMB1 für das ganze NAS (Konfiguration, kein Skript) |
| [`sicherheit/fremde-videos`](sicherheit/fremde-videos) | Was überlebt in einer Videodatei «neu verpacken», was «neu codieren»? |

## Vom Video zum Ordner

| Video | Ordner |
|---|---|
| DVB zerlegt | `fernsehtechnik/transportstrom`, `fernsehtechnik/codec-vergleich`, `fernsehtechnik/funksignal` |
| Fremde Videos sicher übernehmen | `sicherheit/fremde-videos` |
| Ein eigener Samba nur für Sonos S1 (in Arbeit) | `heimnetz/sonos-s1-samba` |

## Loslegen

    git clone https://github.com/htckusi-ops/werkschild-demos.git
    cd werkschild-demos/fernsehtechnik/funksignal
    python3 funksignal.py vergleich

Oder oben auf der Seite «Code» und «Download ZIP» wählen. Jeder Ordner hat eine eigene Anleitung mit den nötigen Programmen.

## Gut zu wissen

- Die Testdateien entstehen beim Ausführen. Es liegt kein fremdes Filmmaterial und kein Schadcode bei.
- Geprüft unter Linux mit FFmpeg 8.0.1 und Python 3.14.
- WerkSchild ist ein privates Versuchsfeld, keine Firma.
- Wie die Ordner aufgebaut sind, steht in [`STRUKTUR.md`](STRUKTUR.md).

Lizenz: [MIT](LICENSE). Ohne Gewähr, Ausführen auf eigene Verantwortung.
