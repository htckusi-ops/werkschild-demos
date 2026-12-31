#!/usr/bin/env python3
"""tswerk.py: kleiner Werkzeugkasten für Transportströme (Video «DVB zerlegt»).

  python3 tswerk.py blick   DATEI                 Inhalt eines Stroms zeigen
  python3 tswerk.py paket   DATEI NUMMER          die ersten Byte eines Pakets zeigen
  python3 tswerk.py verlust EIN AUS PROZENT       Bildpakete zufällig weglassen
  python3 tswerk.py zaehler DATEI                 Sprünge des Paketzählers zählen (fehlende Pakete)
  python3 tswerk.py zu      EIN AUS               Inhalt mit dem Lehr-Schloss verschliessen
  python3 tswerk.py auf     EIN AUS [falsch]      wieder öffnen (mit «falsch»: falscher Schlüssel)

Das Schloss ist ein Lehrmodell. Es zeigt das Prinzip (AES-128 im CBC-Betrieb, ganze Blöcke
zu 16 Byte, der Rest bleibt offen, alle 3 Sekunden ein neuer Schlüssel). Der Schlüssel wird
aus einem festen Text im Programm berechnet. Es ist kein Verfahren eines Senders und
öffnet nur Dateien, die mit diesem Programm verschlossen wurden.
"""
import hashlib
import random
import sys
from collections import Counter

LAENGE = 188                      # jedes Paket ist genau 188 Byte lang
FUELL = 8191                      # Adresse (PID) der Füllpakete
VEKTOR = bytes(range(16))         # fester Startwert, nur für das Lehrmodell
SCHLUESSELDAUER = 3               # Sekunden
ART = {0x1B: 'Video H.264', 0x02: 'Video MPEG-2', 0x24: 'Video HEVC', 0x03: 'Ton MP2', 0x04: 'Ton MP2'}


def lies(datei):
    daten = open(datei, 'rb').read()
    if not daten or len(daten) % LAENGE or set(daten[::LAENGE]) != {0x47}:
        sys.exit(f'{datei}: kein Transportstrom mit 188-Byte-Paketen')
    return [bytearray(daten[i:i + LAENGE]) for i in range(0, len(daten), LAENGE)]


def schreib(datei, pakete):
    with open(datei, 'wb') as f:
        f.write(b''.join(pakete))


def pid(p):
    """Adresse des Pakets: 13 Bit aus Byte 1 und 2."""
    return (p[1] & 0x1F) << 8 | p[2]


def inhalt_ab(p):
    """Stelle, an der der Inhalt beginnt (nach Kopf und Anpassungsfeld)."""
    steuerung = p[3] >> 4 & 3
    if not steuerung & 1:
        return LAENGE             # kein Inhalt
    return 4 if steuerung == 1 else 5 + p[4]


def uhr(p):
    """Zeitstempel PCR in Schritten von 1/90000 Sekunde, sonst None."""
    if p[3] & 0x20 and p[4] > 0 and p[5] & 0x10:
        return int.from_bytes(p[6:10], 'big') << 1 | p[10] >> 7
    return None


def tabelle(pakete, adresse):
    """Erste Tabelle auf dieser Adresse. Vereinfacht: sie muss in ein Paket passen."""
    for p in pakete:
        if pid(p) == adresse and p[1] & 0x40:
            s = inhalt_ab(p)
            s += 1 + p[s]
            laenge = (p[s + 1] & 15) << 8 | p[s + 2]
            return p[s:s + 3 + laenge]
    sys.exit(f'Tabelle auf PID {adresse} fehlt')


def inhaltsverzeichnis(pakete):
    """PAT und PMT lesen: {Programm: (PID der PMT, [(Typ, PID, Sprache), ...])}"""
    pat = tabelle(pakete, 0)
    programme = {}
    for i in range(8, len(pat) - 4, 4):
        nummer = pat[i] << 8 | pat[i + 1]
        if nummer:
            programme[nummer] = (pat[i + 2] & 0x1F) << 8 | pat[i + 3]
    ergebnis = {}
    for nummer, adresse in programme.items():
        pmt = tabelle(pakete, adresse)
        i = 12 + ((pmt[10] & 15) << 8 | pmt[11])
        stroeme = []
        while i < len(pmt) - 4:
            n = (pmt[i + 3] & 15) << 8 | pmt[i + 4]
            zusatz = pmt[i + 5:i + 5 + n]
            k = zusatz.find(b'\x0a\x04')      # Sprachangabe
            sprache = zusatz[k + 2:k + 5].decode('latin-1') if k >= 0 else ''
            stroeme.append((pmt[i], (pmt[i + 1] & 0x1F) << 8 | pmt[i + 2], sprache))
            i += 5 + n
        ergebnis[nummer] = (adresse, stroeme)
    return ergebnis


