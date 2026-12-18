import numpy as np, subprocess, sys, os
from scipy.signal import butter, lfilter, sosfilt

SR = 44100
OUT = sys.argv[1] if len(sys.argv) > 1 else "res/assets/deadmeridian/sounds/feel"
rng = np.random.default_rng(7)


def t(d):
    return np.arange(int(d * SR)) / SR


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "high", fs=SR, output="sos"), x)


def save(name, x, peak=0.9):
    x = x / (np.abs(x).max() + 1e-9) * peak
    raw = f"/tmp/{name}.f32"
    x.astype(np.float32).tofile(raw)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", raw,
                    "-c:a", "libvorbis", "-q:a", "6", os.path.join(OUT, name + ".ogg")], check=True)
    os.remove(raw)


def whiz(seed, length):
    r = np.random.default_rng(seed)
    tt = t(length)
    n = len(tt)
    centre = length * r.uniform(0.32, 0.45)
    env = np.exp(-((tt - centre) / (length * 0.16)) ** 2)
    f = 2600 - 1700 / (1 + np.exp(-(tt - centre) / 0.018))
    phase = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(phase) * 0.35 + np.sin(phase * 1.97) * 0.12
    noise = r.standard_normal(n)
    hiss = np.zeros(n)
    for i in range(0, n, 256):
        seg = slice(i, min(n, i + 768))
        fc = f[min(n - 1, i)]
        hiss[seg] += bp(noise[seg], fc * 0.6, min(fc * 1.8, 18000)) * np.hanning(len(noise[seg]))
    crack = np.zeros(n)
    c0 = int(centre * SR) - int(0.004 * SR)
    k = np.arange(int(0.006 * SR))
    crack[c0:c0 + len(k)] = hp(r.standard_normal(len(k)), 2500) * np.exp(-k / (0.0012 * SR))
    pan = (tone * 0.6 + hiss * 0.9) * env + crack * 1.4
    return pan


for i in range(4):
    save(f"whiz{i + 1}", whiz(10 + i, 0.42 + 0.04 * i), 0.85)

tt = t(4.5)
ring = (np.sin(2 * np.pi * 3870 * tt) + 0.55 * np.sin(2 * np.pi * 3911 * tt) + 0.12 * np.sin(2 * np.pi * 7742 * tt))
env = np.minimum(1, tt / 0.04) * np.exp(-tt / 1.6) * (1 - np.clip((tt - 4.0) / 0.5, 0, 1))
hum = lp(rng.standard_normal(len(tt)), 300) * 0.25 * np.exp(-tt / 0.8)
save("ringing", ring * env * 0.5 + hum, 0.8)


def thump(f0, f1, d, amp):
    tt = t(d)
    f = f1 + (f0 - f1) * np.exp(-tt / 0.02)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / (d * 0.28)) * amp


beat = np.zeros(int(0.75 * SR))
a = thump(95, 48, 0.22, 1.0)
b = thump(85, 42, 0.2, 0.7)
beat[:len(a)] += a
o = int(0.24 * SR)
beat[o:o + len(b)] += b
beat = lp(beat, 220) + lp(rng.standard_normal(len(beat)), 120) * 0.04 * np.exp(-t(0.75) / 0.2)
save("heartbeat", beat, 0.95)

for i in range(3):
    r = np.random.default_rng(30 + i)
    d = 0.32
    tt = t(d)
    body = thump(120 + 20 * i, 55, d, 1.0)
    slap = bp(r.standard_normal(len(tt)), 300, 2400) * np.exp(-tt / 0.018) * 0.9
    crunch = hp(r.standard_normal(len(tt)), 1800) * np.exp(-tt / 0.006) * 0.5
    save(f"impact{i + 1}", lp(body, 400) + slap + crunch, 0.92)


def breath(seed, d, inhale):
    r = np.random.default_rng(seed)
    tt = t(d)
    n = r.standard_normal(len(tt))
    body = bp(n, 350, 1300) * 0.8 + bp(n, 1600, 3200) * 0.35 + bp(n, 180, 420) * 0.4
    shape = np.sin(np.pi * np.clip(tt / d, 0, 1)) ** (1.3 if inhale else 0.8)
    if not inhale:
        shape *= np.exp(-tt / (d * 0.9))
    return body * shape


save("breath_in", breath(50, 0.9, True), 0.6)
save("breath_out", breath(51, 1.1, False), 0.6)
print("ok")
