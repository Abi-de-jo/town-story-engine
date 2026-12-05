"""Measure a voice: pitch (f0 Hz p10/median/p90) and how much is voiced.
   python tools/agent/voice_pitch.py reference.wav bounce/clips/<name>/audio/vo.wav
   Get a wav from any video:  ffmpeg -i ref.mp4 -vn -ac 1 -ar 24000 ref.wav
"""
import sys, numpy as np, soundfile as sf
def f0(path, t0=0, t1=None):
    x, sr = sf.read(path)
    if x.ndim > 1: x = x.mean(1)
    x = x[int(t0*sr): int(t1*sr) if t1 else None]
    hop, win = int(sr*0.01), int(sr*0.04)
    out, en = [], []
    lo, hi = int(sr/400), int(sr/60)
    for i in range(0, len(x)-win, hop):
        w = x[i:i+win]*np.hanning(win); e = np.sqrt((w**2).mean()); en.append(e)
        if e < 0.01: continue
        ac = np.correlate(w, w, 'full')[win-1:]
        if ac[0] <= 0: continue
        k = lo + np.argmax(ac[lo:hi]);
        if ac[k]/ac[0] > 0.45: out.append(sr/k)
    out = np.array(out)
    en = np.array(en); speech = (en > 0.01).mean()
    return np.percentile(out,[10,50,90]) if len(out) else None, speech
for p in sys.argv[1:]:
    r, sp = f0(p)
    print(p.split('/')[-1], "f0 p10/med/p90 Hz:", np.round(r,1), "voiced frac %.2f" % sp)
