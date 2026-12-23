"""3 AM Delivery horror reel.
  python delivery_3am.py audio <lines_dir>   voiceover/3am_voice.wav + mix + timings
  python delivery_3am.py preview             frames/preview.png
  python delivery_3am.py render              output/3am_delivery.mp4"""
import json
import math
import subprocess
import sys
import wave
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FR, OUT = ROOT / "frames", ROOT / "output" / "3am_delivery.mp4"
W, H, FPS, SR = 1080, 1920, 30, 48000
BLACK, RED, CREAM, WHITE, GREY = (10, 8, 10), (200, 16, 24), (248, 228, 176), (255, 255, 255), (120, 112, 112)
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
# har line ke baad ka pause (seconds)
GAPS = [.12, .35, .1, .08, .35, .05, .3, .5, .1, .4, .3, .55, 2.6]


# ---------- audio ----------
def audio(lines_dir):
    files = sorted(Path(lines_dir).glob("*.wav"))
    assert len(files) == len(GAPS)
    t, starts, ends, parts = .1, [], [], []
    for f, gap in zip(files, GAPS):
        # thodi bhaari awaaz, speed same
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-af",
                              "rubberband=pitch=0.92,highpass=f=60", "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.float32)
        loud = np.flatnonzero(np.abs(a) > .012)
        a = a[max(0, loud[0] - 1200):loud[-1] + 3600].copy()
        a[-1200:] *= np.linspace(1, 0, 1200)
        a *= .1 / np.sqrt(np.mean(a ** 2))
        starts.append(round(t, 3)); parts.append((t, a))
        t += len(a) / SR
        ends.append(round(t, 3)); t += gap
    total = math.ceil(t * FPS) / FPS
    n = round(total * SR)
    voice, fx = np.zeros(n), np.zeros(n)
    rng = np.random.default_rng(3)

    def put(buf, at, s, g=1.0):
        i = int(at * SR); s = s[:max(0, n - i)]; buf[i:i + len(s)] += s * g

    def tt(d): return np.arange(int(d * SR)) / SR
    for at, a in parts:
        put(voice, at, a)
    x = tt(1.8)
    ding = sum(np.sin(2 * np.pi * f * x) * g for f, g in ((659, 1), (1318, .4), (1980, .15))) * np.exp(-3 * x)
    dong = sum(np.sin(2 * np.pi * f * x) * g for f, g in ((523, 1), (1046, .4), (1570, .15))) * np.exp(-2.5 * x)
    x = tt(.05); tick = rng.normal(size=len(x)) * np.exp(-160 * x) + np.sin(2 * np.pi * 2100 * x) * np.exp(-110 * x)
    x = tt(.4); thump = np.sin(2 * np.pi * (48 * x + 2 * (1 - np.exp(-25 * x)))) * np.exp(-12 * x)
    x = tt(.35); wh = rng.normal(size=len(x)); wh = np.convolve(wh, np.ones(18) / 18, "same") * np.sin(np.pi * x / .35) ** 2
    x = tt(.12); pop = np.sin(2 * np.pi * (300 * x + 1800 * x * x)) * np.exp(-35 * x)
    x = tt(1.6); hit = (np.sin(2 * np.pi * 41 * x) + .5 * sum(np.sin(2 * np.pi * f * x) for f in (311, 330, 349, 466)) / 2) * np.exp(-2.6 * x)
    x = np.arange(n) / SR
    drone = (np.sin(2 * np.pi * 55 * x) + .7 * np.sin(2 * np.pi * 58.3 * x) + .3 * np.sin(2 * np.pi * 110.7 * x))
    fx += drone * (.018 + .03 * x / total) * (1 + .3 * np.sin(2 * np.pi * .13 * x))
    s = starts
    three = total - 1.75
    for k in np.arange(0, three, 1.0):
        put(fx, k, tick, .05)
    for i in (2, 5, 8, 10, 12):
        put(fx, s[i] - .15, wh, .35)
    for i in (1, 3, 4, 6):
        put(fx, s[i], pop, .16)
    put(fx, s[2] + .15, ding, .05)
    k = s[8]
    while k < three - .3:
        put(fx, k, thump, .28); put(fx, k + .24, thump, .18)
        k += .95 if k < s[10] else .72
    put(fx, s[11] + 1.0, hit, .22)
    put(fx, 0, hit, .12)
    put(fx, three, hit, .2); put(fx, three + .15, ding, .22); put(fx, three + .65, dong, .22)
    fx[-2400:] *= np.linspace(1, 0, 2400)

    def save(p, a):
        with wave.open(str(p), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes())
    save(ROOT / "voiceover" / "3am_voice.wav", voice * 1.6)
    save(FR / "mix.wav", np.tanh((voice * 1.6 + fx) * 1.1) * .85)
    (FR / "timings.json").write_text(json.dumps(dict(starts=s, ends=ends, total=total, three=three)))
    print("total", total, "starts", s)


