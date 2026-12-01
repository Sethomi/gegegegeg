import os
import telebot

BOT_TOKEN = os.environ.get('BOT_TOKEN')
GROUP_ID = -1005760065512

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN environment variable is not set")

bot = telebot.TeleBot(BOT_TOKEN)

forwarded_map = {}


def build_user_info(user):
    full_name = f"{user.first_name or ''} {user.last_name or ''}".strip()
    username = f"@{user.username}" if user.username else "no username"
    return f"{full_name}\n{username}\n{user.id}"


@bot.message_handler(commands=['start'])
def start_message(message):
    bot.send_message(message.chat.id, "How may we assist you?")


@bot.message_handler(commands=['all'])
def broadcast(message):
    if message.chat.id != GROUP_ID:
        return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip():
        bot.reply_to(message, "Usage: /all <text>")
        return
    text = parts[1]

    sent, failed = 0, 0
    for user_id in set(forwarded_map.values()):
        try:
            bot.send_message(user_id, text)
            sent += 1
        except Exception as e:
            print(f"Broadcast failed for {user_id}: {e}")
            failed += 1

    bot.reply_to(message, f"Broadcast sent: {sent}, failed: {failed}")


@bot.message_handler(
    func=lambda m: m.chat.id == GROUP_ID and m.reply_to_message is not None,
    content_types=['text', 'photo', 'video', 'document', 'audio', 'voice', 'sticker', 'animation']
)
def reply_from_group(message):
    target_msg = message.reply_to_message

    if target_msg.from_user is None or target_msg.from_user.id != bot.get_me().id:
        return

    user_id = forwarded_map.get(target_msg.message_id)
    if user_id is None:
        bot.reply_to(message, "Cannot find the original user for this message.")
        return

    try:
        if message.text:
            bot.send_message(user_id, message.text)
        elif message.photo:
            bot.send_photo(user_id, message.photo[-1].file_id, caption=message.caption or '')
        elif message.video:
            bot.send_video(user_id, message.video.file_id, caption=message.caption or '')
        elif message.document:
            bot.send_document(user_id, message.document.file_id, caption=message.caption or '')
        elif message.audio:
            bot.send_audio(user_id, message.audio.file_id, caption=message.caption or '')
        elif message.voice:
            bot.send_voice(user_id, message.voice.file_id)
        elif message.sticker:
            bot.send_sticker(user_id, message.sticker.file_id)
        elif message.animation:
            bot.send_animation(user_id, message.animation.file_id, caption=message.caption or '')

        bot.reply_to(message, "Reply delivered.")
    except Exception as e:
        print(f"Reply failed for {user_id}: {e}")
        bot.reply_to(message, "Failed to deliver reply to user.")


@bot.message_handler(
    func=lambda m: m.chat.id != GROUP_ID,
    content_types=['text', 'photo', 'video', 'document', 'audio', 'voice', 'sticker', 'animation']
)
def forward_to_group(message):
    try:
        user = message.from_user
        user_info = build_user_info(user)
        sent_msg = None

        if message.text:
            sent_msg = bot.send_message(GROUP_ID, f"{message.text}\n\n{user_info}")
        elif message.photo:
            sent_msg = bot.send_photo(GROUP_ID, message.photo[-1].file_id,
                                      caption=f"{message.caption or ''}\n\n{user_info}".strip())
        elif message.video:
            sent_msg = bot.send_video(GROUP_ID, message.video.file_id,
                                      caption=f"{message.caption or ''}\n\n{user_info}".strip())
        elif message.document:
            sent_msg = bot.send_document(GROUP_ID, message.document.file_id,
                                         caption=f"{message.caption or ''}\n\n{user_info}".strip())
        elif message.audio:
            sent_msg = bot.send_audio(GROUP_ID, message.audio.file_id,
                                      caption=f"{message.caption or ''}\n\n{user_info}".strip())
        elif message.voice:
            sent_msg = bot.send_voice(GROUP_ID, message.voice.file_id, caption=user_info)
        elif message.sticker:
            sent_msg = bot.send_sticker(GROUP_ID, message.sticker.file_id)
            info_msg = bot.send_message(GROUP_ID, user_info)
            forwarded_map[info_msg.message_id] = user.id
        elif message.animation:
            sent_msg = bot.send_animation(GROUP_ID, message.animation.file_id,
                                          caption=f"{message.caption or ''}\n\n{user_info}".strip())

        if sent_msg is not None:
            forwarded_map[sent_msg.message_id] = user.id

        bot.send_message(message.chat.id, "Your message has been sent to support.")

    except Exception as e:
        print(f"Error: {e}")
        bot.send_message(message.chat.id, "An error occurred while sending your message.")


if __name__ == '__main__':
    print("Bot is running...")
    bot.infinity_polling()
