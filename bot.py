import asyncio
import os
import random
import urllib.parse

import aiohttp
from telethon import TelegramClient
from telethon.sessions import StringSession

# Hamma maxfiy ma'lumot GitHub Secrets'dan olinadi (kod ichida YO'Q)
API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
SESSION_STRING = os.environ["SESSION_STRING"]
CHANNEL_ID = int(os.environ["CHANNEL_ID"])  # masalan: -1003939571446
CHANNEL_LINK = "https://t.me/biznes_goyalar_uzz"

TOPICS = [
    ("Sun'iy intellekt (ChatGPT va Midjourney) yordamida oyiga 1000$ gacha daromad topishning 4 ta real usuli",
     "artificial intelligence making money laptop"),
    ("2026-yilda hech qanday tajribasiz AI yordamida frilanserlik qilib qanday pul ishlash mumkin?",
     "freelancer working with AI futuristic workspace"),
    ("YouTube va Telegram uchun AI orqali avtomatik kontent yaratib, biznesni qanday avtomatlashtirish sirlari",
     "automated video creation artificial intelligence"),
    ("Sun'iy intellekt vositalari yordamida onlayn do'kon va biznes ochish bo'yicha to'liq qo'llanma",
     "ecommerce digital marketing artificial intelligence"),
    ("10 ta eng kuchli pullik va bepul AI saytlar, ular sizning ishingizni 10 barobar tezlashtiradi",
     "futuristic AI tools dashboard technology"),
    ("AI yordamida matn yozish va kopirayterlik qilib internetda qanday daromad qilsa bo'ladi?",
     "content writing artificial intelligence laptop screen"),
]

FOOTER = "AI va Pul ishlashga oid eng сўнгги хабарлар 👈 @biznes_goyalar_uzz 👈 каналида"


async def download_image(keyword: str, filename: str = "temp_post.jpg") -> bool:
    encoded_kw = urllib.parse.quote(keyword)
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    }
    urls = [
        f"https://image.pollinations.ai/prompt/{encoded_kw}?width=1024&height=768&nologo=true&seed={random.randint(1, 99999)}",
        f"https://picsum.photos/seed/{random.randint(1, 9999)}/1024/768",
    ]
    timeout = aiohttp.ClientTimeout(total=40)
    async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
        for url in urls:
            try:
                async with session.get(url) as resp:
                    if resp.status == 200:
                        data = await resp.read()
                        if len(data) > 5000:
                            with open(filename, "wb") as f:
                                f.write(data)
                            return True
            except Exception:
                continue
    return False


async def create_post_content():
    topic, image_kw = random.choice(TOPICS)

    prompt = f"""
    Sen O'zbekistondagi nufuzli professional yangiliklar kanali bosh muharririsan.
    Mavzu: {topic}.

    Quyidagi formatga qat'iy rioya qilgan holda xabar yoz:
    1. Matn boshida mavzuga mos bitta aniq hashtag bo'lsin (masalan: #AI_Yangiliklari yoki #Texnologiya).
    2. Keyingi qatorda diqqat tortuvchi emoji (🚨 yoki 💡) bilan boshlanuvchi kuchli sarlavha va qisqa xatboshilar bilan batafsil matn tuz.
    3. Matn oxirida kanalga havola ko'rsatuvchi quyidagi qism bo'lsin:
    {FOOTER}

    Eslatma: Jami matn uzunligi 900 belgidan oshmasin va hech qanday soxta raqamli reaksiyalar qo'shma.
    """

    url = "https://text.pollinations.ai/"
    payload = {
        "messages": [{"role": "user", "content": prompt}],
        "model": "openai",
        "seed": random.randint(1, 100000),
    }
    timeout = aiohttp.ClientTimeout(total=60)

    for attempt in range(1, 4):
        try:
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.post(url, json=payload) as resp:
                    if resp.status == 200:
                        post_text = (await resp.text()).strip()
                        if len(post_text) > 100:
                            if CHANNEL_LINK not in post_text:
                                post_text += f"\n\n{FOOTER}\n👉 {CHANNEL_LINK}"
                            return post_text, image_kw
        except Exception as e:
            print(f"AI serverga ulanishda {attempt}-urinish xato ({type(e).__name__})")
        await asyncio.sleep(5)

    raise RuntimeError("AI server 3 urinishda ham javob bermadi")


async def main():
    client = TelegramClient(StringSession(SESSION_STRING), API_ID, API_HASH)
    await client.connect()
    if not await client.is_user_authorized():
        raise RuntimeError("SESSION_STRING eskirgan yoki noto'g'ri. make_session.py ni qayta ishga tushiring.")

    # Yangi sessiyada kanal "tanilishi" uchun kerak
    await client.get_dialogs()

    try:
        post_text, img_keyword = await create_post_content()
        image_path = "temp_post.jpg"
        has_image = await download_image(img_keyword, image_path)

        if has_image and os.path.exists(image_path):
            if len(post_text) > 1000:
                post_text = post_text[:900] + f"\n\n👉 {CHANNEL_LINK}"
            await client.send_file(CHANNEL_ID, file=image_path, caption=post_text)
            os.remove(image_path)
            print("✅ Rasmli post joylandi")
        else:
            await client.send_message(CHANNEL_ID, post_text)
            print("⚠️ Rasm yuklanmadi, matnli post joylandi")
    finally:
        await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