# ---------- visuals ----------
@lru_cache(None)
def T():
    return json.loads((FR / "timings.json").read_text())


@lru_cache(None)
def font(size):
    return ImageFont.truetype(FONT, size)


def ease(p):
    p = max(0., min(1., p)); return 1 - (1 - p) ** 3


@lru_cache(None)
def sprite(txt, size, col, outline=False):
    x0, y0, x1, y1 = font(size).getbbox(txt, anchor="ls", stroke_width=5 if outline else 0)
    im = Image.new("RGBA", (x1 - x0 + 4, y1 - y0 + 4), col + (0,))
    ImageDraw.Draw(im).text((2 - x0, 2 - y0), txt, font=font(size), anchor="ls",
                            fill=col + (0,) if outline else col, stroke_width=5 if outline else 0, stroke_fill=col)
    return im


def paste(img, sp, x, y, a=1.):
    if a <= 0: return
    m = sp.getchannel("A")
    img.paste(sp.convert("RGB"), (int(x), int(y)), m.point(lambda v: int(v * a)) if a < 1 else m)


def text(img, txt, y, size, t, at, col=WHITE, outline=False, x=None, dur=.28):
    """y = text ka top; x None = center. Slide-up + fade."""
    p = ease((t - at) / dur)
    if t < at: return
    sp = sprite(txt, size, col, outline)
    while sp.width > W - 160:                               # margin se bahar na jaye
        size -= 4
        sp = sprite(txt, size, col, outline)
    paste(img, sp, (W - sp.width) / 2 if x is None else x, y + 70 * (1 - p), p)


def pop(img, card, cx, cy, t, at):
    if t < at: return
    p = (t - at) / .3
    s = 1 if p >= 1 else 1 + 2.70158 * (p - 1) ** 3 + 1.70158 * (p - 1) ** 2
    s = max(.05, s)
    c = card if s == 1 else card.resize((max(1, int(card.width * s)), max(1, int(card.height * s))))
    paste(img, c, cx - c.width / 2, cy - c.height / 2, min(1, p * 2))


@lru_cache(None)
def glow(cx, cy, r, col, k):
    yy, xx = np.mgrid[0:H // 8, 0:W // 8] * 8
    g = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r))[..., None] * k
    a = np.array(BLACK) * (1 - g) + np.array(col) * g
    return Image.fromarray(a.clip(0, 255).astype("uint8")).resize((W, H), Image.BICUBIC)


@lru_cache(None)
def bag():
    im = Image.new("RGBA", (420, 480)); d = ImageDraw.Draw(im)
    d.arc((130, 10, 290, 190), 180, 360, fill=CREAM, width=18)
    d.polygon([(20, 100), (400, 100), (375, 470), (45, 470)], fill=RED)
    d.polygon([(20, 100), (400, 100), (396, 150), (24, 150)], fill=(140, 8, 14))
    d.ellipse((130, 210, 290, 370), fill=CREAM)
    d.text((210, 292), "?", font=font(130), fill=RED, anchor="mm")
    return im


@lru_cache(None)
def notif():
    im = Image.new("RGBA", (900, 210)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 899, 209), 44, fill=(44, 38, 42))
    d.rounded_rectangle((34, 45, 154, 165), 28, fill=RED)
    d.text((94, 105), "!", font=font(80), fill=WHITE, anchor="mm")
    d.text((190, 78), "Food Delivery", font=font(42), fill=WHITE, anchor="lm")
    d.text((190, 138), "Aapka order aa gaya hai", font=font(40), fill=CREAM, anchor="lm")
    d.text((866, 78), "3:00", font=font(34), fill=GREY, anchor="rm")
    return im


