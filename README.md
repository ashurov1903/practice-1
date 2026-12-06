# @IELTS_C1C2 — avtomatik interaktiv darslar boti

Bot har kuni soat **18:07 da (Toshkent vaqti)** kanalga karusel-dars (4–6 ta rasm), quiz va obunachilarni faollashtiradigan postlarni o'zi joylaydi. Server kerak emas: hammasi **GitHub Actions** orqali bepul ishlaydi.

## Haftalik jadval

| Kun | Format | Obunachini jalb qilish usuli |
|---|---|---|
| Dushanba | 📚 Vocabulary karuseli (4 ta C1–C2 so'z + collocations) | Spoiler ichidagi javoblar, quiz, mini-story, izohda o'z gapini yozish |
| Seshanba | 🧠 Grammar karuseli (B2 → C1 gaplar, ko'p uchraydigan xatolar) | Rewrite mashqi, javoblar spoilerda, quiz |
| Chorshanba | 📰 Reading (IELTS uslubidagi matn) | 3 daqiqalik taymer, quiz + TRUE/FALSE/NOT GIVEN, natijani izohda yozish |
| Payshanba | 📚 Vocabulary (yangi mavzu) | Dushanbadagi kabi |
| Juma | ✍️ Writing Task 2: Band 6 → Band 8 | "Upgrade challenge": izohlarda gapni qayta yozish, fikr so'rovnomasi |
| Shanba | 🎙 Speaking Part 2 + Part 3 | Izohlarga **ovozli xabar** bilan javob berish |
| Yakshanba | 🔁 Haftalik takrorlash | **Spaced repetition**: shu hafta va ~3 hafta oldingi so'zlar bo'yicha quiz |

Har bir postda reaksiya chaqiruvlari (🔥 bilardim / 🤯 yangi / 👍 saqladim) bor — reaksiyalar Telegram algoritmida postni yuqoriroq ko'rsatadi.

## Ishga tushirish (bir marta, ~5 daqiqa)

1. **Bot yarating**: Telegram'da [@BotFather](https://t.me/BotFather) → `/newbot` → tokenni nusxalang.
2. **Botni kanalga admin qiling**: kanal sozlamalari → Administrators → botni qo'shing ("Post messages" ruxsati yetarli).
3. **Izohlarni yoqing** (muhim!): kanal sozlamalari → Discussion → guruh ulang. Speaking ovozli javoblari va Writing challenge izohlarda bo'ladi.
4. **Tokenni GitHub'ga qo'shing**: repo → Settings → Secrets and variables → Actions → *New repository secret*
   - Nomi: `TELEGRAM_BOT_TOKEN`, qiymati: BotFather bergan token.
   - (ixtiyoriy) *Variables* bo'limida `TELEGRAM_CHANNEL` = `@IELTS_C1C2`.
5. **Kodni asosiy (default) branch'ga o'tkazing** — GitHub jadval bo'yicha faqat default branch'dagi workflow'ni ishga tushiradi.
6. **Sinab ko'ring**: Actions → *Daily lesson* → *Run workflow* (xohlasangiz `type` ga `vocabulary`, `reading` va h.k. yozing).

## Yangi kontent qo'shish

Barcha darslar `content/` papkasidagi JSON fayllarda:

- `vocabulary.json` — so'zlar to'plami (hozir 8 ta = 4 hafta)
- `grammar.json`, `reading.json`, `writing.json`, `speaking.json` — har birida 4 ta dars

Yangi darsni mavjud namunadan nusxa olib, `id` ni o'zgartirib qo'shing. Bot qaysi darslar chiqqanini `state.json` da eslab qoladi va keyingisini oladi. Kontent tugasa, boshidan takrorlaydi (Actions logida ogohlantirish chiqadi) — shuning uchun har oy yangi darslar qo'shib turing.

## Oldindan ko'rish (kompyuterda)

```bash
pip install -r requirements.txt
python -m bot.post --preview-all            # har bir formatdan namuna rasmlar → out/preview/
python -m bot.post --dry-run --type writing # bugungi post qanday chiqishini ko'rish (hech narsa yuborilmaydi)
```

## Tuzilishi

```
bot/cards.py      karusel rasmlarini chizadi (1080×1350)
bot/formats.py    dars formatlari: slaydlar, caption, quiz, so'rovnomalar
bot/post.py       jadval, holat (state.json) va joylash
bot/telegram.py   Telegram Bot API klienti
content/*.json    dars kontenti
.github/workflows/post.yml   kunlik avtomatik ishga tushirish
```

Shriftlar: Inter va DejaVu Sans (ochiq litsenziyalar, `fonts/` ichida).
