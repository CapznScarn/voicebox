"""frames/mix.wav + naye sound effects -> voiceover/3am_anim_mix.flac, aur lip-sync data -> data.js
Pehle: python ../delivery_3am.py audio <lines_dir>"""
import json
import subprocess
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SR = 48000


def load(p):
    with wave.open(str(p)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768


tm = json.loads((ROOT / "frames/timings.json").read_text())
s, three, total = tm["starts"], tm["three"], tm["total"]
voice, mix = load(ROOT / "voiceover/3am_voice.wav"), load(ROOT / "frames/mix.wav").copy()
hop = SR // 30
env = np.array([np.sqrt(np.mean(voice[i:i + hop] ** 2)) for i in range(0, len(voice) - hop + 1, hop)])
env = np.clip(env / np.percentile(env, 95), 0, 1)
(HERE / "data.js").write_text("window.DATA=" + json.dumps({**tm, "env": env.round(2).tolist()}) + ";\n")

rng = np.random.default_rng(5)


def tt(d): return np.arange(int(d * SR)) / SR
def smooth(x, k): return np.convolve(x, np.ones(k) / k, "same")


def put(at, x, g):
    i = int(at * SR); x = x[:len(mix) - i]; mix[i:i + len(x)] += x * g


x = tt(3.6)                                                            # scooter + baarish
rpm = 62 - 26 * np.clip(x / 2.3, 0, 1)
ph = 2 * np.pi * np.cumsum(rpm) / SR
put(0, (np.sign(np.sin(ph)) * .5 + np.sin(2 * ph)) * np.clip(1.2 - x / 3, 0, 1) * np.clip(x * 5, 0, 1), .035)
put(0, smooth(rng.normal(size=len(x)), 5) * np.clip((3.6 - x) * 3, 0, 1), .035)
x = tt(.9)                                                             # darwaze ki charr
f = 190 + 90 * np.sin(2 * np.pi * 1.1 * x) + 25 * np.sin(2 * np.pi * 17 * x)
put(s[8] + .8, np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * x / .9) * (.6 + .4 * np.sin(2 * np.pi * 31 * x)), .03)
x = tt(.7)                                                             # kursi khisakna
put(s[6] + .9, smooth(rng.normal(size=len(x)), 40) * np.sin(np.pi * x / .7), .5)
x = tt(.85)                                                            # aakhri cheekh jaisa sting
st = sum(np.sin(2 * np.pi * np.cumsum(f0 * (1 + .25 * x)) / SR) for f0 in (740, 785, 1108, 1175, 1480))
put(three + .95, (st / 5 + .5 * rng.normal(size=len(x))) * np.exp(-2.2 * x), .4)
mix = np.tanh(mix)
mix[int((total - .1) * SR):] *= np.linspace(1, 0, len(mix) - int((total - .1) * SR))
pcm = (mix * 32000).astype("<i2").tobytes()
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-",
                str(ROOT / "voiceover/3am_anim_mix.flac")], input=pcm, check=True)
print("ok", total, len(env))