@lru_cache(None)
def bill(rows, title="BILL"):
    im = Image.new("RGBA", (840, 230 + 130 * len(rows))); d = ImageDraw.Draw(im); h = im.height
    d.rectangle((0, 0, 839, h - 24), fill=CREAM)
    for x in range(0, 840, 40):
        d.polygon([(x, h - 25), (x + 40, h - 25), (x + 20, h - 1)], fill=CREAM)
    d.text((420, 85), title, font=font(84), fill=BLACK, anchor="mm")
    d.line((50, 155, 790, 155), fill=BLACK, width=5)
    for i, (a, b) in enumerate(rows):
        y = 225 + 130 * i
        d.text((60, y), a, font=font(50), fill=(90, 74, 60), anchor="lm")
        if b:
            w = d.textlength(b, font=font(62))
            d.rectangle((764 - w, y - 48, 796, y + 48), fill=RED)
            d.text((780, y), b, font=font(62), fill=WHITE, anchor="rm")
    return im


@lru_cache(None)
def plate():
    im = Image.new("RGBA", (400, 400)); d = ImageDraw.Draw(im)
    d.ellipse((5, 5, 395, 395), fill=CREAM); d.ellipse((60, 60, 340, 340), fill=(222, 196, 140))
    d.ellipse((120, 130, 240, 250), fill=RED); d.ellipse((200, 180, 290, 270), fill=(150, 80, 20))
    return im


@lru_cache(None)
def ghost(scale):
    """Lambe baalon wali parchhai."""
    im = Image.new("RGBA", (600, 1100)); d = ImageDraw.Draw(im); c = (2, 1, 2, 255)
    d.ellipse((190, 40, 410, 330), fill=c)
    d.polygon([(195, 170), (405, 170), (450, 620), (150, 620)], fill=c)
    d.polygon([(200, 360), (400, 360), (530, 520), (560, 1100), (40, 1100), (70, 520)], fill=c)
    fade = Image.new("L", im.size, 255); fd = ImageDraw.Draw(fade)
    for y in range(750, 1100): fd.line((0, y, 600, y), fill=int(255 * (1100 - y) / 350))
    im.putalpha(Image.composite(im.getchannel("A"), Image.new("L", im.size), fade))
    im = im.filter(ImageFilter.GaussianBlur(5))
    return im.resize((int(600 * scale), int(1100 * scale)))


@lru_cache(None)
def doorway(opened):
    img = Image.new("RGB", (W, H), BLACK); d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 300, 760, 780, 1500
    d.rectangle((x0 - 26, y0 - 26, x1 + 26, y1), fill=(52, 34, 32))
    if opened:
        d.rectangle((x0, y0, x1, y1), fill=(196, 150, 84))
        d.polygon([(x0, y1), (x1, y1), (x1 + 150, 1660), (x0 - 150, 1660)], fill=(66, 48, 32))
        k = (20, 14, 14)                                   # delivery wala
        d.ellipse((470, 890, 610, 1060), fill=k); d.pieslice((466, 872, 614, 1010), 180, 360, fill=RED); d.rounded_rectangle((440, 930, 614, 950), 8, fill=RED)
        d.rounded_rectangle((420, 1050, 660, 1500), 60, fill=k)
        d.rectangle((590, 1230, 730, 1390), fill=RED)
        img = img.filter(ImageFilter.GaussianBlur(2))
    else:
        d.rectangle((x0, y0, x1, y1), fill=(96, 26, 26))
        for yy in (800, 1160):
            d.rectangle((x0 + 50, yy, x1 - 50, yy + 290), outline=(58, 14, 14), width=10)
        d.ellipse((705, 1110, 755, 1160), fill=CREAM)
        d.rectangle((x0, y1 - 14, x1, y1), fill=(240, 190, 110))
    return img


@lru_cache(None)
def grain():
    r = np.random.default_rng(1).normal(0, 5, (H + 64, W + 64, 1)).astype(np.int16)
    yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]
    v = (1 - .38 * np.clip((xx ** 2 + yy ** 2) / 2, 0, 1) ** 1.3)[..., None].astype(np.float32)
    return r, v


def clock(img, s, t, col=WHITE, y=560, colon=True):
    a, b = s.split(":")
    A, B, C = sprite(a, 330, col), sprite(b, 330, col), sprite(":", 330, col)
    x = (W - A.width - B.width - C.width - 60) / 2
    paste(img, A, x, y)
    if colon: paste(img, C, x + A.width + 30, y + 45)
    paste(img, B, x + A.width + C.width + 60, y)


