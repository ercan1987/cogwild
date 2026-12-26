#!/usr/bin/env python3
"""Erzeugt ALLE Musikstücke, Jingles, Soundeffekte und Brabbel-Stimmen für Cogwild.
Komplett eigene Kompositionen und Synthese – keine fremden Samples.
Aufruf: python3 tools/gen_audio.py  -> assets/audio/*.ogg
"""
import os, subprocess, tempfile
import numpy as np
from scipy.signal import lfilter, butter, iirpeak
from scipy.io import wavfile

SR = 32000
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "audio")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1987)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6,
        "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def midi(n):
    if isinstance(n, (int, float)):
        return n
    name, octv = n[:-1], int(n[-1])
    return 12 * (octv + 1) + NOTE[name]


def hz(m):
    return 440.0 * 2 ** ((midi(m) - 69) / 12.0)


def t_arr(dur):
    return np.arange(int(dur * SR)) / SR


def env_adsr(n, a=0.01, d=0.1, s=0.7, r=0.08):
    e = np.ones(n)
    ai, di, ri = int(a * SR), int(d * SR), int(r * SR)
    ai = max(1, min(ai, n)); e[:ai] = np.linspace(0, 1, ai)
    if ai < n:
        dd = max(1, min(di, n - ai)); e[ai:ai + dd] = np.linspace(1, s, dd); e[ai + dd:] = s
    ri = max(1, min(ri, n)); e[-ri:] *= np.linspace(1, 0, ri)
    return e


def lowpass(x, cutoff, order=2):
    b, a = butter(order, min(cutoff / (SR / 2), 0.99), "low")
    return lfilter(b, a, x)


def highpass(x, cutoff, order=2):
    b, a = butter(order, min(cutoff / (SR / 2), 0.99), "high")
    return lfilter(b, a, x)


def bandpass(x, lo, hi, order=2):
    b, a = butter(order, [lo / (SR / 2), min(hi / (SR / 2), 0.99)], "band")
    return lfilter(b, a, x)


def additive(f, t, amps, phase_jit=True):
    y = np.zeros_like(t)
    for k, a in enumerate(amps, start=1):
        if f * k > SR / 2 - 500:
            break
        y += a * np.sin(2 * np.pi * f * k * t + (rng.random() * 6.28 if phase_jit else 0))
    return y

# ---------------------------------------------------------------- Instrumente

def inst_tuba(f, dur, vel=1.0):
    t = t_arr(dur + 0.06)
    bend = 1 + 0.03 * np.exp(-t * 40)  # kleiner Anblas-Schlenker
    ph = 2 * np.pi * np.cumsum(f * bend) / SR
    y = sum((0.9 / k ** 1.1) * np.sin(ph * k) for k in range(1, 9))
    y = lowpass(y, 900)
    return y * env_adsr(len(t), 0.02, 0.12, 0.65, 0.07) * 0.55 * vel


def inst_marimba(f, dur, vel=1.0):
    t = t_arr(max(dur, 0.6))
    y = np.sin(2 * np.pi * f * t) * np.exp(-t * 6)
    y += 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 22)
    y += 0.12 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 40)
    y[: int(0.002 * SR)] *= np.linspace(0, 1, int(0.002 * SR))
    return y * 0.5 * vel


def inst_celesta(f, dur, vel=1.0):
    t = t_arr(max(dur, 1.0))
    y = np.sin(2 * np.pi * f * t) * np.exp(-t * 3.5)
    y += 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 7)
    y += 0.2 * np.sin(2 * np.pi * f * 5.40 * t) * np.exp(-t * 12)
    y[: 40] *= np.linspace(0, 1, 40)
    return y * 0.35 * vel


def karplus(f, dur, bright=0.5, decay=0.996):
    n = int(SR * max(dur, 0.5))
    p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p)
    buf = lowpass(buf, 2000 + bright * 8000) if p > 12 else buf
    out = np.zeros(n)
    i = 0
    prev = buf.copy()
    while i < n:
        k = min(p, n - i)
        out[i:i + k] = prev[:k]
        nxt = decay * 0.5 * (prev + np.roll(prev, 1))
        prev = nxt
        i += p
    return out


def inst_banjo(f, dur, vel=1.0):
    y = karplus(f, dur + 0.3, bright=0.9, decay=0.993)
    y = highpass(y, 180)
    return y * 0.45 * vel


def inst_pizz(f, dur, vel=1.0):
    y = karplus(f, 0.45, bright=0.3, decay=0.985)
    return y * 0.5 * vel


