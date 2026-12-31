"""Daily poster: picks today's lesson, renders the carousel, posts to the channel.

    python -m bot.post                       # post today's lesson (needs env vars)
    python -m bot.post --dry-run             # render images to out/, print posts, send nothing
    python -m bot.post --dry-run --type reading
    python -m bot.post --preview-all         # render one lesson of every type to out/

Env: TELEGRAM_BOT_TOKEN, TELEGRAM_CHANNEL (e.g. @IELTS_C1C2)
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import random
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

from . import formats
from .cards import render_slide
from .telegram import Telegram

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
STATE = ROOT / "state.json"
OUT = ROOT / "out"
TZ = ZoneInfo("Asia/Tashkent")

# Monday=0 ... Sunday=6
SCHEDULE = {
    0: "vocabulary",
    1: "grammar",
    2: "reading",
    3: "vocabulary",
    4: "writing",
    5: "speaking",
    6: "recap",
}


def load_content(category: str) -> list[dict]:
    return json.loads((CONTENT / f"{category}.json").read_text(encoding="utf-8"))


def load_state() -> dict:
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return {"pointers": {}, "history": []}


def save_state(state: dict) -> None:
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def word_bank() -> dict[str, dict]:
    return {w["word"]: w for item in load_content("vocabulary") for w in item["words"]}


def build(category: str, state: dict, today: dt.date, rng: random.Random) -> tuple[formats.Lesson, str]:
    if category == "recap":
        hist = state["history"]

        def words_between(lo: int, hi: int) -> list[str]:
            out = []
            for h in hist:
                age = (today - dt.date.fromisoformat(h["date"])).days
                if lo <= age <= hi:
                    out += h.get("words", [])
            return out

        lesson = formats.recap(word_bank(), words_between(1, 7), words_between(18, 28), rng)
        return lesson, f"recap-{today.isoformat()}"

    items = load_content(category)
    used = {h["id"] for h in state["history"]}
    ptr = state["pointers"].get(category, 0)
    # next item not posted yet; when the bank runs out, start again from the beginning
    order = list(range(ptr, len(items))) + list(range(0, ptr))
    idx = next((i for i in order if items[i]["id"] not in used), ptr % len(items))
    if items[idx]["id"] in used:
        print(f"⚠️  All {category} items were already posted — repeating. Add new content!", file=sys.stderr)
    state["pointers"][category] = (idx + 1) % len(items)
    item = items[idx]
    return formats.BUILDERS[category](item, rng), item["id"]


def render(lesson: formats.Lesson, folder: Path) -> list[Path]:
    paths = []
    n = len(lesson.slides)
    for i, s in enumerate(lesson.slides):
        paths.append(render_slide(lesson.category, s.kicker, s.title, s.blocks, i, n,
                                  folder / f"{i + 1:02d}.png"))
    return paths


def publish(tg: Telegram, lesson: formats.Lesson, images: list[Path]) -> None:
    if len(lesson.caption) <= 1024:
        tg.album(images[:10], lesson.caption)
    else:
        tg.album(images[:10])
        tg.message(lesson.caption)
    for action in lesson.after:
        kind = action[0]
        if kind == "quiz":
            tg.quiz(*action[1:])
        elif kind == "poll":
            tg.poll(*action[1:])
        elif kind == "message":
            tg.message(action[1])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--type", choices=[*formats.BUILDERS, "recap"])
    ap.add_argument("--preview-all", action="store_true")
    args = ap.parse_args()

    now = dt.datetime.now(TZ)
    today = now.date()
    rng = random.Random(today.isoformat())

    if args.preview_all:
        state = {"pointers": {}, "history": []}
        for cat in [*formats.BUILDERS, "recap"]:
            lesson, _ = build(cat, state, today, rng)
            imgs = render(lesson, OUT / "preview" / cat)
            Telegram("", "", dry_run=True).album(imgs, lesson.caption)
        return

    state = load_state()
    category = args.type or SCHEDULE[today.weekday()]
    if not args.dry_run and any(h["date"] == today.isoformat() for h in state["history"]):
        print("Already posted today — skipping.")
        return

    lesson, item_id = build(category, state, today, rng)
    images = render(lesson, OUT / today.isoformat())

    if args.dry_run:
        publish(Telegram("", "", dry_run=True), lesson, images)
        return

    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        sys.exit("TELEGRAM_BOT_TOKEN bo'sh: GitHub → Settings → Secrets and variables → Actions → "
                 "New repository secret qo'shing (README 4-qadam).")
    channel = os.environ.get("TELEGRAM_CHANNEL", "@IELTS_C1C2")
    publish(Telegram(token, channel), lesson, images)

    state["history"].append({"date": today.isoformat(), "category": category, "id": item_id,
                             "words": lesson.words if category == "vocabulary" else []})
    state["history"] = state["history"][-200:]
    save_state(state)
    print(f"Posted {category} / {item_id}")


if __name__ == "__main__":
    main()
