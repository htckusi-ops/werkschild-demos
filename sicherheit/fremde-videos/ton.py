#!/usr/bin/env python3
"""ton.py: schreibt einen kurzen Text in das unterste Bit eines Tons und liest ihn wieder.
  python3 ton.py rein EIN.wav AUS.wav     |     python3 ton.py raus DATEI.wav
Der Text ist fest und harmlos. Der Versuch zeigt, dass Neucodieren ihn zerstört. Nur 16-Bit-WAV."""
import struct
import sys
import wave

TEXT = 'VERSTECKTE BOTSCHAFT'
AB = 1000                                   # ab diesem Tonwert


def lies(datei):
    with wave.open(datei) as w:
        n = w.getnframes() * w.getnchannels()
        return w.getparams(), list(struct.unpack(f'<{n}h', w.readframes(w.getnframes())))


match sys.argv[1:]:
    case ['rein', ein, aus]:
        form, werte = lies(ein)
        bits = [(b >> k) & 1 for b in TEXT.encode() for k in range(8)]
        for i, bit in enumerate(bits):
            werte[AB + i] = werte[AB + i] & ~1 | bit
        with wave.open(aus, 'w') as w:
            w.setparams(form)
            w.writeframes(struct.pack(f'<{len(werte)}h', *werte))
    case ['raus', datei]:
        bits = [v & 1 for v in lies(datei)[1][AB:AB + len(TEXT) * 8]]
        text = bytes(sum(bits[i + k] << k for k in range(8)) for i in range(0, len(bits), 8))
        print('lesbar: ' + TEXT if text == TEXT.encode() else 'nicht mehr lesbar')
    case _:
        sys.exit(__doc__)