def inst_whistle(f, dur, vel=1.0):
    t = t_arr(dur + 0.05)
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.clip((t - 0.12) * 6, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    y = np.sin(ph) + 0.08 * np.sin(2 * ph)
    y += 0.03 * bandpass(rng.standard_normal(len(t)), f * 0.8, f * 1.6)
    return y * env_adsr(len(t), 0.03, 0.05, 0.85, 0.05) * 0.28 * vel


def inst_clarinet(f, dur, vel=1.0):
    t = t_arr(dur + 0.05)
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5 * t) * np.clip((t - 0.15) * 5, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    y = sum((1.0 / k) * np.sin(ph * k) for k in (1, 3, 5, 7, 9))
    y = lowpass(y, 2600)
    return y * env_adsr(len(t), 0.025, 0.08, 0.8, 0.06) * 0.22 * vel


def inst_steel(f, dur, vel=1.0):
    t = t_arr(max(dur, 0.7))
    y = np.sin(2 * np.pi * f * t) * np.exp(-t * 4)
    y += 0.5 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 5)
    y += 0.25 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 9)
    y += 0.15 * np.sin(2 * np.pi * f * 4.2 * t) * np.exp(-t * 14)
    y[:60] *= np.linspace(0, 1, 60)
    return y * 0.33 * vel


def inst_square(f, dur, vel=1.0, duty=0.5):
    t = t_arr(dur)
    ph = (f * t) % 1.0
    y = np.where(ph < duty, 1.0, -1.0)
    y = lowpass(y, 6000)
    return y * env_adsr(len(t), 0.002, 0.05, 0.7, 0.02) * 0.12 * vel


def inst_tri(f, dur, vel=1.0):
    t = t_arr(dur)
    ph = (f * t) % 1.0
    y = 4 * np.abs(ph - 0.5) - 1
    return y * env_adsr(len(t), 0.002, 0.05, 0.9, 0.02) * 0.3 * vel


def inst_pad(f, dur, vel=1.0):
    t = t_arr(dur + 0.3)
    y = np.zeros_like(t)
    for det in (-0.004, 0, 0.004):
        ph = (f * (1 + det) * t) % 1.0
        y += (2 * ph - 1)
    y = lowpass(y, 1400)
    return y * env_adsr(len(t), 0.25, 0.3, 0.8, 0.3) * 0.07 * vel


def inst_bass_soft(f, dur, vel=1.0):
    t = t_arr(dur + 0.05)
    y = np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t)
    return y * env_adsr(len(t), 0.01, 0.2, 0.6, 0.05) * 0.4 * vel

# Schlagwerk


def dr_kick(vel=1.0):
    t = t_arr(0.3)
    f = 50 + 90 * np.exp(-t * 30)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)
    return y * 0.8 * vel


def dr_snare(vel=1.0):
    t = t_arr(0.2)
    y = bandpass(rng.standard_normal(len(t)), 1200, 7000) * np.exp(-t * 25) * 0.5
    y += np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * 0.4
    return y * vel * 0.6


def dr_wood(vel=1.0, f=1250):
    t = t_arr(0.08)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t * 70)
    return y * vel * 0.5


def dr_shaker(vel=1.0):
    t = t_arr(0.06)
    y = highpass(rng.standard_normal(len(t)), 6000) * np.exp(-t * 60)
    return y * vel * 0.12


def dr_hat(vel=1.0):
    t = t_arr(0.04)
    y = highpass(rng.standard_normal(len(t)), 8000) * np.exp(-t * 90)
    return y * vel * 0.15


INST = dict(tuba=inst_tuba, marimba=inst_marimba, celesta=inst_celesta, banjo=inst_banjo,
            pizz=inst_pizz, whistle=inst_whistle, clarinet=inst_clarinet, steel=inst_steel,
            square=inst_square, tri=inst_tri, pad=inst_pad, bass_soft=inst_bass_soft)
DRUM = dict(kick=dr_kick, snare=dr_snare, wood=dr_wood, shaker=dr_shaker, hat=dr_hat,
            woodlo=lambda v=1.0: dr_wood(v, 800))
PAN = dict(tuba=-0.1, marimba=0.3, celesta=0.25, banjo=-0.35, pizz=0.2, whistle=0.1, clarinet=-0.15,
           steel=0.25, square=0.0, tri=0.0, pad=0.0, bass_soft=0.0)


