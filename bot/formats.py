"""Lesson formats: turn one content item into carousel slides + posts.

Every builder returns a Lesson: slides to render, an album caption, and
follow-up actions (quizzes, opinion polls, messages).
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from html import escape as e

TAGS = {
    "vocabulary": "#vocabulary #C1C2",
    "grammar": "#grammar #C1C2",
    "reading": "#reading #IELTS",
    "writing": "#writing #task2",
    "speaking": "#speaking #part2",
    "recap": "#recap #takrorlash",
}

REACT = "🔥 — bilardim   🤯 — yangi bo'ldi   👍 — saqlab oldim"


@dataclass
class Slide:
    kicker: str
    title: str
    blocks: list[tuple[str, str]]


@dataclass
class Lesson:
    category: str
    slides: list[Slide]
    caption: str
    after: list[tuple] = field(default_factory=list)  # ("quiz", q, opts, i, expl) | ("poll", q, opts) | ("message", html)
    words: list[str] = field(default_factory=list)  # for spaced-repetition history


def _spoiler(text: str) -> str:
    return f"<tg-spoiler>{e(text)}</tg-spoiler>"


def _shuffle_quiz(question: str, correct: str, wrong: list[str], expl: str, rng: random.Random):
    opts = [correct] + wrong
    rng.shuffle(opts)
    return ("quiz", question, opts, opts.index(correct), expl)


# --------------------------------------------------------------- vocabulary
def vocabulary(item: dict, rng: random.Random) -> Lesson:
    words = item["words"]
    slides = [Slide("Vocabulary · C1–C2", item["theme"], [
        ("big", f"{len(words)} words"),
        ("p", "that will push your Lexical Resource to Band 8+"),
        ("gap", ""),
        ("chip", " | ".join(w["word"] for w in words)),
        ("gap", ""),
        ("muted", "Har bir slaydni o'qing, oxirgi slayddagi mashqni bajaring. Javoblar post ostida yashirilgan."),
    ])]
    for w in words:
        blocks = [("big", w["word"]), ("ipa", f'{w["pos"]}   {w.get("ipa", "")}'.strip()),
                  ("p", w["def"]), ("h", w["uz"]),
                  ("quote", w["example"])]
        if w.get("collocations"):
            blocks += [("gap", ""), ("chip", " | ".join(w["collocations"]))]
        slides.append(Slide(item["theme"], "Word of the lesson", blocks))
    practice = [("p", "Bo'sh joyni to'ldiring:"), ("gap", "")]
    for i, g in enumerate(item["practice"], 1):
        practice.append(("quote", f'{i}. {g["sentence"]}'))
    slides.append(Slide("Practice", "Fill the gap", practice))

    answers = "\n".join(f'{i}. {_spoiler(g["answer"])}' for i, g in enumerate(item["practice"], 1))
    caption = (f'📚 <b>{e(item["theme"])}</b> — {len(words)} ta C1–C2 so\'z\n\n'
               f'✍️ Mashq javoblari:\n{answers}\n\n'
               f'{REACT}\n\n{TAGS["vocabulary"]}')

    after = []
    target = rng.choice(words)
    others = [w["word"] for w in words if w is not target]
    after.append(_shuffle_quiz(f'Which word means: "{target["def"]}"?', target["word"], others[:3],
                               f'{target["word"]} — {target["uz"]}', rng))
    if item.get("story"):
        after.append(("message",
                      f'📖 <b>Mini-story</b> — bugungi so\'zlar kontekstda:\n\n<i>{e(item["story"])}</i>\n\n'
                      f'💬 Izohlarda shu so\'zlardan bittasi bilan o\'z gapingizni yozing — eng yaxshilariga '
                      f'🔥 bosing!'))
    return Lesson("vocabulary", slides, caption, after, [w["word"] for w in words])


# --------------------------------------------------------------- grammar
def grammar(item: dict, rng: random.Random) -> Lesson:
    slides = [Slide("Grammar · " + item.get("level", "C1"), item["title"], [
        ("p", item["rule_uz"]),
        ("gap", ""),
        ("h", "Structure"),
        *[("quote", s) for s in item["structure"]],
    ])]
    ex = [("muted", "Oddiy (B2) → Yuqori daraja (C1–C2)"), ("gap", "")]
    for x in item["examples"]:
        ex += [("bad", x["plain"]), ("good", x["upgraded"]), ("gap", "")]
    slides.append(Slide(item["title"], "Level up your sentences", ex))
    if item.get("mistakes"):
        mk = [("muted", "IELTS'da eng ko'p uchraydigan xatolar"), ("gap", "")]
        for m in item["mistakes"]:
            mk += [("bad", m["wrong"]), ("good", m["right"]), ("gap", "")]
        slides.append(Slide(item["title"], "Common mistakes", mk))
    pr = [("p", "Gaplarni qayta yozing:"), ("gap", "")]
    for i, p in enumerate(item["practice"], 1):
        pr.append(("quote", f'{i}. {p["q"]}'))
    slides.append(Slide("Practice", "Your turn", pr))

    answers = "\n".join(f'{i}. {_spoiler(p["a"])}' for i, p in enumerate(item["practice"], 1))
    caption = (f'🧠 <b>{e(item["title"])}</b>\n\n✍️ Javoblar (bosib oching):\n{answers}\n\n'
               f'{REACT}\n\n{TAGS["grammar"]}')
    q = item["quiz"]
    after = [("quiz", q["question"], q["options"], q["correct"], q.get("explanation", ""))]
    return Lesson("grammar", slides, caption, after)


# --------------------------------------------------------------- reading
def reading(item: dict, rng: random.Random) -> Lesson:
    paras = item["passage"]
    slides = [Slide("Reading · IELTS Academic", item["title"], [
        ("chip", f'{item["topic"]} | ~{sum(len(p.split()) for p in paras)} words | 3 min'),
        ("gap", ""),
        ("p", "Matnni o'qing, so'ng post ostidagi savollarga javob bering."),
        ("muted", "Maslahat: avval savollarni ko'rib chiqing, keyin matnni o'qing (skimming → scanning)."),
    ])]
    for i, p in enumerate(paras, 1):
        slides.append(Slide(item["title"], f"Paragraph {chr(64 + i)}", [("p", p)]))
    if item.get("glossary"):
        gl = []
        for g in item["glossary"]:
            gl += [("h", g["word"]), ("muted", g["uz"])]
        slides.append(Slide(item["title"], "Key vocabulary", gl))

    caption = (f'📰 <b>Reading: {e(item["title"])}</b>\n\n'
               f'⏱ Taymer qo\'ying — 3 daqiqa. Keyin pastdagi savollarga javob bering 👇\n\n'
               f'{TAGS["reading"]}')
    after = []
    for q in item.get("questions", []):
        after.append(("quiz", q["question"], q["options"], q["correct"], q.get("explanation", "")))
    for t in item.get("tfng", []):
        opts = ["TRUE", "FALSE", "NOT GIVEN"]
        after.append(("quiz", f'TRUE / FALSE / NOT GIVEN:\n{t["statement"]}', opts, opts.index(t["answer"]),
                      t.get("why", "")))
    n = len(after)
    after.append(("message", f'💬 Nechta to\'g\'ri topdingiz? Izohda yozing: <b>{n}/{n}</b>, <b>{n - 1}/{n}</b>…\n\n{REACT}'))
    return Lesson("reading", slides, caption, after)


# --------------------------------------------------------------- writing
def writing(item: dict, rng: random.Random) -> Lesson:
    slides = [Slide("Writing Task 2", "Today's prompt", [
        ("quote", item["task"]),
        ("gap", ""),
        ("muted", "Keyingi slaydlarda: Band 6 gaplarni Band 8 ga qanday ko'tarish mumkin."),
    ])]
    for u in item["upgrades"]:
        slides.append(Slide("Band 6 → Band 8", "Upgrade", [
            ("muted", "Band 6"), ("bad", u["b6"]), ("gap", ""),
            ("muted", "Band 8"), ("good", u["b8"]), ("gap", ""),
            ("p", u["why_uz"]),
        ]))
    if item.get("phrases"):
        slides.append(Slide("Writing Task 2", "Useful phrases", [("quote", p) for p in item["phrases"]]))
    ch = item["challenge"]
    slides.append(Slide("Challenge", "Upgrade this sentence", [
        ("bad", ch["sentence"]), ("gap", ""),
        ("p", "Shu gapni Band 8 darajasiga ko'taring va izohlarda yozing."),
        ("muted", "Boshqalarning javoblarini o'qing va eng yaxshilariga reaksiya qoldiring."),
    ]))
    caption = (f'✍️ <b>Writing Task 2: Band 6 → Band 8</b>\n\n'
               f'🏆 Challenge: oxirgi slayddagi gapni izohda qayta yozing.\n'
               f'Namuna javob: {_spoiler(ch["model"])}\n\n{TAGS["writing"]}')
    after = [("poll", "Siz bu fikrga qo'shilasizmi?\n" + item.get("poll_question", item["task"])[:250],
              ["Ha, to'liq qo'shilaman", "Qisman", "Yo'q, qarshiman"])]
    return Lesson("writing", slides, caption, after)


# --------------------------------------------------------------- speaking
def speaking(item: dict, rng: random.Random) -> Lesson:
    p2 = item["part2"]
    slides = [Slide("Speaking · Part 2", "Cue card", [
        ("h", p2["topic"]), ("muted", "You should say:"),
        *[("quote", b) for b in p2["bullets"]],
        ("gap", ""), ("muted", "1 daqiqa tayyorlaning · 2 daqiqa gapiring"),
    ])]
    slides.append(Slide("Speaking · Part 2", "Band 8 phrases", [("good", p) for p in item["phrases"]]))
    slides.append(Slide("Speaking · Part 2", "Model answer", [("p", item["model"])]))
    slides.append(Slide("Speaking · Part 3", "Discussion questions", [("quote", q) for q in item["part3"]]))
    caption = (f'🎙 <b>Speaking Challenge</b>: {e(p2["topic"])}\n\n'
               f'1️⃣ 1 daqiqa tayyorlaning\n2️⃣ Izohlarga <b>ovozli xabar</b> (voice) qoldiring\n'
               f'3️⃣ Boshqalarning javobini tinglab, 🔥 bosing\n\n'
               f'{TAGS["speaking"]}')
    after = [("poll", "Bu mavzuda 2 daqiqa to'xtovsiz gapira olasizmi?",
              ["Ha, bemalol 💪", "Qiynalaman, lekin harakat qilaman", "Hali yo'q — namuna kerak"])]
    return Lesson("speaking", slides, caption, after)


# --------------------------------------------------------------- recap (spaced repetition)
def recap(word_bank: dict[str, dict], recent: list[str], older: list[str], rng: random.Random) -> Lesson:
    """Weekly review: this week's words + words from ~3 weeks ago."""
    pool = [w for w in dict.fromkeys(recent + older) if w in word_bank]
    if len(pool) < 4:
        pool = list(word_bank)
    chosen = rng.sample(pool, min(8, len(pool)))
    slides = [Slide("Weekly recap", "Eslay olasizmi?", [
        ("p", "Bu so'zlarning ma'nosini ayta olasizmi? Har biri uchun ichingizda javob bering, keyin "
              "keyingi slaydni oching."),
        ("gap", ""),
        ("chip", " | ".join(chosen)),
    ])]
    for part in range(0, len(chosen), 4):
        blocks = []
        for w in chosen[part:part + 4]:
            blocks += [("h", w), ("muted", f'{word_bank[w]["def"]} — {word_bank[w]["uz"]}'), ("gap", "")]
        slides.append(Slide("Weekly recap", "Answers", blocks))
    caption = (f'🔁 <b>Haftalik takrorlash</b>\n\nSpaced repetition: shu hafta va 3 hafta oldin o\'rganilgan '
               f'so\'zlar. Takrorlash — so\'zni uzoq muddatli xotiraga o\'tkazishning eng samarali yo\'li.\n\n'
               f'{TAGS["recap"]}')
    after = []
    for w in chosen[:4]:
        wrong = rng.sample([x for x in word_bank if x != w], 3)
        after.append(_shuffle_quiz(f'"{word_bank[w]["def"]}" — which word?', w, wrong,
                                   f'{w} — {word_bank[w]["uz"]}', rng))
    after.append(("message", f'📊 Natijangiz qanday? 4/4 — 🏆, 3/4 — 🔥, 2/4 va kam — 🤯\n\n'
                             f'Keyingi haftaga qanday mavzu xohlaysiz? Izohda yozing 👇'))
    return Lesson("recap", slides, caption, after, chosen)


BUILDERS = {
    "vocabulary": vocabulary,
    "grammar": grammar,
    "reading": reading,
    "writing": writing,
    "speaking": speaking,
}