def bar(img, i, t):
    """RAAT 1 / 2 / 3 progress"""
    s = T()["starts"]; d = ImageDraw.Draw(img); marks = [s[2], s[5], s[8], s[12]]
    for k in range(3):
        x = 80 + 316 * k
        p = max(0., min(1., (t - marks[k]) / (marks[k + 1] - marks[k])))
        d.rounded_rectangle((x, 1558, x + 288, 1570), 6, fill=(70, 58, 60))
        if p > .03: d.rounded_rectangle((x, 1558, x + 288 * p, 1570), 6, fill=RED)
        d.text((x, 1545), f"RAAT {k + 1}", font=font(30), fill=WHITE if p > 0 else GREY, anchor="ls")


def pill(img, txt, y, t, at):
    c = Image.new("RGBA", (300, 92)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, 299, 91), 46, fill=RED); d.text((150, 47), txt, font=font(46), fill=WHITE, anchor="mm")
    pop(img, c, W / 2, y, t, at)


def frame(i):
    t = i / FPS; s, e, three = T()["starts"], T()["ends"], T()["three"]
    sc = sum(t >= x - .08 for x in s) - 1
    flick = .75 + .25 * math.sin(t * 9) * math.sin(t * 23)
    if sc <= 1:
        img = glow(540, 720, 420, (120, 8, 14), .55).copy()
        clock(img, "3:00", t, RED, 380, t % 1 < .6)
        text(img, "HAR RAAT", 270, 84, t, -1, WHITE)
        if sc <= 0:
            pop(img, bag(), 540, 1010 + 8 * math.sin(t * 3), t, -1)
            text(img, "FOOD DELIVERY", 1330, 104, t, s[0] + 1.3)
        else:
            text(img, "ORDER", 860, 210, t, s[1] - .08)
            text(img, "KISNE", 1070, 210, t, s[1] + .15, outline=True)
            text(img, "KIYA?", 1280, 210, t, s[1] + .4, RED)
    elif sc == 2:
        img = glow(540, 500, 380, (110, 80, 50), .4).copy()
        pill(img, "RAAT 1", 330, t, s[2] - .08)
        pop(img, notif(), 540, 580, t, s[2] + .1)
        text(img, "GALAT", 860, 230, t, s[2] + 1.0)
        text(img, "ADDRESS?", 1110, 170, t, s[2] + 1.35, outline=True)
    elif sc in (3, 4):
        img = glow(540, 750, 450, (110, 80, 50), .4).copy()
        pill(img, "RAAT 1", 330, t, 0)
        rows = (("NAAM", "MERA" if t > s[3] + .8 else ""), ("ADDRESS", "MERA" if t > s[4] + .5 else ""))
        pop(img, bill(rows), 540, 740, t, s[3] - .08)
        if sc == 3: text(img, "NAAM MERA", 1200, 140, t, s[3] + .8)
        else: text(img, "ADDRESS BHI", 1200, 122, t, s[4] - .05); text(img, "MERA.", 1350, 140, t, s[4] + .5, RED)
    elif sc in (5, 6):
        img = glow(540, 800, 450, (120, 8, 14), .45).copy()
        pill(img, "RAAT 2", 330, t, s[5] - .08)
        text(img, "PHIR WAHI", 440, 150, t, s[5] + .5)
        text(img, "ORDER", 610, 210, t, s[5] + 1.0, RED)
        if sc == 6:
            pop(img, plate(), 310, 1050, t, s[6] - .05); pop(img, plate(), 770, 1050, t, s[6] + .2)
            text(img, "2 LOG KA KHANA", 1310, 120, t, s[6] + .1)
    elif sc == 7:
        img = Image.new("RGB", (W, H), (3, 2, 3))
        text(img, "MAIN TOH", 690, 110, t, s[7] + .2, GREY)
        text(img, "AKELE", 850, 250, t, s[7] + .85)
        text(img, "REHTA HOON.", 1110, 110, t, s[7] + 1.3, GREY)
    elif sc in (8, 9):
        img = doorway(sc == 9 or t > s[8] + 1.5).copy()
        pill(img, "RAAT 3", 300, t, s[8] - .08)
        if sc == 8: text(img, "MAINE POOCHA", 440, 118, t, s[8] + 1.5)
        else:
            text(img, "ORDER KARTA", 400, 128, t, s[9] - .05); text(img, "KAUN HAI?", 550, 160, t, s[9] + .7, RED)
    elif sc == 10:
        img = doorway(True).copy()
        p = ease((t - s[10]) / (s[11] - s[10]))
        z = 1 + .35 * p; w, h = W / z, H / z                 # delivery wale par dheere zoom
        x, y = (W - w) / 2, (970 - h / 2) * p
        img = img.crop((int(x), int(max(0, y)), int(x + w), int(max(0, y) + h))).resize((W, H))
        text(img, "USNE MERE", 290, 130, t, s[10]); text(img, "PEECHE DEKHA", 440, 122, t, s[10] + .5, RED)
    elif sc == 11:
        reveal = s[11] + 1.0
        if t < reveal:
            img = Image.new("RGB", (W, H), (3, 2, 3))
            text(img, "“WAHI...", 800, 200, t, s[11], CREAM)
        else:
            img = glow(540, 900, 430, (175, 10, 18), .55 + .35 * (int(flick * 3) / 3)).copy()
            q = t - reveal; g = ghost(round(1 + min(.25, q * .1), 2))
            paste(img, g, 540 - g.width / 2, 560 - (g.height - 1100) * .3)
            d = ImageDraw.Draw(img); ey = 560 + 190 * g.width / 600 - (g.height - 1100) * .3
            for dx in (-42, 42):
                d.ellipse((540 + dx - 11, ey - 7, 540 + dx + 11, ey + 7), fill=WHITE)
            text(img, "AAPKE", 290, 130, t, reveal, WHITE, dur=.1)
            text(img, "PEECHE.”", 1290, 205, t, reveal + .15, WHITE, dur=.1)
    else:
        hit = t >= three
        img = glow(540, 720, 420, (170, 8, 14) if hit else (60, 40, 40), .6 if hit else .4).copy()
        clock(img, "3:00" if hit else "2:59", t, RED if hit else WHITE, 620, hit or t % 1 < .6)
        text(img, "ABHI", 440, 120, t, s[12])
        if hit: text(img, "DING DONG", 1100, 150, t, three + .15, WHITE)
        if t > T()["total"] - .3: img = Image.new("RGB", (W, H), (0, 0, 0))
    if 2 <= sc <= 9 and sc != 7: bar(img, i, t)
    r, v = grain(); ox, oy = (i * 37) % 64, (i * 53) % 64
    a = np.asarray(img, np.float32) * v + r[oy:oy + H, ox:ox + W]
    shake = 0
    for at in (s[11] + 1.0, three):
        if 0 <= t - at < .35: shake = int(18 * (1 - (t - at) / .35) * (-1) ** i)
    return np.roll(a.clip(0, 255).astype(np.uint8), shake, 1)