class Song:
    def __init__(self, bpm, bars, beats_per_bar=4, swing=0.5):
        self.bpm, self.bars, self.bpb, self.swing = bpm, bars, beats_per_bar, swing
        self.spb = 60.0 / bpm
        self.len_beats = bars * beats_per_bar
        self.events = []  # (beat, inst, note, beats, vel)

    def sw(self, beat):
        # Swing: Achtel auf "und" nach hinten schieben
        whole = np.floor(beat)
        frac = beat - whole
        if abs(frac - 0.5) < 1e-6 and self.swing != 0.5:
            frac = self.swing
        return whole + frac

    def add(self, beat, inst, note, beats=1.0, vel=1.0):
        self.events.append((beat, inst, note, beats, vel))

    def melody(self, start_bar, notes, inst, vel=1.0, octave=0):
        b = start_bar * self.bpb
        for n, d in notes:
            if n != "R":
                self.add(b, inst, midi(n) + 12 * octave, d, vel)
            b += d

    def render(self, wet=0.18, master=0.9, lp=None):
        total = int(self.len_beats * self.spb * SR)
        L = np.zeros(total * 2 + SR * 3)
        R = np.zeros_like(L)
        for rep in (0, 1):  # zweimal rendern -> nahtlose Schleife inkl. Hall-Fahne
            off_b = rep * self.len_beats
            for beat, inst, note, beats, vel in self.events:
                st = int((self.sw(beat) + off_b) * self.spb * SR)
                if inst in DRUM:
                    y = DRUM[inst](vel); pan = 0.0
                else:
                    y = INST[inst](hz(note), beats * self.spb * 0.95, vel); pan = PAN.get(inst, 0)
                y = y * (0.97 + 0.06 * rng.random())
                end = min(st + len(y), len(L))
                y = y[: end - st]
                L[st:end] += y * (1 - max(0, pan)); R[st:end] += y * (1 + min(0, pan))
        L, R = reverb(L, wet), reverb(R, wet, seed=1)
        L, R = L[total:total * 2], R[total:total * 2]
        if lp:
            L, R = lowpass(L, lp), lowpass(R, lp)
        st = np.stack([L, R], 1)
        st = st / (np.max(np.abs(st)) + 1e-9) * master
        return st


def reverb(x, wet=0.18, seed=0):
    delays = [1557, 1617, 1491, 1422] if seed == 0 else [1601, 1559, 1453, 1390]
    out = np.zeros_like(x)
    for d in delays:
        a = np.zeros(d + 1); a[0] = 1; a[d] = -0.8
        out += lfilter([1], a, x)
    out /= len(delays)
    for d in (225, 556):
        b = np.zeros(d + 1); b[0] = -0.5; b[d] = 1
        a = np.zeros(d + 1); a[0] = 1; a[d] = -0.5
        out = lfilter(b, a, out)
    out = lowpass(out, 5000)
    return x * (1 - wet) + out * wet * 2.2


def save(name, data, mono=False):
    data = np.asarray(data, dtype=np.float64)
    if data.ndim == 1 and not mono:
        data = np.stack([data, data], 1)
    peak = np.max(np.abs(data)) + 1e-9
    if peak > 0.98:
        data = data / peak * 0.98
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wavfile.write(tf.name, SR, (data * 32767).astype(np.int16))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tf.name, "-c:a", "libvorbis", "-q:a", "4",
                        os.path.join(OUT, name + ".ogg")], check=True)
        os.unlink(tf.name)
    print("  ", name)


CH = {"F": ["F3", "A3", "C4"], "C": ["C3", "E3", "G3"], "C7": ["C3", "E3", "G3", "Bb3"], "Bb": ["Bb2", "D3", "F3"],
      "Dm": ["D3", "F3", "A3"], "Gm": ["G2", "Bb2", "D3"], "G7": ["G2", "B2", "D3", "F3"], "G": ["G2", "B2", "D3"],
      "D7": ["D3", "F#3", "A3", "C4"], "Em": ["E3", "G3", "B3"], "Am": ["A2", "C3", "E3"], "E7": ["E2", "G#2", "B2", "D3"],
      "D": ["D3", "F#3", "A3"]}


def root(ch):
    return midi(CH[ch][0])


def fifth(ch):
    return midi(CH[ch][2]) - 12 if midi(CH[ch][2]) - 12 > root(ch) - 12 else midi(CH[ch][2])

# ================================================================ Musik


