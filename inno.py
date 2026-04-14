import telebot
import json
import os

BOT_TOKEN = "8638804433:AAHWarq7AKlADUEOkKRvnEOwlAGs-YbCL8U"

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="Markdown")

ADMINS = [7687078555, 6620360093]

DATA_FILE = "data.json"


# ---------- DATA ----------
def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as f:
        try:
            return json.load(f)
        except:
            return {}


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)


# ---------- START ----------
@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(
        message,
        "*👋 Welcome to CSPL Achievement Bot! 🏆*\n\n"
        "*Track your journey, unlock achievements, and showcase your dominance in CSPL.*\n\n"
        "*Type /achievements to view your stats and rewards.*"
    )


# ---------- ADD ACHIEVEMENT ----------
@bot.message_handler(commands=['achieve'])
def add_achievement(message):
    if message.from_user.id not in ADMINS:
        bot.reply_to(message, "*❌ YOU ARE NOT ADMIN*")
        return

    if not message.reply_to_message:
        bot.reply_to(message, "*❌ REPLY REQUIRED*")
        return

    if not message.reply_to_message.from_user:
        bot.reply_to(message, "*❌ INVALID USER*")
        return

    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        bot.reply_to(message, "*❌ INVALID FORMAT*")
        return

    achievement = parts[1]

    user = message.reply_to_message.from_user
    user_id = str(user.id)

    data = load_data()

    if user_id not in data:
        data[user_id] = []

    data[user_id].append(achievement)
    save_data(data)

    bot.reply_to(
        message,
        f"*✅ ACHIEVEMENT ADDED*\n\n*USER:* [{user.first_name}](tg://user?id={user.id})\n🏆 *{achievement}*"
    )


# ---------- VIEW ----------
@bot.message_handler(commands=['achievements'])
def view_achievements(message):
    user_id = str(message.from_user.id)
    data = load_data()

    if user_id not in data or len(data[user_id]) == 0:
        bot.reply_to(message, "*❌ ACHIEVEMENT NOT FOUND*")
        return

    text = "*🏆 YOUR ACHIEVEMENTS*\n\n"

    for i, ach in enumerate(data[user_id], start=1):
        text += f"*{i}. {ach}*\n"

    bot.reply_to(message, text)


# ---------- REMOVE ----------
@bot.message_handler(commands=['rmachieve'])
def remove_achievement(message):
    if message.from_user.id not in ADMINS:
        bot.reply_to(message, "*❌ YOU ARE NOT ADMIN*")
        return

    if not message.reply_to_message:
        bot.reply_to(message, "*❌ REPLY REQUIRED*")
        return

    if not message.reply_to_message.from_user:
        bot.reply_to(message, "*❌ INVALID USER*")
        return

    parts = message.text.split()

    if len(parts) < 2:
        bot.reply_to(message, "*❌ INVALID FORMAT*")
        return

    try:
        index = int(parts[1]) - 1
    except:
        bot.reply_to(message, "*❌ INVALID NUMBER*")
        return

    user = message.reply_to_message.from_user
    user_id = str(user.id)

    data = load_data()

    if user_id not in data or len(data[user_id]) == 0:
        bot.reply_to(message, "*❌ ACHIEVEMENT NOT FOUND*")
        return

    if index < 0 or index >= len(data[user_id]):
        bot.reply_to(message, "*❌ INVALID NUMBER*")
        return

    removed = data[user_id].pop(index)
    save_data(data)

    bot.reply_to(
        message,
        f"*❌ ACHIEVEMENT REMOVED*\n\n*REMOVED:* *{removed}*"
    )


# ---------- RUN ----------
print("Bot running...")
bot.infinity_polling()

