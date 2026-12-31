# Aufbau dieses Repos

Diese Regeln gelten für jeden neuen Ordner.

## Ordner

    thema/versuch/
        README.md      Anleitung
        versuche.sh    alles in einem Durchgang, wenn es mehrere Schritte gibt
        werkzeug.py    einzelne Werkzeuge

- **Nach Thema, nie nach Folge.** Folgen können neu nummeriert werden, ein Link in einem Video lässt sich nicht mehr ändern. Welches Video zu welchem Ordner gehört, steht nur im README der obersten Ebene.
- **Genau zwei Ebenen:** Thema, dann Versuch. Ein Thema entsteht erst mit seinem ersten Versuch, leere Ordner gibt es nicht.
- **Ein Ordner, eine Frage.** Passt der Zweck nicht in einen Satz, sind es zwei Versuche.
- **Namen** klein, mit Bindestrich, ohne Umlaute und Leerzeichen.
- **Pfade bleiben.** Ein veröffentlichter Ordner wird nicht umbenannt. Muss es sein, bleibt am alten Ort ein README mit dem neuen Pfad.

| Thema | Gehört hinein |
|---|---|
| `fernsehtechnik` | Übertragung, Codecs, Signale, Untertitel, Messen |
| `heimnetz` | NAS, Netzwerk und Geräte zu Hause |
| `sicherheit` | Dateien prüfen, Risiken zeigen, sicher entwickeln |
| `ki` | künstliche Stimmen, Transkription, Arbeiten mit Agenten (noch leer, darum noch kein Ordner) |

## Beschreibung (`README.md` im Versuch)

Immer in dieser Reihenfolge:

1. **Titel und Frage:** ein Satz, was man herausfindet
2. **So geht es:** die Befehle zum Kopieren
3. **Was dabei herauskommt:** erwartetes Ergebnis mit Zahlen
4. **Wie es funktioniert:** Schritt für Schritt, ohne Fachwissen lesbar
5. **Dateien:** Tabelle
6. **Voraussetzungen:** Programme, Installationsbefehl, geprüfte Versionen
7. **Grenzen:** was vereinfacht ist, was man nicht daraus schliessen darf

## Skripte

- Ein Ordner darf statt Skripten auch Beispielkonfigurationen enthalten: Adressen aus `192.0.2.0/24`, Platzhalter in einer Tabelle.
- Oben im Skript stehen Zweck, Aufruf und Vereinfachungen. Ohne Angaben zeigt es die Hilfe.
- Jeder Ordner läuft für sich allein. Testmaterial erzeugt das Skript selbst, Ergebnisse landen in `ergebnis/` und kommen nicht ins Repo.
- Ein Durchgang dauert höchstens rund eine Minute.
- Nie enthalten: Zugangsdaten, interne Namen und Adressen, Stimmen oder Bilder von Personen, fremdes Filmmaterial, Schadcode, Anleitungen zum Umgehen eines Schutzes.
- Vor jedem Hochladen: in einer frischen Kopie ausführen, nach Zugangsdaten und internen Namen suchen.