def song_hub(variant="main"):
    s = Song(112, 32, swing=0.62)
    A = [[("C5", .5), ("A4", .5), ("C5", .5), ("F5", 1.5), ("E5", .5), ("D5", .5)],
         [("C5", 1), ("A4", .5), ("F4", .5), ("G4", .5), ("A4", .5), ("C5", 1)],
         [("D5", .5), ("D5", .5), ("F5", .5), ("D5", .5), ("Bb4", 1), ("A4", .5), ("Bb4", .5)],
         [("C5", 3), ("R", 1)],
         [("G4", .5), ("A4", .5), ("Bb4", .5), ("C5", .5), ("E5", 1), ("D5", .5), ("C5", .5)],
         [("Bb4", 1), ("G4", 1), ("E4", .5), ("G4", .5), ("C5", 1)]]
    A_end1 = [[("A4", .5), ("C5", .5), ("F5", .5), ("A5", .5), ("G5", .5), ("F5", .5), ("E5", .5), ("D5", .5)],
              [("C5", 1), ("E5", 1), ("G5", 1), ("R", 1)]]
    A_end2 = [[("G5", .5), ("F5", .5), ("E5", .5), ("D5", .5), ("C5", .5), ("Bb4", .5), ("G4", .5), ("E4", .5)],
              [("F4", 2), ("R", 2)]]
    B = [[("F5", 1.5), ("D5", .5), ("Bb4", 1), ("D5", 1)], [("C5", 1.5), ("A4", .5), ("F4", 1), ("A4", 1)],
         [("Bb4", .5), ("A4", .5), ("G4", .5), ("A4", .5), ("Bb4", 1), ("D5", 1)], [("C5", 2), ("E4", 1), ("G4", 1)],
         [("D5", .5), ("F5", .5), ("Bb5", 1), ("A5", .5), ("G5", .5), ("F5", 1)], [("A5", 1), ("F5", 1), ("C5", 1), ("A4", 1)],
         [("B4", 1), ("D5", 1), ("F5", 1), ("G5", 1)], [("E5", 1), ("G5", 1), ("Bb5", 1.5), ("R", .5)]]
    chA1 = ["F", "F", "Bb", "F", "C", "C7", "F", "C7"]
    chA2 = ["F", "F", "Bb", "F", "C", "C7", "C7", "F"]
    chB = ["Bb", "F", "Gm", "C7", "Bb", "F", "G7", "C7"]
    form = [(A + A_end1, chA1, "whistle"), (A + A_end2, chA2, "clarinet"), (B, chB, "marimba"), (A + A_end2, chA2, "whistle")]
    for sec, (mel, chords, lead) in enumerate(form):
        for i in range(8):
            bar = sec * 8 + i
            ch = chords[i]
            if variant == "main":
                s.melody(bar, mel[i], lead, vel=1.0 if lead != "marimba" else 1.3, octave=0 if lead != "marimba" else 0)
                if lead == "clarinet":
                    s.melody(bar, mel[i], "celesta", vel=0.35, octave=1)
            else:  # Innenraum-Variante: weich, Celesta
                s.melody(bar, mel[i], "celesta", vel=0.8)
            b0 = bar * 4
            r = root(ch) - 12
            bassi = "tuba" if variant == "main" else "bass_soft"
            s.add(b0, bassi, r, 1)
            s.add(b0 + 2, bassi, r + 7 if ch not in ("Bb",) else r + 7, 1)
            chord_i = "banjo" if variant == "main" else "pizz"
            for bt in (1, 3):
                for k, n in enumerate(CH[ch][:3]):
                    s.add(b0 + bt + k * 0.012, chord_i, midi(n) + 12, 0.5, 0.55)
            if variant == "main":
                s.add(b0, "kick", 0, 1, 0.7); s.add(b0 + 2, "kick", 0, 1, 0.6)
                s.add(b0 + 1, "snare", 0, 1, 0.35); s.add(b0 + 3, "snare", 0, 1, 0.35)
                for e in range(8):
                    s.add(b0 + e * 0.5, "shaker", 0, 0.5, 0.8 if e % 2 else 0.5)
                if sec in (1, 3):  # Marimba-Arpeggio als Füllung
                    tones = [midi(n) + 24 for n in CH[ch][:3]]
                    for e in range(8):
                        s.add(b0 + e * 0.5, "marimba", tones[[0, 1, 2, 1][e % 4]], 0.5, 0.35)
            else:
                s.add(b0, "pad", root(ch) + 12, 4, 1.0)
    return s


