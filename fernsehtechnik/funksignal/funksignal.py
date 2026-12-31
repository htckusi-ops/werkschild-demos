#!/usr/bin/env python3
"""funksignal.py: Wie sieht ein digitales Funksignal aus? (Video «DVB zerlegt»)

  python3 funksignal.py qpsk                    Film mit 4 Punkten (2 Bit je Zeichen)
  python3 funksignal.py 8psk                    8 Punkte (3 Bit)
  python3 funksignal.py 256qam                  256 Punkte (8 Bit)
  python3 funksignal.py vergleich               alle drei beim gleichen Rauschen
  python3 funksignal.py tabelle                 Fehlerquoten als Zahlen, ohne Film

Zusätzlich möglich:  --von 35  --bis 12         Signal über Rauschen in dB, Anfang und Ende
                     --dauer 10                 Länge des Films in Sekunden
                     --bild                     nur das letzte Bild als PNG

So funktioniert es:
1. Zufällige Zeichen wählen. Jedes Zeichen ist ein Punkt: eine komplexe Zahl.
2. Rauschen addieren. Bei 10 dB ist die Rauschleistung ein Zehntel der Signalleistung.
3. Der Empfänger nimmt den nächstgelegenen Punkt. Ist es der falsche, zählt das als Fehler.
Vereinfacht: kein Fehlerschutz, keine Echos, Zuordnung der Bit frei gewählt.
"""
import argparse
import functools
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BREITE, HOEHE, BILDRATE = 1280, 720, 25
BLAU, ROT, GRUEN = (0, 115, 185), (175, 0, 30), (0, 125, 65)
GRAU, DUNKEL, SCHWARZ = (215, 215, 215), (90, 90, 90), (0, 0, 0)


# ---------- Die Punkte ----------
def ring(anzahl):
    """Punkte auf einem Kreis: Nur die Phase der Welle ändert sich (PSK)."""
    return np.exp(1j * np.pi * (2 * np.arange(anzahl) + 1) / anzahl)


def gitter(seite):
    """Punkte im Raster: Phase und Stärke der Welle ändern sich (QAM). Mittlere Leistung 1."""
    stufen = np.arange(-seite + 1, seite, 2)
    punkte = (stufen[:, None] + 1j * stufen[None, :]).ravel()
    return punkte / np.sqrt(np.mean(np.abs(punkte) ** 2))


ARTEN = {'qpsk': ('QPSK, 4 Punkte', 2, ring(4)),
         '8psk': ('8PSK, 8 Punkte', 3, ring(8)),
         '256qam': ('256-QAM, 256 Punkte', 8, gitter(16))}


def empfangen(punkte, anzahl, db, zufall):
    """Zeichen senden, Rauschen addieren, wieder lesen. Gibt Lage und Fehler zurück."""
    gesendet = zufall.integers(0, len(punkte), anzahl)
    staerke = 10 ** (-db / 20) / np.sqrt(2)
    lage = punkte[gesendet] + staerke * (zufall.normal(size=anzahl) + 1j * zufall.normal(size=anzahl))
    gelesen = np.abs(lage[:, None] - punkte[None, :]).argmin(axis=1)
    return lage, gelesen != gesendet


@functools.lru_cache(maxsize=None)
def fehlerquote(art, db, anzahl=10000):
    """Jeden Wert nur einmal rechnen, das spart beim Film viel Zeit."""
    return empfangen(ARTEN[art][2], anzahl, db, np.random.default_rng(1))[1].mean()


# ---------- Zeichnen ----------
def schrift(groesse):
    try:
        return ImageFont.truetype('DejaVuSans.ttf', groesse)
    except OSError:
        return ImageFont.load_default(groesse)


def prozent(wert):
    return f'{wert * 100:.0f} %' if wert >= .1 else f'{wert * 100:.1f} %'.replace('.', ',')


