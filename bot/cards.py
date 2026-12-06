"""Carousel slide renderer (1080x1350, Telegram/Instagram 4:5 format).

A slide is a kicker, a title and a list of blocks. Each block is a
(style, text) pair:

    big    - one huge word or phrase (vocabulary cover)
    h      - sub-heading
    p      - normal paragraph
    muted  - smaller grey paragraph
    quote  - example sentence, italic with accent bar
    chip   - small rounded label (e.g. "noun", "collocations")
    good   - correct / band 8 line, green marker
    bad    - wrong / band 6 line, red marker
    gap    - vertical space

Text that does not fit is shrunk automatically.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "fonts"

W, H = 1080, 1350
MARGIN = 88
CONTENT_BOTTOM = H - 150

BG = (14, 20, 38)
CARD = (24, 32, 56)
TEXT = (240, 243, 250)
MUTED = (150, 160, 185)
GOOD = (52, 199, 123)
BAD = (255, 92, 92)

# accent colour per lesson category
ACCENTS = {
    "vocabulary": (255, 184, 0),
    "grammar": (99, 179, 255),
    "reading": (174, 129, 255),
    "writing": (255, 120, 170),
    "speaking": (64, 214, 196),
    "recap": (255, 150, 64),
}

CHANNEL = "@IELTS_C1C2"


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), size)


@dataclass
class _Styles:
    scale: float

    def get(self, style: str):
        s = self.scale
        table = {
            "big": ("InterDisplay-ExtraBold.otf", 118, TEXT, 1.05),
            "title": ("InterDisplay-ExtraBold.otf", 64, TEXT, 1.12),
            "h": ("Inter-Bold.otf", 44, TEXT, 1.25),
            "p": ("Inter-Regular.otf", 38, TEXT, 1.38),
            "muted": ("Inter-Regular.otf", 32, MUTED, 1.38),
            "ipa": ("DejaVuSans.ttf", 32, MUTED, 1.38),
            "quote": ("Inter-Italic.otf", 37, TEXT, 1.38),
            "chip": ("Inter-SemiBold.otf", 28, BG, 1.0),
            "good": ("Inter-Regular.otf", 36, TEXT, 1.36),
            "bad": ("Inter-Regular.otf", 36, TEXT, 1.36),
        }
        fname, size, color, lh = table[style]
        size = max(18, int(size * s))
        return _font(fname, size), color, int(size * lh)


def _wrap(draw: ImageDraw.ImageDraw, text: str, font, width: int) -> list[str]:
    lines: list[str] = []
    for para in text.split("\n"):
        words = para.split(" ")
        line = ""
        for word in words:
            trial = f"{line} {word}".strip()
            if draw.textlength(trial, font=font) <= width:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = word
        lines.append(line)
    return lines


def _layout(draw, blocks, scale: float, dry: bool, accent, top: int) -> int:
    """Draw (or just measure when dry) the blocks. Returns bottom y."""
    st = _Styles(scale)
    y = top
    full = W - 2 * MARGIN
    for style, text in blocks:
        if style == "gap":
            y += int(28 * scale)
            continue
        font, color, lh = st.get(style)
        if style == "chip":
            x = MARGIN
            for label in text.split("|"):
                label = label.strip()
                tw = draw.textlength(label, font=font)
                bw, bh = int(tw + 40 * scale), int(font.size + 26 * scale)
                if x + bw > W - MARGIN:
                    x = MARGIN
                    y += bh + int(14 * scale)
                if not dry:
                    draw.rounded_rectangle([x, y, x + bw, y + bh], radius=bh // 2, fill=accent)
                    draw.text((x + 20 * scale, y + bh / 2), label, font=font, fill=BG, anchor="lm")
                x += bw + int(14 * scale)
            y += int(font.size + 26 * scale) + int(26 * scale)
            continue

        if style == "big":
            while draw.textlength(text, font=font) > full and font.size > 40:
                font = font.font_variant(size=font.size - 4)
                lh = int(font.size * 1.05)
        indent = 0
        if style in ("quote", "good", "bad"):
            indent = int(44 * scale)
        lines = _wrap(draw, text, font, full - indent)
        block_h = lh * len(lines)
        if not dry:
            if style == "quote":
                draw.rounded_rectangle([MARGIN, y + 4, MARGIN + 8, y + block_h - 8], radius=4, fill=accent)
            elif style in ("good", "bad"):
                c = GOOD if style == "good" else BAD
                r = int(13 * scale)
                cx, cy = MARGIN + r, y + lh // 2
                draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
                if style == "good":
                    draw.line([(cx - r * 0.45, cy), (cx - r * 0.1, cy + r * 0.4), (cx + r * 0.5, cy - r * 0.4)],
                              fill=BG, width=max(3, int(4 * scale)))
                else:
                    d = r * 0.4
                    draw.line([(cx - d, cy - d), (cx + d, cy + d)], fill=BG, width=max(3, int(4 * scale)))
                    draw.line([(cx - d, cy + d), (cx + d, cy - d)], fill=BG, width=max(3, int(4 * scale)))
            for i, line in enumerate(lines):
                draw.text((MARGIN + indent, y + i * lh), line, font=font, fill=color)
        y += block_h + int(22 * scale)
    return y


def render_slide(category: str, kicker: str, title: str, blocks: list[tuple[str, str]],
                 index: int, total: int, out: Path) -> Path:
    accent = ACCENTS.get(category, ACCENTS["vocabulary"])
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # decorative accent glow in the corner
    glow = Image.new("RGB", (W, H), BG)
    gd = ImageDraw.Draw(glow)
    for i in range(40, 0, -1):
        a = i / 40
        col = tuple(int(BG[k] + (accent[k] - BG[k]) * (1 - a) * 0.18) for k in range(3))
        gd.ellipse([W - 260 - i * 12, -260 - i * 12, W + 260 + i * 12, 260 + i * 12], fill=col)
    img = Image.blend(img, glow, 1.0)
    draw = ImageDraw.Draw(img)

    # header: kicker + title
    kfont = _font("Inter-SemiBold.otf", 30)
    draw.text((MARGIN, 92), kicker.upper(), font=kfont, fill=accent)
    tfont = _font("InterDisplay-ExtraBold.otf", 56)
    tlines = _wrap(draw, title, tfont, W - 2 * MARGIN)
    if len(tlines) > 2:
        tfont = _font("InterDisplay-ExtraBold.otf", 44)
        tlines = _wrap(draw, title, tfont, W - 2 * MARGIN)[:2]
    for i, line in enumerate(tlines):
        draw.text((MARGIN, 138 + i * int(tfont.size * 1.1)), line, font=tfont, fill=TEXT)

    top = 138 + len(tlines) * int(tfont.size * 1.1) + 48

    # shrink until it fits
    # grow short slides, shrink long ones, so every slide fills the card
    scale = 1.35
    while scale > 0.5 and _layout(draw, blocks, scale, True, accent, top) > CONTENT_BOTTOM:
        scale -= 0.05
    _layout(draw, blocks, scale, False, accent, top)

    # footer: channel handle, progress dots, swipe hint
    ffont = _font("Inter-SemiBold.otf", 28)
    draw.text((MARGIN, H - 92), CHANNEL, font=ffont, fill=MUTED, anchor="lm")
    dot_w = 18
    start = W // 2 - (total * (dot_w + 10)) // 2
    for i in range(total):
        x = start + i * (dot_w + 10)
        fill = accent if i == index else (60, 70, 98)
        w = dot_w * 2 if i == index else dot_w
        if i > index:
            x += dot_w
        draw.rounded_rectangle([x, H - 101, x + w, H - 83], radius=9, fill=fill)
    hint = "swipe →" if index < total - 1 else "save & share"
    draw.text((W - MARGIN, H - 92), hint, font=ffont, fill=MUTED, anchor="rm")

    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "PNG", optimize=True)
    return out
