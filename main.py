import os
import telebot

BOT_TOKEN = os.environ.get('BOT_TOKEN')
GROUP_ID = -5473164958

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN environment variable is not set")

bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=['start'])
def start_message(message):
    bot.send_message(message.chat.id, "How may we assist you?")

@bot.message_handler(content_types=['text', 'photo', 'video', 'document', 'audio', 'voice', 'sticker', 'animation'])
def forward_to_group(message):
    try:
        user = message.from_user

        full_name = f"{user.first_name or ''} {user.last_name or ''}".strip()
        username = f"@{user.username}" if user.username else "no username"
        user_id = user.id

        user_info = f"{full_name}\n{username}\n{user_id}"

        if message.text:
            bot.send_message(GROUP_ID, f"{message.text}\n\n{user_info}")
        elif message.photo:
            bot.send_photo(GROUP_ID, message.photo[-1].file_id,
                           caption=f"{message.caption or ''}\n\n{user_info}".strip())
        elif message.video:
            bot.send_video(GROUP_ID, message.video.file_id,
                           caption=f"{message.caption or ''}\n\n{user_info}".strip())
        elif message.document:
            bot.send_document(GROUP_ID, message.document.file_id,
                              caption=f"{message.caption or ''}\n\n{user_info}".strip())
        elif message.audio:
            bot.send_audio(GROUP_ID, message.audio.file_id,
                           caption=f"{message.caption or ''}\n\n{user_info}".strip())
        elif message.voice:
            bot.send_voice(GROUP_ID, message.voice.file_id, caption=user_info)
        elif message.sticker:
            bot.send_sticker(GROUP_ID, message.sticker.file_id)
            bot.send_message(GROUP_ID, user_info)
        elif message.animation:
            bot.send_animation(GROUP_ID, message.animation.file_id,
                               caption=f"{message.caption or ''}\n\n{user_info}".strip())

        bot.send_message(message.chat.id, "Your message has been sent to support.")

    except Exception as e:
        print(f"Error: {e}")
        bot.send_message(message.chat.id, "An error occurred while sending your message.")

if __name__ == '__main__':
    print("Bot is running...")
    bot.infinity_polling()