def zeichne_punkte(d, art, x, y, seite, db, nummer, je_bild):
    """Die letzten 14 Bilder nachleuchten lassen, wie auf einem Messgerät."""
    mitte = seite / 2
    d.rectangle((x, y, x + seite, y + seite), outline=GRAU)
    d.line((x + mitte, y, x + mitte, y + seite), fill=GRAU)
    d.line((x, y + mitte, x + seite, y + mitte), fill=GRAU)
    for alter in range(13, -1, -1):
        if nummer < alter:
            continue
        lage, falsch = empfangen(ARTEN[art][2], je_bild, db, np.random.default_rng(nummer - alter))
        kraft = (1 - alter / 14) ** .8
        for z, f in zip(lage, falsch):
            a, b = x + mitte + z.real * mitte / 1.55, y + mitte - z.imag * mitte / 1.55
            if not (x < a < x + seite and y < b < y + seite):
                continue
            farbe = tuple(int(255 + (v - 255) * kraft) for v in (ROT if f else BLAU))
            if f:
                d.line((a - 4, b - 4, a + 4, b + 4), fill=farbe, width=2)
                d.line((a - 4, b + 4, a + 4, b - 4), fill=farbe, width=2)
            else:
                d.ellipse((a - 2.5, b - 2.5, a + 2.5, b + 2.5), fill=farbe)