def blick(datei):
    pakete = lies(datei)
    anzahl = Counter(map(pid, pakete))
    verschluesselt = {pid(p) for p in pakete if p[3] >> 6}
    letzte, fehlend = {}, 0
    for p in pakete:                          # Zähler 0..15 je Adresse
        q = pid(p)
        if q != FUELL and p[3] & 0x10:
            if q in letzte and (letzte[q] + 1) & 15 != p[3] & 15:
                fehlend += 1
            letzte[q] = p[3] & 15
    zeiten = [(i, pid(p), uhr(p)) for i, p in enumerate(pakete) if uhr(p) is not None]
    zeiten = [z for z in zeiten if z[1] == zeiten[0][1]]
    rate = ''
    if len(zeiten) > 1 and zeiten[-1][2] > zeiten[0][2]:
        sekunden = (zeiten[-1][2] - zeiten[0][2]) / 90000
        rate = f', {(zeiten[-1][0] - zeiten[0][0]) * LAENGE * 8 / sekunden / 1e6:.1f} Mbit/s'
    print(f'{len(pakete)} Pakete zu 188 Byte{rate}, fehlende Stellen: {fehlend}')
    print(f'PID {0:5d}  PAT           {anzahl[0]:7d}')
    for nummer, (adresse, stroeme) in inhaltsverzeichnis(pakete).items():
        print(f'PID {adresse:5d}  PMT Prog. {nummer:<3d} {anzahl[adresse]:7d}')
        for typ, q, sprache in stroeme:
            zustand = 'VERSCHLÜSSELT' if q in verschluesselt else 'offen'
            print(f'PID {q:5d}  {ART.get(typ, hex(typ)):13s} {anzahl[q]:7d}  {sprache:3s} {zustand}')
    if anzahl[17]:
        print(f'PID {17:5d}  SDT           {anzahl[17]:7d}')
    if anzahl[FUELL]:
        print(f'PID {FUELL:5d}  Füllpakete    {anzahl[FUELL]:7d}')


def paket(datei, nummer):
    p = lies(datei)[nummer]
    print(f'Kopf {p[:4].hex(" ")}   danach {p[4:18].hex(" ")}   PID {pid(p)}, '
          f'{"verschlüsselt" if p[3] >> 6 else "offen"}')


def verlust(ein, aus, prozent):
    pakete = lies(ein)
    stroeme = next(iter(inhaltsverzeichnis(pakete).values()))[1]
    video = next(q for typ, q, _ in stroeme if ART.get(typ, '').startswith('Video'))
    zufall = random.Random(8)                 # fester Startwert: jeder Lauf gleich
    rest = [p for i, p in enumerate(pakete)
            if not (pid(p) == video and i > 300 and zufall.random() < prozent / 100)]
    schreib(aus, rest)
    print(f'{len(pakete) - len(rest)} von {len(pakete)} Paketen weggelassen')


def zaehler(datei):
    """Prüfung 1.4 aus ETSI TR 101 290, vereinfacht: Der Zähler im Paketkopf läuft je Adresse von 0 bis 15.
    Fehlen mehrere Pakete direkt nacheinander, ist das nur ein Sprung. Fehlen genau 16, fällt es nicht auf."""
    letzter, spruenge, pakete = {}, Counter(), lies(datei)
    for p in pakete:
        adresse, stand = pid(p), p[3] & 15
        if adresse == FUELL or not p[3] & 0x10:      # Füllpakete und Pakete ohne Inhalt zählen nicht
            continue
        if adresse in letzter and stand != (letzter[adresse] + 1) % 16:
            spruenge[adresse] += 1
        letzter[adresse] = stand
    print(f'{len(pakete)} Pakete, {sum(spruenge.values())} Sprünge im Zähler', dict(spruenge) or '')


def schluessel(nummer, falsch):
    return hashlib.sha256(f'folge8-{nummer}{"x" if falsch else ""}'.encode()).digest()[:16]


def schloss(ein, aus, oeffnen, falsch=False):
    try:
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    except ImportError:
        sys.exit('Es fehlt das Paket «cryptography» (Debian/Ubuntu: apt install python3-cryptography)')
    pakete = lies(ein)
    inhalte = {q for _, stroeme in inhaltsverzeichnis(pakete).values() for _, q, _ in stroeme}
    anfang, nummer, n = None, 0, 0
    for p in pakete:
        t = uhr(p)
        if t is not None:
            anfang = t if anfang is None else anfang
            nummer = int((t - anfang) / 90000 / SCHLUESSELDAUER)
        s = inhalt_ab(p)
        m = (LAENGE - s) // 16 * 16           # nur ganze Blöcke, der Rest bleibt offen
        if pid(p) not in inhalte or not m or bool(p[3] >> 6) != oeffnen:
            continue
        c = Cipher(algorithms.AES(schluessel(nummer, falsch)), modes.CBC(VEKTOR))
        c = c.decryptor() if oeffnen else c.encryptor()
        p[s:s + m] = c.update(bytes(p[s:s + m]))
        # Der Kopf bleibt lesbar, nur zwei Bit zeigen «verschlüsselt» und gerade/ungerade an.
        p[3] = p[3] & 0x3F | (0 if oeffnen else 0x80 | (nummer & 1) << 6)
        n += 1
    schreib(aus, pakete)
    print(f'{n} Pakete {"geöffnet" if oeffnen else "verschlossen"}')


if __name__ == '__main__':
    match sys.argv[1:]:
        case ['blick', datei]: blick(datei)
        case ['paket', datei, nummer]: paket(datei, int(nummer))
        case ['verlust', ein, aus, prozent]: verlust(ein, aus, float(prozent))
        case ['zaehler', datei]: zaehler(datei)
        case ['zu', ein, aus]: schloss(ein, aus, False)
        case ['auf', ein, aus]: schloss(ein, aus, True)
        case ['auf', ein, aus, 'falsch']: schloss(ein, aus, True, True)
        case _: sys.exit(__doc__)
