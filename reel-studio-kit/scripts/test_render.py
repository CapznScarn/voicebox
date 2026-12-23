"""Setup check: 3 second ka 1080x1920 sample -> output/test.mp4"""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H, FPS, SECS = 1080, 1920, 30, 3
CREAM, RED, WHITE, DARK = "#F8E4B0", "#AC080E", "#FFFFFF", "#1E1410"
FONT_DIRS = ["/usr/share/fonts/opentype/inter", str(ROOT / "assets")]


def font(size):
    for d in FONT_DIRS:
        for name in ("Inter-Black.otf", "Inter-Black.ttf", "Poppins-Bold.ttf"):
            if (Path(d) / name).exists():
                return ImageFont.truetype(str(Path(d) / name), size)
    raise SystemExit("Font nahi mila: Inter-Black ya Poppins-Bold ko assets/ mein daalo")


BIG, SMALL = font(170), font(44)


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def frame(i):
    t = i / FPS
    red = t >= 1.5
    bg, fg, hi = (RED, CREAM, WHITE) if red else (CREAM, DARK, RED)
    pill, lines = ("STEP 02", ["REEL", "BANAO"]) if red else ("STEP 01", ["SETUP", "READY"])
    local = t - 1.5 if red else t
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((80, 560, 340, 650), 45, fill=hi)
    d.text((210, 605), pill, font=SMALL, fill=bg, anchor="mm")
    for n, line in enumerate(lines):
        p = ease((local - 0.12 * n) / 0.4)
        layer = Image.new("RGBA", (W, H))
        ImageDraw.Draw(layer).text((80, 720 + 190 * n + 120 * (1 - p)), line,
                                   font=BIG, fill=hi if n else fg)
        img.paste(layer, (0, 0), layer.getchannel("A").point(lambda a: int(a * p)))
    # progress bar, neeche ke 340 px safe zone se upar
    d.rounded_rectangle((80, 1530, 1000, 1546), 8, outline=fg, width=2)
    d.rounded_rectangle((80, 1530, 96 + 904 * (i + 1) / (FPS * SECS), 1546), 8, fill=hi)
    return img


def main():
    out = ROOT / "output" / "test.mp4"
    beep = "sine=f=660:r=48000:d=3,volume='0.5*exp(-8*mod(t,1.5))':eval=frame"
    p = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i", beep,
         "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(out)],
        stdin=subprocess.PIPE)
    for i in range(FPS * SECS):
        p.stdin.write(frame(i).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg fail hua")
    print(out)


if __name__ == "__main__":
    main()