def song_level1(variant="main"):
    s = Song(126, 32, swing=0.5)
    A = [[("D5", .75), ("D5", .75), ("B4", .5), ("G4", 1), ("A4", .5), ("B4", .5)],
         [("C5", .75), ("E5", .75), ("G5", .5), ("E5", 1), ("C5", 1)],
         [("D5", .5), ("F#5", .5), ("A5", .5), ("F#5", .5), ("D5", 1), ("C5", 1)],
         [("B4", 1.5), ("G4", .5), ("D4", 1), ("R", 1)],
         [("E5", .75), ("E5", .75), ("G5", .5), ("B5", 1), ("A5", .5), ("G5", .5)],
         [("E5", .75), ("C5", .75), ("E5", .5), ("G5", 1), ("E5", 1)],
         [("F#5", .5), ("E5", .5), ("D5", .5), ("C5", .5), ("A4", 1), ("F#4", 1)],
         [("G4", 2), ("R", 2)]]
    B = [[("E5", 1), ("G5", 1), ("C6", 1), ("B5", .5), ("A5", .5)], [("G5", 1.5), ("D5", .5), ("B4", 1), ("D5", 1)],
         [("C5", .5), ("E5", .5), ("A5", 1), ("G5", .5), ("E5", .5), ("C5", 1)], [("D5", 1.5), ("F#5", .5), ("A5", 1), ("C6", 1)],
         [("B5", .75), ("A5", .75), ("G5", .5), ("E5", 1), ("G5", 1)], [("D5", 1), ("B4", 1), ("G4", 1), ("B4", 1)],
         [("A4", .5), ("C5", .5), ("D5", .5), ("F#5", .5), ("A5", 1), ("F#5", 1)], [("D5", 1), ("E5", .5), ("F#5", .5), ("G5", 1), ("R", 1)]]
    chA = ["G", "C", "D7", "G", "Em", "C", "D7", "G"]
    chB = ["C", "G", "Am", "D7", "C", "G", "D7", "D7"]
    form = [(A, chA, "steel"), (B, chB, "marimba"), (A, chA, "whistle"), (B, chB, "steel")]
    for sec, (mel, chords, lead) in enumerate(form):
        for i in range(8):
            bar = sec * 8 + i; ch = chords[i]; b0 = bar * 4
            r = root(ch) - 12
            if variant == "main":
                s.melody(bar, mel[i], lead, vel=1.2 if lead != "whistle" else 1.0)
                if lead == "whistle":
                    s.melody(bar, mel[i], "marimba", vel=0.4, octave=-1)
                for bt, nn in ((0, r), (1.5, r + 7), (2, r + 12), (3, r + 7)):
                    s.add(b0 + bt, "tuba", nn, 0.5 if bt != 0 else 1, 0.9)
                for bt in (0.5, 1.5, 2.5, 3.5):
                    for k, n in enumerate(CH[ch][:3]):
                        s.add(b0 + bt, "marimba", midi(n) + 12, 0.5, 0.28)
                s.add(b0, "kick", 0, 1, 0.7); s.add(b0 + 2, "kick", 0, 1, 0.6); s.add(b0 + 2.75, "kick", 0, 1, 0.35)
                s.add(b0 + 1, "wood", 0, 1, 0.6); s.add(b0 + 3, "wood", 0, 1, 0.6); s.add(b0 + 3.5, "woodlo", 0, 1, 0.4)
                for e in range(16):
                    s.add(b0 + e * 0.25, "shaker", 0, 0.25, 0.9 if e % 4 == 2 else 0.45)
            else:  # Unterwasser: weich & gedämpft
                s.melody(bar, mel[i], "celesta", vel=0.9)
                s.add(b0, "bass_soft", r, 2, 0.8); s.add(b0 + 2, "bass_soft", r + 7, 2, 0.6)
                s.add(b0, "pad", root(ch) + 12, 4, 1.2)
                for e in range(4):
                    s.add(b0 + e, "shaker", 0, 1, 0.25)
    return s


def song_minigame():
    s = Song(150, 8)
    mel = [["A4", "C5", "E5", "A5", "G5", "E5", "C5", "E5"], ["D5", "E5", "F5", "E5", "D5", "C5", "B4", "C5"],
           ["F5", "E5", "D5", "C5", "A4", "C5", "D5", "F5"], ["E5", "G#5", "B5", "G#5", "E5", "D5", "C5", "B4"]]
    chords = ["Am", "Am", "F", "E7"]
    for bar in range(8):
        i = bar % 4; b0 = bar * 4; ch = chords[i]
        for e, n in enumerate(mel[i]):
            s.add(b0 + e * 0.5, "pizz", midi(n) + (12 if bar >= 4 else 0), 0.5, 1.0)
            s.add(b0 + e * 0.5, "marimba", midi(n) - 12, 0.5, 0.3)
        r = root(ch) - 12 if root(ch) > 45 else root(ch)
        for q in range(4):
            s.add(b0 + q, "tuba", r + (0 if q % 2 == 0 else 7), 0.5, 0.9)
            s.add(b0 + q, "wood" if q % 2 == 0 else "woodlo", 0, 1, 0.8)
        s.add(b0, "kick", 0, 1, 0.8); s.add(b0 + 2, "kick", 0, 1, 0.7)
        for e in range(8):
            s.add(b0 + e * 0.5, "hat", 0, 0.5, 1.0)
    return s


