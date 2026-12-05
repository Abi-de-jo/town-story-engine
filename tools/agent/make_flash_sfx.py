"""Synthesize the time_flash sound (whoosh swell -> shutter click -> burst -> boom -> shimmer). The hit is 0.32 s in,
so place it in plan.json at "wN-0.32".   python tools/agent/make_flash_sfx.py assets/sfx/time_flash.wav
Copy this file to make other sounds: anything saved as assets/sfx/<name>.wav can be used as ["<name>", "wN", gain]."""
import numpy as np, wave, sys
SR = 48000; rs = np.random.RandomState(3)
t = lambda d: np.arange(int(d * SR)) / SR
def lp(x, a):            # one-pole low-pass
    y = np.zeros_like(x); s = 0.0
    for i, v in enumerate(x): s += a * (v - s); y[i] = s
    return y
D = 1.25; out = np.zeros(int(D * SR)); HIT = 0.32          # the flash lands 0.32 s in (place sfx 0.32 s early)
def put(x, at, g=1.0):
    i = int(at * SR); n = min(len(x), len(out) - i); out[i:i + n] += x[:n] * g
# 1 reverse swell: filtered noise rising into the hit
sw = rs.randn(int(HIT * SR)); env = (t(HIT) / HIT) ** 3
sw = (lp(sw, 0.08) * 0.6 + lp(sw, 0.35) * 0.4) * env
put(sw, 0.0, 0.9)
# 2 camera shutter: two sharp clicks
for k, at in enumerate((HIT - 0.006, HIT + 0.045)):
    c = rs.randn(int(0.012 * SR)) * np.exp(-t(0.012) * 400); put(c, at, 0.9 - 0.3 * k)
# 3 flash burst: bright noise crack
b = rs.randn(int(0.25 * SR)) * np.exp(-t(0.25) * 18); b = b - lp(b, 0.15); put(b, HIT, 0.7)
# 4 low boom: pitch-dropping sine
bt = t(0.6); boom = np.sin(2 * np.pi * np.cumsum(90 * np.exp(-bt * 6) + 38) / SR) * np.exp(-bt * 5.5); put(boom, HIT, 1.1)
# 5 shimmer: detuned high chime cluster with slow decay (time slipping away)
st = t(0.9)
sh = sum(np.sin(2 * np.pi * f * st + p) for f, p in ((2093, 0), (2637, 1), (3136, 2), (4186, .5), (2110, 1.4))) / 5
sh *= np.minimum(1, st / 0.01) * np.exp(-st * 4.0) * (1 + 0.3 * np.sin(2 * np.pi * 11 * st))
put(sh, HIT + 0.02, 0.55)
out *= 0.9 / np.max(np.abs(out))
w = wave.open(sys.argv[1], "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
print("wrote", sys.argv[1], "%.2fs" % D)
