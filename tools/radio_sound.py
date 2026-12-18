import os
import subprocess

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
OUT = os.path.join(ROOT, 'res/assets/deadmeridian/sounds/radio_call.ogg')
SR = 44100
LENGTH = 6.5
rng = np.random.default_rng(41)


def band(x, lo, hi):
    f = np.fft.rfft(x)
    k = np.fft.rfftfreq(len(x), 1 / SR)
    soft = 1 / (1 + np.exp(-(k - lo) / 60)) / (1 + np.exp((k - hi) / 160))
    return np.fft.irfft(f * soft, len(x))


def ease(points, n):
    t = np.linspace(0, LENGTH, n)
    return np.interp(t, [p[0] for p in points], [p[1] for p in points])


n = int(SR * LENGTH)
t = np.arange(n) / SR
hiss = band(rng.standard_normal(n), 420, 3000)
hiss /= np.abs(hiss).max()
flutter = np.interp(t, np.linspace(0, LENGTH, 110), np.clip(rng.normal(0.8, 0.25, 110), 0.25, 1.2))
level = ease([(0, 0), (0.04, 0.9), (0.5, 0.6), (1.3, 0.85), (1.32, 0.2), (1.5, 0.22), (1.52, 0.9), (2.6, 0.55), (3.3, 0.9), (3.32, 0.25), (3.5, 0.3), (3.52, 0.8), (4.9, 0.55), (5.5, 0.75), (5.52, 0.12), (6.2, 0.06), (6.5, 0)], n)
out = hiss * flutter * level * 0.75
pops = np.zeros(n)
for at in rng.uniform(0.1, 5.3, 34):
    i = int(at * SR)
    m = int(SR * rng.uniform(0.002, 0.012))
    pops[i:i + m] += rng.normal(0, rng.uniform(0.3, 1.0)) * np.exp(-np.linspace(0, 6, m)) * rng.choice([-1, 1], m)
out += band(pops, 500, 4200) * 0.7
freq = ease([(0, 1900), (0.9, 760), (1.6, 1150), (2.4, 640), (3.4, 980), (6.5, 900)], n) + 18 * np.sin(2 * np.pi * 5.3 * t)
out += np.sin(2 * np.pi * np.cumsum(freq) / SR) * ease([(0, 0), (0.15, 0.11), (1.2, 0.07), (2.2, 0.1), (3.3, 0.04), (3.6, 0), (6.5, 0)], n)
for start, gap in ((1.55, 4), (3.55, 6)):
    for k in range(gap):
        i, m = int((start + k * 0.17) * SR), int(SR * rng.uniform(0.07, 0.13))
        out[i:i + m] *= 0.45
        tone = band(rng.standard_normal(m + 2000), 600, 1500)[:m]
        out[i:i + m] += tone / np.abs(tone).max() * 0.3 * np.hanning(m)
for start, pitch, dur in ((0.0, 1500, 0.05), (5.56, 1320, 0.13), (5.74, 990, 0.2)):
    i, m = int(start * SR), int(dur * SR)
    out[i:i + m] += np.sin(2 * np.pi * pitch * np.arange(m) / SR) * np.minimum(1, np.minimum(np.arange(m), np.arange(m)[::-1]) / 250) * 0.38
out = band(np.tanh(out * 1.15), 300, 3600)
out[-int(SR * 0.15):] *= np.linspace(1, 0, int(SR * 0.15))
out = out / np.abs(out).max() * 0.85
os.makedirs(os.path.dirname(OUT), exist_ok=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libvorbis', '-q:a', '5', OUT], input=(out * 32767).astype('<i2').tobytes(), check=True)
