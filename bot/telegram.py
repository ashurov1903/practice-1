"""Minimal Telegram Bot API client (only what the poster needs)."""
from __future__ import annotations

import json
import time
from pathlib import Path

import requests


class Telegram:
    def __init__(self, token: str, chat_id: str, dry_run: bool = False):
        self.base = f"https://api.telegram.org/bot{token}/"
        self.chat_id = chat_id
        self.dry_run = dry_run

    def _call(self, method: str, data: dict, files: dict | None = None) -> dict:
        if self.dry_run:
            shown = {k: v for k, v in data.items() if k != "chat_id"}
            print(f"\n=== {method} ===")
            print(json.dumps(shown, ensure_ascii=False, indent=2))
            return {}
        for attempt in range(4):
            r = requests.post(self.base + method, data=data, files=files, timeout=60)
            body = r.json()
            if body.get("ok"):
                time.sleep(1.2)  # stay well under channel flood limits
                return body["result"]
            retry = body.get("parameters", {}).get("retry_after")
            if retry:
                time.sleep(retry + 1)
                continue
            raise RuntimeError(f"{method} failed: {body.get('description')}")
        raise RuntimeError(f"{method} failed after retries")

    def album(self, images: list[Path], caption: str = "") -> None:
        media, files = [], {}
        for i, path in enumerate(images):
            key = f"img{i}"
            item = {"type": "photo", "media": f"attach://{key}"}
            if i == 0 and caption:
                item.update(caption=caption, parse_mode="HTML")
            media.append(item)
            files[key] = (path.name, path.read_bytes(), "image/png")
        if self.dry_run:
            print(f"\n=== sendMediaGroup ({len(images)} slides) ===")
            for p in images:
                print("  ", p)
            if caption:
                print(caption)
            return
        self._call("sendMediaGroup", {"chat_id": self.chat_id, "media": json.dumps(media)}, files)

    def message(self, html: str, buttons: list[tuple[str, str]] | None = None) -> None:
        data = {
            "chat_id": self.chat_id,
            "text": html,
            "parse_mode": "HTML",
            "link_preview_options": json.dumps({"is_disabled": True}),
        }
        if buttons:
            data["reply_markup"] = json.dumps(
                {"inline_keyboard": [[{"text": t, "url": u}] for t, u in buttons]})
        self._call("sendMessage", data)

    def quiz(self, question: str, options: list[str], correct: int, explanation: str = "") -> None:
        data = {
            "chat_id": self.chat_id,
            "question": question[:300],
            "options": json.dumps([{"text": o[:100]} for o in options]),
            "type": "quiz",
            "correct_option_id": correct,
            "is_anonymous": "true",
        }
        if explanation:
            data["explanation"] = explanation[:200]
        self._call("sendPoll", data)

    def poll(self, question: str, options: list[str]) -> None:
        """Regular (opinion) poll: used for audience voting, not testing."""
        self._call("sendPoll", {
            "chat_id": self.chat_id,
            "question": question[:300],
            "options": json.dumps([{"text": o[:100]} for o in options]),
            "is_anonymous": "true",
        })