def song_arcade():
    s = Song(140, 8)
    mel = [["C5", "E5", "G5", "C6", "G5", "E5", "C5", "E5"], ["F5", "A5", "C6", "A5", "F5", "C5", "A4", "C5"],
           ["G5", "B5", "D6", "B5", "G5", "D5", "B4", "D5"], ["E5", "G5", "C6", "R", "C6", "R", "G5", "R"],
           ["A5", "C6", "E6", "C6", "A5", "E5", "C5", "E5"], ["F5", "A5", "C6", "F6", "C6", "A5", "F5", "A5"],
           ["G5", "D6", "B5", "D6", "G5", "F5", "D5", "B4"], ["C6", "R", "G5", "R", "E5", "R", "C5", "R"]]
    bass = ["C3", "F2", "G2", "C3", "A2", "F2", "G2", "C3"]
    for bar in range(8):
        b0 = bar * 4
        for e, n in enumerate(mel[bar]):
            if n != "R":
                s.add(b0 + e * 0.5, "square", midi(n), 0.45, 1.0)
        for q in range(4):
            s.add(b0 + q, "tri", midi(bass[bar]) + (12 if q % 2 else 0), 0.9, 1.0)
            s.add(b0 + q + 0.5, "hat", 0, 0.5, 1.2)
        s.add(b0, "kick", 0, 1, 0.6); s.add(b0 + 2, "snare", 0, 1, 0.4)
    return s

# ================================================================ Jingles


def render_events(evts, dur, bpm=120, wet=0.25):
    s = Song(bpm, 1); spb = 60 / bpm
    total = int(dur * SR)
    L = np.zeros(total + SR)
    for beat, inst, note, beats, vel in evts:
        st = int(beat * spb * SR)
        y = DRUM[inst](vel) if inst in DRUM else INST[inst](hz(note), beats * spb, vel)
        end = min(st + len(y), len(L)); L[st:end] += y[: end - st]
    L = reverb(L, wet)[:total]
    L[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))
    return L


def jingle_gear():
    ev = []
    arp = ["C5", "E5", "G5", "C6", "E6"]
    for i, n in enumerate(arp):
        ev += [(i * 0.25, "celesta", midi(n), 1, 1.0), (i * 0.25, "marimba", midi(n) - 12, 0.5, 0.6)]
    for n in ["C4", "E4", "G4", "C5"]:
        ev.append((1.5, "tuba" if n == "C4" else "clarinet", midi(n), 2.5, 1.0))
    ev += [(1.5, "whistle", midi("G5"), 0.5, 1.0), (2.0, "whistle", midi("A5"), 0.5, 1.0), (2.5, "whistle", midi("C6"), 1.5, 1.0)]
    ev += [(1.5, "banjo", midi(n), 1, 0.8) for n in ["C4", "E4", "G4"]]
    ev += [(2.5, "celesta", midi("C7"), 2, 0.8), (1.5, "kick", 0, 1, 0.8), (2.5, "kick", 0, 1, 0.8)]
    return render_events(ev, 3.4, 120)


def jingle_robot():
    ev = [(0, "whistle", midi("G5"), .25, 1), (0.25, "whistle", midi("C6"), .25, 1), (0.5, "whistle", midi("E6"), .25, 1),
          (0.75, "whistle", midi("D6"), .25, 1), (1.0, "whistle", midi("G6"), .75, 1), (1.0, "marimba", midi("C5"), 1, .8)]
    return render_events(ev, 1.6, 140)


def jingle_learn():
    ev = []
    for i, n in enumerate(["C5", "D5", "E5", "G5", "A5", "C6", "D6", "E6", "G6"]):
        ev.append((i * 0.125, "celesta", midi(n), 1, 0.9))
    ev += [(1.25, "clarinet", midi(n), 2, 0.9) for n in ["C4", "G4", "E5"]] + [(1.25, "tuba", midi("C3"), 2, 1), (1.25, "celesta", midi("C6"), 2, 1)]
    return render_events(ev, 2.8, 120)


def jingle_door():
    ev = [(0, "tuba", midi("C2"), 1, 1), (0.5, "tuba", midi("G2"), 1, 1), (1, "tuba", midi("C3"), 1.5, 1),
          (1, "celesta", midi("C6"), 1, 1), (1.25, "celesta", midi("G6"), 1, 1), (1.5, "celesta", midi("C7"), 1.5, 1)]
    return render_events(ev, 2.4, 120)


def jingle_gameover():
    ev = [(0, "clarinet", midi("G4"), 1, 1), (1, "clarinet", midi("F#4"), 1, 1), (2, "clarinet", midi("F4"), 1, 1),
          (3, "clarinet", midi("E4"), 2, 1), (3, "tuba", midi("C2"), 2, 1)]
    return render_events(ev, 3.0, 140)


def jingle_win():
    ev = []
    for i, n in enumerate(["C5", "E5", "G5", "C6"]):
        ev.append((i * 0.5, "steel", midi(n), 0.5, 1)); ev.append((i * 0.5, "tuba", midi(n) - 24, 0.5, 0.8))
    ev += [(2, "whistle", midi("C6"), 2, 1), (2, "marimba", midi("E5"), 2, 1), (2, "kick", 0, 1, 1)]
    return render_events(ev, 3.0, 150)


