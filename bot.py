import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import FSInputFile
import yt_dlp

BOT_TOKEN = "9105360030:AAElelKSGoOGcaG3Xc_GX2USeywppTJVeoQ"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

def download_audio(query, max_results=1):
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': 'downloads/%(title)s.%(ext)s',
        'noplaylist': True if max_results == 1 else False,
        'quiet': True,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
    }

    search_query = f"ytsearch{max_results}:{query}"
    downloaded_files = []

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(search_query, download=True)
        entries = info.get('entries', [info])
        for entry in entries:
            if entry:
                filename = ydl.prepare_filename(entry)
                mp3_file = os.path.splitext(filename)[0] + '.mp3'
                if os.path.exists(mp3_file):
                    downloaded_files.append((mp3_file, entry.get('title', 'Unknown Title')))

    return downloaded_files

@dp.message(Command("song"))
async def handle_song_request(message: types.Message):
    try:
        await message.delete()
    except Exception:
        pass

    query = message.text.replace("/song", "").strip()
    if not query:
        return

    user = message.from_user
    user_mention = f"@{user.username}" if user.username else f"<a href='tg://user?id={user.id}'>{user.first_name}</a>"

    is_series = any(word in query.lower() for word in ["သီချင်းကောင်းများ", "စုစည်းမှု", "playlist", "collection"])
    max_songs = 5 if is_series else 1

    status_msg = await message.answer(f"🔎 <b>{query}</b> ကို ရှာဖွေနေပါသည်...", parse_mode="HTML")

    try:
        loop = asyncio.get_event_loop()
        files = await loop.run_in_executor(None, download_audio, query, max_songs)

        await status_msg.delete()

        for file_path, title in files:
            audio = FSInputFile(file_path)
            caption_text = f"🎧 တောင်းဆိုသူ - {user_mention}"

            await bot.send_audio(
                chat_id=message.chat.id,
                audio=audio,
                caption=caption_text,
                parse_mode="HTML"
            )

            if os.path.exists(file_path):
                os.remove(file_path)

    except Exception as e:
        await status_msg.edit_text("❌ သီချင်းရှာမတွေ့ပါ သို့မဟုတ် ဒေါင်းလုဒ်ဆွဲ၍ မရပါ။")
        await asyncio.sleep(5)
        await status_msg.delete()

async def main():
    if not os.path.exists("downloads"):
        os.makedirs("downloads")
    print("Bot is running 24/7...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
  
