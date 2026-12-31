"""New Year 2027 greeting + contest winners cards.

    python -m bot.newyear                                   # greeting card only
    python -m bot.newyear --winners "Ali V." "Madina K." "Jasur T."
"""
from __future__ import annotations

import argparse
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from .cards import BG, CHANNEL, MUTED, TEXT, W, H, _font, _wrap

ROOT = Path(__file__).resolve().parent.parent
GOLD = (255, 200, 87)
MEDALS = [(255, 200, 87), (205, 214, 230), (222, 150, 92)]


def _base(seed: int) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    glow = Image.new("RGB", (W, H), BG)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W / 2 - 520, 140, W / 2 + 520, 1000], fill=(60, 48, 30))
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(160)), 1.0)
    d = ImageDraw.Draw(img)
    rng = random.Random(seed)
    for _ in range(260):  # snow / sparkles
        x, y, r = rng.randint(0, W), rng.randint(0, H), rng.choice([1, 2, 2, 3, 4])
        if 90 < x < W - 90 and 150 < y < H - 130:  # keep text area clean
            continue
        c = rng.choice([(255, 255, 255), GOLD, (180, 200, 255)])
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    return img


def _footer(d: ImageDraw.ImageDraw) -> None:
    f = _font("Inter-SemiBold.otf", 30)
    d.text((W / 2, H - 90), CHANNEL, font=f, fill=MUTED, anchor="mm")


def greeting(out: Path) -> Path:
    img = _base(2027)
    d = ImageDraw.Draw(img)
    d.text((W / 2, 250), "HAPPY NEW YEAR", font=_font("Inter-SemiBold.otf", 46), fill=GOLD, anchor="mm")
    d.text((W / 2, 470), "2027", font=_font("InterDisplay-ExtraBold.otf", 300), fill=TEXT, anchor="mm")
    d.text((W / 2, 690), "Yangi yilingiz muborak!", font=_font("InterDisplay-ExtraBold.otf", 72), fill=TEXT, anchor="mm")
    body = ("Yangi yil sizga yangi bilimlar, yuqori IELTS ballari va katta "
            "g'alabalar olib kelsin. Biz bilan birga o'rganganingiz uchun rahmat!")
    f = _font("Inter-Regular.otf", 40)
    for i, line in enumerate(_wrap(d, body, f, W - 220)):
        d.text((W / 2, 810 + i * 58), line, font=f, fill=TEXT, anchor="mm")
    d.rounded_rectangle([W / 2 - 300, 1060, W / 2 + 300, 1150], radius=45, fill=GOLD)
    d.text((W / 2, 1105), "May your band score be 9.0", font=_font("Inter-Bold.otf", 36), fill=BG, anchor="mm")
    _footer(d)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "PNG", optimize=True)
    return out


def winners(names: list[str], out: Path) -> Path:
    img = _base(1)
    d = ImageDraw.Draw(img)
    d.text((W / 2, 180), "KONKURS NATIJALARI", font=_font("Inter-SemiBold.otf", 44), fill=GOLD, anchor="mm")
    d.text((W / 2, 290), "G'oliblar", font=_font("InterDisplay-ExtraBold.otf", 110), fill=TEXT, anchor="mm")
    y = 430
    big = len(names) <= 3
    row_h = 190 if big else max(80, int(760 / len(names)))
    for i, name in enumerate(names):
        col = MEDALS[i] if i < 3 else MUTED
        d.rounded_rectangle([110, y, W - 110, y + row_h - 30], radius=36, fill=(28, 36, 62))
        cy = y + (row_h - 30) / 2
        r = (row_h - 30) * 0.32
        d.ellipse([170 - r, cy - r, 170 + r, cy + r], fill=col)
        d.text((170, cy), str(i + 1), font=_font("InterDisplay-ExtraBold.otf", int(r * 1.2)), fill=BG, anchor="mm")
        size = 56 if big else max(30, int(row_h * 0.33))
        f = _font("Inter-Bold.otf", size)
        while d.textlength(name, font=f) > W - 420 and size > 26:
            size -= 2
            f = _font("Inter-Bold.otf", size)
        d.text((250, cy), name, font=f, fill=TEXT, anchor="lm")
        y += row_h
    d.text((W / 2, H - 200), "Taqdirlash: 1-yanvar, 2027", font=_font("Inter-SemiBold.otf", 40), fill=GOLD, anchor="mm")
    _footer(d)
    img.save(out, "PNG", optimize=True)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--winners", nargs="*", default=[])
    ap.add_argument("--out", default=str(ROOT / "out" / "newyear"))
    a = ap.parse_args()
    out = Path(a.out)
    print(greeting(out / "01-greeting.png"))
    if a.winners:
        print(winners(a.winners, out / "02-winners.png"))


if __name__ == "__main__":
    main()