def jingle_extra():
    ev = [(i * 0.2, "celesta", midi(n), 0.5, 1) for i, n in enumerate(["E5", "G5", "E6", "C6", "D6", "G6"])]
    return render_events(ev, 1.8, 120)

# ================================================================ Stimmen (Brabbeln)
VOW = {"a": (800, 1200, 2500), "e": (420, 2000, 2600), "i": (300, 2300, 3000), "o": (460, 800, 2500), "u": (330, 700, 2400)}


def voice_syl(f0, vowel, dur=0.13, form_scale=1.0, glide=0.0, rough=0.0):
    t = t_arr(dur)
    f = f0 * (1 + glide * (t / dur)) * (1 + 0.02 * np.sin(2 * np.pi * 7 * t))
    ph = np.cumsum(f) / SR
    src = 2 * (ph % 1.0) - 1
    if rough:
        src += rough * rng.standard_normal(len(t))
    y = np.zeros_like(t)
    for k, fm in enumerate(VOW[vowel]):
        fc = min(fm * form_scale, SR / 2 - 800)
        b, a = iirpeak(fc / (SR / 2), 6 + k * 2)
        y += lfilter(b, a, src) * (1.0 / (k + 1))
    y *= env_adsr(len(t), 0.01, 0.03, 0.8, 0.04)
    return y


VOICES = {  # f0, form_scale, glide, rough
    "rusty": (130, 1.0, -0.15, 0.05), "pip": (620, 1.45, 0.35, 0.0), "kurbel": (95, 0.9, -0.1, 0.12),
    "bruno": (105, 0.85, 0.05, 0.1), "baronin": (240, 1.15, -0.3, 0.25), "robot": (380, 1.3, 0.0, 0.0),
    "muschel": (200, 1.1, 0.2, 0.05)}


def make_voices():
    for name, (f0, fs, gl, ro) in VOICES.items():
        for i, v in enumerate("aeiou" + "a"):
            y = voice_syl(f0 * (0.9 + 0.25 * rng.random()), v, 0.11 + 0.05 * rng.random(), fs, gl * (1 if i % 2 else -0.5), ro)
            if name == "robot":
                y = np.sign(y) * np.abs(y) ** 0.6 * 0.6
            save(f"voice_{name}_{i}", y * 0.8)

# ================================================================ Soundeffekte


def flap_sound(noise):
    """Ein kräftiger Flügelschlag der großen Odette im Flug: dumpfes Wuschen, das anschwillt und abreißt."""
    n = int(0.30 * SR)
    swell = np.sin(np.linspace(0, np.pi, n)) ** 1.6
    return (noise(0.30, 110, 1300, 0) * 0.9 + noise(0.30, 500, 3200, 0) * 0.25)[:n] * swell * 0.8


