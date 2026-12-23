"""Word-by-word captions and the hook box for vertical clips (1080x1920)."""
from pathlib import Path

GREEN = r"\c&H28FF05&"  # ASS colours are BGR
SIZE, ACTIVE = 94, 116
MAX_WORDS, MAX_CHARS = 4, 22

HEADER = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Montserrat Black,{SIZE},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def stamp(t):
    cs = max(0, round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def groups(words):
    group = []
    for w in words:
        if group and (
            len(group) == MAX_WORDS
            or sum(len(g["word"]) + 1 for g in group) + len(w["word"]) > MAX_CHARS
            or w["start"] - group[-1]["end"] > 0.6
            or group[-1]["word"][-1:] in ".?!"
        ):
            yield group
            group = []
        group.append(w)
    if group:
        yield group


def clean(word):
    return word.strip(".,!;:\"\u201c\u201d").upper().replace("{", "(").replace("}", ")").replace("\\", "/")


def line(group, active):
    lengths = [len(clean(w["word"])) + 1 for w in group]
    split = 0
    if sum(lengths) > 14 and len(group) > 1:  # two balanced lines
        split = min(range(1, len(group)), key=lambda i: abs(sum(lengths[:i]) - sum(lengths[i:])))
    out = ""
    for i, w in enumerate(group):
        if i:
            out += r"\N" if i == split else " "
        text = clean(w["word"])
        out += rf"{{\fs{ACTIVE}{GREEN}}}{text}{{\r}}" if i == active else text
    return out


def ass(words, offset, duration):
    """One event per spoken word: the group stays up while the active word moves along."""
    all_groups = list(groups(words))
    rows = []
    for g, group in enumerate(all_groups):
        following = all_groups[g + 1][0]["start"] if g + 1 < len(all_groups) else offset + duration
        for i, w in enumerate(group):
            end = group[i + 1]["start"] if i + 1 < len(group) else min(w["end"] + 0.5, following)
            rows.append(
                f"Dialogue: 0,{stamp(w['start'] - offset)},{stamp(min(end - offset, duration))},Cap,,0,0,0,,"
                rf"{{\pos(540,1545)}}{line(group, i)}"
            )
    return HEADER + "\n".join(rows) + "\n"


def emoji_font():
    for path in ("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", "/System/Library/Fonts/Apple Color Emoji.ttc"):
        if Path(path).exists():
            return path
    return None


def is_emoji(ch):
    return ord(ch) >= 0x1F000 or 0x2600 <= ord(ch) <= 0x27BF


def hook_image(text, fonts, out):
    """White rounded box with black text, wrapped to 750px; simple emoji are drawn in colour."""
    from PIL import Image, ImageDraw, ImageFont

    size, leading, width = 61, 77, 765
    font = ImageFont.truetype(str(Path(fonts) / "Montserrat-Bold.ttf"), size)
    path = emoji_font()
    # These fonts hold bitmaps, so only certain sizes load.
    big = ImageFont.truetype(path, 109 if "Noto" in path else 96) if path else None
    text = "".join(c for c in text if c != "\ufe0f" and (big or not is_emoji(c)))

    def advance(ch_text):
        return sum(size * 1.12 if is_emoji(c) else 0 for c in ch_text) + font.getlength(
            "".join(c for c in ch_text if not is_emoji(c)))

    lines = [""]
    for word in text.split():
        trial = f"{lines[-1]} {word}".strip()
        if advance(trial) <= width:
            lines[-1] = trial
        else:
            lines.append(word)
    box_w = int(max(map(advance, lines))) + 50
    box = Image.new("RGBA", (box_w, leading * len(lines) + 36), (0, 0, 0, 0))
    draw = ImageDraw.Draw(box)
    draw.rounded_rectangle((0, 0, box.width - 1, box.height - 1), 12, fill="white")
    for n, row in enumerate(lines):
        x, y = (box_w - advance(row)) / 2, 18 + n * leading
        run = ""
        for ch in row + "\0":
            if ch != "\0" and not is_emoji(ch):
                run += ch
                continue
            draw.text((x, y + leading / 2), run, font=font, fill="black", anchor="lm")
            x += font.getlength(run)
            run = ""
            if ch != "\0":
                glyph = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
                ImageDraw.Draw(glyph).text((0, 0), ch, font=big, embedded_color=True)
                glyph = glyph.crop(glyph.getbbox())
                glyph.thumbnail((size * 1.08, size * 1.08))
                box.alpha_composite(glyph, (int(x + 2), int(y + (leading - glyph.height) / 2)))
                x += size * 1.12
    box.save(out)
