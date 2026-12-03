import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from script import LINES
V = sys.argv[1] if len(sys.argv) > 1 else "am_michael"
k = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
sr = 24000; out = [np.zeros(int(.5 * sr), np.float32)]; t = .5; tl = []
for sc, key, say, cap, gap in LINES:
    a, sr = k.create(say, voice=V, speed=1.05, lang="en-us")
    # trim leading/trailing silence
    nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, nz[0] - 600): nz[-1] + 1200]
    tl.append(dict(scene=sc, key=key, cap=cap, start=round(t, 3), dur=round(len(a) / sr, 3)))
    out += [a, np.zeros(int(gap * sr), np.float32)]; t += len(a) / sr + gap
v = np.concatenate(out); sf.write("voice.wav", v, sr)
json.dump(dict(total=round(t, 3), lines=tl), open("timeline.json", "w"), indent=1)
print("total", round(t, 1))