def sfx_all():
    def sweep(f1, f2, dur, wave="sine", decay=6):
        t = t_arr(dur); f = np.geomspace(f1, f2, len(t)); ph = 2 * np.pi * np.cumsum(f) / SR
        y = np.sin(ph) if wave == "sine" else np.sign(np.sin(ph)) * 0.6
        return y * np.exp(-t * decay)

    def noise(dur, lo, hi, decay=10):
        t = t_arr(dur)
        return bandpass(rng.standard_normal(len(t)), lo, hi) * np.exp(-t * decay)

    def mix(*parts):
        n = max(len(p) for p in parts); out = np.zeros(n)
        for p in parts:
            out[: len(p)] += p
        return out

    save("jump", mix(voice_syl(150, "u", 0.09, 1.0, 0.4) * 0.6, sweep(220, 650, 0.12, decay=14) * 0.35))
    save("highjump", mix(voice_syl(160, "a", 0.14, 1.0, 0.5) * 0.6, sweep(200, 1200, 0.25, decay=6) * 0.35))
    flaps = np.zeros(int(1.0 * SR))
    for i in range(12):
        st = int(i * 0.083 * SR); y = noise(0.06, 300, 2500, 50) * 0.7; flaps[st:st + len(y)] += y[: len(flaps) - st]
    pip = voice_syl(700, "i", 0.12, 1.5, 0.5) * 0.35
    flaps[:len(pip)] += pip
    save("flutter", flaps)
    save("flap", flap_sound(noise))
    save("land", noise(0.12, 60, 500, 30) * 0.9)
    save("swipe", noise(0.22, 600, 4000, 12) * np.linspace(0.2, 1, int(0.22 * SR)) ** 0.5 * 0.8)
    peck = np.zeros(int(0.45 * SR))
    for i in range(6):
        st = int(i * 0.055 * SR); y = dr_wood(1.0, 1700 + 100 * i); peck[st:st + len(y)] += y
    save("peck", peck)
    save("roll", mix(noise(0.4, 150, 1500, 4) * 0.7, sweep(300, 120, 0.3, decay=6) * 0.2))
    save("pound_start", mix(sweep(300, 1400, 0.3, decay=2) * 0.4, noise(0.3, 1000, 5000, 4) * 0.3))
    t = t_arr(0.5)
    boom = np.sin(2 * np.pi * np.cumsum(40 + 120 * np.exp(-t * 20)) / SR) * np.exp(-t * 7) + noise(0.5, 80, 1200, 9) * 0.6
    save("pound_land", boom * 0.9)
    save("shoot", mix(sweep(900, 200, 0.15, decay=18) * 0.6, noise(0.06, 800, 3000, 60) * 0.4))
    save("bonk", mix(sweep(900, 450, 0.18, "square", 16) * 0.5, dr_wood(1.0, 600)))
    poof = noise(0.4, 400, 6000, 9) * 0.6
    sq = voice_syl(500, "i", 0.25, 1.4, -0.6) * 0.3
    poof[: len(sq)] += sq
    save("enemy_die", poof)
    hurt = mix(voice_syl(170, "o", 0.22, 1.0, -0.4) * 0.7, noise(0.15, 200, 3000, 20) * 0.5)
    save("hurt", hurt)
    save("splash", noise(0.6, 300, 6000, 6) * 0.8)
    save("swim", noise(0.25, 200, 1500, 12) * 0.5)
    t = t_arr(0.6)
    f = 200 + 500 * (1 - np.exp(-t * 6)) + 60 * np.sin(2 * np.pi * 18 * t) * np.exp(-t * 3)
    save("spring", np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) * 0.6)
    save("barrel", np.concatenate([dr_wood(1.0, 300) * 1.5, np.zeros(1000), dr_wood(1.0, 260)]))
    save("switch", np.concatenate([dr_wood(1, 2000), render_events([(0, "celesta", midi("G6"), 0.5, 1)], 0.5, 120)]))
    save("menu_move", dr_wood(1.0, 1500) * 0.8)
    save("menu_ok", render_events([(0, "celesta", midi("C6"), 0.3, 1), (0.25, "celesta", midi("G6"), 0.5, 1)], 0.6, 120))
    save("pause", render_events([(0, "marimba", midi("G5"), 0.3, 1), (0.25, "marimba", midi("C5"), 0.5, 1)], 0.6, 120))
    save("text_open", render_events([(0, "marimba", midi("C6"), 0.3, 0.8)], 0.3, 120))
    save("screw", render_events([(0, "celesta", midi("E6"), 0.5, 1)], 0.45, 120, wet=0.15))
    save("oil", np.concatenate([sweep(300, 700, 0.08, decay=10), sweep(350, 900, 0.08, decay=10), sweep(420, 1100, 0.1, decay=10)]) * 0.6)
    save("nut", np.concatenate([dr_wood(1, 2300), dr_wood(1, 2600)]))
    save("robot_help", np.concatenate([voice_syl(420, "e", 0.12, 1.3, 0.3), voice_syl(520, "i", 0.18, 1.3, 0.4)]) * 0.6)
    save("dig", noise(0.5, 100, 1200, 5) * 0.8)
    save("break", mix(noise(0.6, 100, 3000, 6) * 0.9, sweep(200, 60, 0.4, decay=8) * 0.6))
    save("tag", np.concatenate([sweep(400, 1600, 0.2, decay=3) * 0.4, render_events([(0, "celesta", midi("C6"), .5, 1), (0.2, "celesta", midi("E6"), .5, 1)], 0.6, 120)]))
    save("warp", mix(sweep(200, 2000, 0.7, decay=1.5) * 0.4, noise(0.7, 2000, 8000, 3) * 0.15))
    save("arcade_shot", sweep(1800, 600, 0.08, "square", 25) * 0.4)
    save("arcade_boom", noise(0.3, 100, 3000, 12) * 0.7)
    save("tick", dr_wood(1, 1800) * 0.7)


def main():
    import sys
    if "sfx" in sys.argv:
        print("SFX …"); sfx_all(); return
    print("Musik …")
    save("music_hub", song_hub("main").render())
    save("music_hub_in", song_hub("inside").render(wet=0.25))
    save("music_level1", song_level1("main").render())
    save("music_level1_water", song_level1("water").render(wet=0.3, lp=1800))
    save("music_minigame", song_minigame().render(wet=0.12))
    save("music_arcade", song_arcade().render(wet=0.08))
    print("Jingles …")
    save("jingle_gear", jingle_gear()); save("jingle_robot", jingle_robot()); save("jingle_learn", jingle_learn())
    save("jingle_door", jingle_door()); save("jingle_gameover", jingle_gameover()); save("jingle_win", jingle_win())
    save("jingle_extra", jingle_extra())
    print("Stimmen …"); make_voices()
    print("SFX …"); sfx_all()


if __name__ == "__main__":
    main()