def segment(job):
    k, a, b = job; p = FR / f"seg{k:02d}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                           "-threads", "1", "-pix_fmt", "yuv420p", str(p)], stdin=subprocess.PIPE)
    for i in range(a, b): ff.stdin.write(frame(i).tobytes())
    ff.stdin.close(); assert ff.wait() == 0
    return p


def render():
    n = round(T()["total"] * FPS); step = math.ceil(n / 8)
    jobs = [(k, a, min(n, a + step)) for k, a in enumerate(range(0, n, step))]
    with ProcessPoolExecutor(4) as ex: segs = list(ex.map(segment, jobs))
    (FR / "list.txt").write_text("".join(f"file '{p}'\n" for p in segs))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(FR / "list.txt"),
                    "-i", str(FR / "mix.wav"), "-c:v", "libx264", "-preset", "fast", "-crf", "23", "-maxrate", "9M", "-bufsize", "18M",
                    "-vf", "hqdn3d=3:3:4:4", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR),
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(OUT)], check=True)
    print(OUT, n, "frames")


def preview():
    s = T()["starts"]
    ts = [0, s[0] + 2.2, s[1] + 1, s[2] + 2, s[4] + 1, s[6] + 1, s[7] + 1.8, s[8] + 1, s[9] + 1.3, s[10] + 2.2, s[11] + 1.6, T()["three"] + .7]
    sheet = Image.new("RGB", (6 * 330, 2 * 587))
    for k, t in enumerate(ts):
        sheet.paste(Image.fromarray(frame(int(t * FPS))).resize((324, 576)), (k % 6 * 330, k // 6 * 587))
    sheet.save(FR / "preview.png")


if __name__ == "__main__":
    {"audio": audio, "preview": preview, "render": render}[sys.argv[1]](*sys.argv[2:])
