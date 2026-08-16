import asyncio
import asyncio
import logging
import time
from datetime import datetime, timedelta
from collections import defaultdict

from aiogram import Bot, Dispatcher, F, types
from aiogram.types import ChatPermissions

# ВСТАВЬ СВОЙ ТОКЕН СЮДА
BOT_TOKEN = "8984998470:AAHDa5rWEjox1dTKdDDIrGN6UmUcB0P806o"

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

user_messages = defaultdict(list)
DANGER_WORDS = ["жди докс", "жди снос", "жди сват"]

async def mute_user(chat_id: int, user_id: int, reason: str, message: types.Message):
    no_permissions = ChatPermissions(
        can_send_messages=False,
        can_send_audios=False,
        can_send_documents=False,
        can_send_photos=False,
        can_send_videos=False,
        can_send_video_notes=False,
        can_send_voice_notes=False,
        can_send_polls=False,
        can_send_other_messages=False,
        can_add_web_page_previews=False
    )
    
    until_date = datetime.now() + timedelta(minutes=5)

    try:
        await bot.restrict_chat_member(
            chat_id=chat_id,
            user_id=user_id,
            permissions=no_permissions,
            until_date=until_date
        )
        
        user_mention = message.from_user.mention_html()
        await message.answer(
            f"🚫 Пользователь {user_mention} отправлен в **МУТ на 5 минут**!\n"
            f"📌 **Причина:** {reason}",
            parse_mode="HTML"
        )
    except Exception as e:
        print(f"[ОШИБКА МУТА]: {e}")

@dp.message(F.chat.type.in_({"group", "supergroup"}))
async def check_messages(message: types.Message):
    if not message.from_user or message.from_user.is_bot:
        return

    user_id = message.from_user.id
    chat_id = message.chat.id
    now = time.time()
    text = message.text.lower() if message.text else ""

    for word in DANGER_WORDS:
        if word in text:
            try:
                await message.delete()
            except:
                pass
            await mute_user(chat_id, user_id, f"Угрозы в чате ('{word}')", message)
            return

    user_messages[user_id] = [t for t in user_messages[user_id] if now - t <= 3.0]
    user_messages[user_id].append(now)

    if len(user_messages[user_id]) > 7:
        user_messages[user_id].clear()
        await mute_user(chat_id, user_id, "Спам (более 7 сообщений за 3 секунды)", message)

async def main():
    print("Бот успешно запущен на сервере Render!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