def zeichne_welle(d, art, x, y, w, h, db, nummer):
    """Funkwelle mit zwei Schwingungen je Zeichen. In Wirklichkeit sind es sehr viel mehr."""
    _, bits, punkte = ARTEN[art]
    folge = np.random.default_rng(7).integers(0, len(punkte), 4000)
    zeit = np.linspace(0, 6, 2 * w) + nummer / BILDRATE * .6
    grob = np.random.default_rng(nummer).normal(size=w // 4 + 2)
    rauschen = np.interp(np.arange(2 * w), np.arange(len(grob)) * 8, grob) * 10 ** (-db / 20)
    welle = (punkte[folge[zeit.astype(int)]] * np.exp(2j * np.pi * 2 * zeit)).real + rauschen
    d.rectangle((x, y, x + w, y + h), outline=GRAU)
    for nr in range(int(zeit[0]), int(zeit[-1]) + 1):
        a = x + (nr - zeit[0]) / 6 * w
        if a > x:
            d.line((a, y, a, y + h), fill=GRAU)
        if a >= x - 5 and a + w / 6 <= x + w + 5:
            d.text((a + w / 12, y + 5), format(int(folge[nr]), f'0{bits}b'), font=schrift(18), fill=DUNKEL, anchor='ma')
    hoehe = np.clip(y + h / 2 + 14 - welle * h * .26, y + 30, y + h - 3)
    d.line([(x + i / 2, v) for i, v in enumerate(hoehe)], fill=BLAU, width=3)


def zeichne_spektrum(d, x, y, w, h, db, nummer):
    """Leistung über der Frequenz: in der Mitte der Kanal, überall das Rauschen."""
    f = np.abs(np.linspace(-1.1, 1.1, w))
    flanke = .5 + .5 * np.cos(np.pi / .2 * (f - .4))           # weiche Kante, Roll-off 0,2
    kanal = np.where(f < .4, 1, np.where(f < .6, flanke, 0))
    messung = np.mean([np.random.default_rng(9000 + nummer - i).chisquare(2, w) / 2 for i in range(24)], axis=0)
    pegel = 10 * np.log10((kanal + 10 ** (-db / 10)) * messung)
    zeile = lambda v: y + 14 + (4 - v) * (h - 20) / 46
    d.rectangle((x, y, x + w, y + h), outline=GRAU)
    for v in (0, -10, -20, -30, -40):
        d.line((x + 45, zeile(v), x + w, zeile(v)), fill=(235, 235, 235))
    d.line([(x + i, min(max(zeile(v), y + 2), y + h - 2)) for i, v in enumerate(pegel) if i > 45], fill=BLAU, width=2)
    for v in (0, -10, -20, -30, -40):
        d.text((x + 6, zeile(v)), str(v), font=schrift(15), fill=DUNKEL, anchor='lm')
    a = x + w - 85
    d.line((a, zeile(0), a, zeile(-db)), fill=ROT, width=3)
    d.text((a + 8, (zeile(0) + zeile(-db)) / 2), f'{db:.0f} dB', font=schrift(18), fill=ROT, anchor='lm')


def einzelbild(art, db, nummer):
    im = Image.new('RGB', (BREITE, HOEHE), 'white')
    d = ImageDraw.Draw(im)
    if art == 'vergleich':
        for i, name in enumerate(ARTEN):
            x, quote = 30 + i * 415, fehlerquote(name, round(db, 1))
            d.text((x + 195, 60), ARTEN[name][0], font=schrift(26), fill=SCHWARZ, anchor='ma')
            zeichne_punkte(d, name, x, 110, 390, db, nummer, 36)
            d.text((x + 195, 520), 'falsche Zeichen: ' + prozent(quote), font=schrift(24), fill=ROT if quote > .001 else GRUEN, anchor='ma')
        d.text((BREITE / 2, 610), f'Signal über Rauschen: überall {db:.0f} dB', font=schrift(28), fill=SCHWARZ, anchor='ma')
        return im
    name, bits, _ = ARTEN[art]
    quote = fehlerquote(art, round(db, 1))
    d.text((30, 40), f'{name}, {bits} Bit je Zeichen', font=schrift(26), fill=SCHWARZ)
    zeichne_punkte(d, art, 30, 90, 500, db, nummer, 60)
    d.text((30, 610), 'Kreuz: falsch gelesen', font=schrift(20), fill=DUNKEL)
    d.text((530, 608), 'Fehler: ' + prozent(quote), font=schrift(24), fill=ROT if quote > .001 else GRUEN, anchor='ra')
    d.text((570, 52), 'Funkwelle, stark verlangsamt', font=schrift(22), fill=SCHWARZ)
    zeichne_welle(d, art, 570, 90, 680, 200, db, nummer)
    d.text((570, 312), 'Spektrum, Pegel in dB', font=schrift(22), fill=SCHWARZ)
    zeichne_spektrum(d, 570, 350, 680, 240, db, nummer)
    d.text((570, 608), f'Signal über Rauschen: {db:.0f} dB', font=schrift(26), fill=SCHWARZ)
    return im


# ---------- Ablauf ----------
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('art', choices=[*ARTEN, 'vergleich', 'tabelle'])
    p.add_argument('--von', type=float, default=35)
    p.add_argument('--bis', type=float, default=12)
    p.add_argument('--dauer', type=float, default=10)
    p.add_argument('--bild', action='store_true')
    a = p.parse_args()
    if a.art == 'tabelle':
        print('  dB' + ''.join(f'{n:>10}' for n in ARTEN))
        for db in range(36, 3, -4):
            print(f'{db:>4}' + ''.join(f'{prozent(fehlerquote(n, db, 40000)):>10}' for n in ARTEN))
        return
    if a.bild:
        einzelbild(a.art, a.bis, 60).save(f'{a.art}.png')
        return print(f'{a.art}.png')
    anzahl = max(2, int(a.dauer * BILDRATE))
    # erstes Fünftel sauber, dann steigt das Rauschen, letztes Viertel bleibt es gleich
    verlauf = np.interp(np.arange(anzahl) / anzahl, [.2, .75], [a.von, a.bis])
    ffmpeg = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{BREITE}x{HOEHE}',
                               '-r', str(BILDRATE), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', f'{a.art}.mp4'],
                              stdin=subprocess.PIPE)
    for nummer, db in enumerate(verlauf):
        ffmpeg.stdin.write(einzelbild(a.art, float(db), nummer).tobytes())
    ffmpeg.stdin.close()
    if ffmpeg.wait():
        sys.exit('FFmpeg meldet einen Fehler')
    print(f'{a.art}.mp4')


if __name__ == '__main__':
    main()
