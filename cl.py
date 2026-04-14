import random
import telebot
import json
import os

BOT_TOKEN = "8720665023:AAFbgKYXKKD34WcO7nrZtzkf_xVgzs_0l9Y"

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="Markdown")

ADMINS = [7687078555, 1315564307]

DATA_FILE = "/sdcard/cricket_bot_data.json"    # ← YEH LIKHO (nayi line)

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
        "*👋 Welcome to CL Achievement Bot! 🏆*\n\n"
        "*Track your journey, unlock achievements, and showcase your dominance in CL.*\n\n"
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

# ---------- CREDITS FUNCTIONS ----------
def get_credits(user_id):
    data = load_data()
    if "credits" not in data:
        data["credits"] = {}
    user_id_str = str(user_id)
    if user_id_str not in data["credits"]:
        data["credits"][user_id_str] = 10000
        save_data(data)
    return data["credits"][user_id_str]

def update_credits(user_id, amount):
    data = load_data()
    if "credits" not in data:
        data["credits"] = {}
    user_id_str = str(user_id)
    if user_id_str not in data["credits"]:
        data["credits"][user_id_str] = 10000
    data["credits"][user_id_str] += amount
    save_data(data)
    return data["credits"][user_id_str]


# ---------- PROFILE COMMAND ----------
# ---------- PROFILE WITH PFP ----------
@bot.message_handler(commands=['profile'])
def profile(message):
    user = message.from_user
    user_id = str(user.id)
    
    data = load_data()
    
    # Credits
    if "credits" not in data:
        data["credits"] = {}
    if user_id not in data["credits"]:
        data["credits"][user_id] = 10000
        save_data(data)
    
    credits = data["credits"].get(user_id, 10000)
    
    # Achievements
    achievements = data.get(user_id, [])
    
    # PFP (Profile Photo)
    if "pfp" not in data:
        data["pfp"] = {}
    
    pfp_file_id = data["pfp"].get(user_id)
    
    text = f"*👤 USER PROFILE*\n\n"
    text += f"*Name:* {user.first_name}\n"
    text += f"*Credits:* {credits} 💰\n\n"
    
    if achievements:
        text += f"*🏆 ACHIEVEMENTS:*\n"
        for i, ach in enumerate(achievements, 1):
            text += f"{i}. {ach}\n"
    else:
        text += "*🏆 ACHIEVEMENTS:*\n*No achievements yet*\n"
    
    # Send with photo if exists
    if pfp_file_id:
        try:
            bot.send_photo(
                message.chat.id,
                pfp_file_id,
                caption=text,
                parse_mode="Markdown"
            )
        except:
            bot.reply_to(message, text)
    else:
        bot.reply_to(message, text)

# ---------- SET PROFILE PICTURE ----------
@bot.message_handler(commands=['setpfp'])
def set_profile_picture(message):
    # Check if replying to a message with photo
    if not message.reply_to_message:
        bot.reply_to(message, "*❌ REPLY TO A PHOTO*\n*How to use:* Reply to any photo with /setpfp")
        return
    
    if not message.reply_to_message.photo:
        bot.reply_to(message, "*❌ REPLY TO A PHOTO ONLY*\n*Send a photo and reply with /setpfp*")
        return
    
    # Get the photo file_id (largest quality)
    photo = message.reply_to_message.photo[-1]
    file_id = photo.file_id
    
    # Save to data
    data = load_data()
    if "pfp" not in data:
        data["pfp"] = {}
    
    user_id = str(message.from_user.id)
    data["pfp"][user_id] = file_id
    save_data(data)
    
    # Send confirmation with preview
    bot.send_photo(
        message.chat.id,
        file_id,
        caption=f"*✅ PROFILE PICTURE UPDATED!*\n\nNow use /profile to see your new photo 📸",
        parse_mode="Markdown"
    )

# ---------- REMOVE YOUR OWN PFP ----------
@bot.message_handler(commands=['rmpfp'])
def remove_my_profile_picture(message):
    user_id = str(message.from_user.id)
    
    data = load_data()
    
    if "pfp" not in data or user_id not in data["pfp"]:
        bot.reply_to(message, "*❌ YOU DON'T HAVE ANY PROFILE PICTURE SET*")
        return
    
    # Remove PFP
    del data["pfp"][user_id]
    save_data(data)
    
    bot.reply_to(message, 
        f"*✅ YOUR PROFILE PICTURE HAS BEEN REMOVED!*\n\n"
        f"*Now your profile will show without photo* 📸❌"
    )


# ---------- LEADERBOARD ----------
@bot.message_handler(commands=['leaderboard'])
def leaderboard(message):
    data = load_data()
    credits_data = data.get("credits", {})
    
    if not credits_data:
        bot.reply_to(message, "*❌ No users found*")
        return
    
    # Sort by credits (highest first)
    sorted_users = sorted(credits_data.items(), key=lambda x: x[1], reverse=True)[:10]
    
    text = "*🏆 TOP 10 RICHEST USERS*\n\n"
    
    for i, (user_id, credits) in enumerate(sorted_users, 1):
        try:
            user_info = bot.get_chat(int(user_id))
            name = user_info.first_name
        except:
            name = f"User_{user_id[:5]}"
        
        text += f"{i}. {name} - *{credits}* 💰\n"
    
    bot.reply_to(message, text)


# ---------- BET COMMAND ----------
# ---------- FIXED BET GAME (WIN + LOSS BOTH WORK) ----------
# ---------- FIXED BET GAME (CLEAR OUTPUT) ----------
@bot.message_handler(commands=['bet'])
def bet(message):
    user_id = message.from_user.id
    
    try:
        parts = message.text.split()
        if len(parts) != 3:
            bot.reply_to(message, "*⚡ USAGE: /bet heads/tails <amount>*\n*Example: /bet heads 100*")
            return
        
        choice = parts[1].lower()
        if choice not in ["heads", "tails"]:
            bot.reply_to(message, "*❌ Invalid choice! Use 'heads' or 'tails'*")
            return
        
        amount = int(parts[2])
        if amount <= 0:
            bot.reply_to(message, "*❌ Amount must be positive*")
            return
        
        current_credits = get_credits(user_id)
        if amount > current_credits:
            bot.reply_to(message, f"*❌ INSUFFICIENT CREDITS!*\n*Balance: {current_credits} 💰*\n*Required: {amount} 💰*")
            return
        
        # Random result
        result = random.choice(["heads", "tails"])
        
        if choice == result:
            # WIN
            update_credits(user_id, amount)
            new_credits = get_credits(user_id)
            
            bot.reply_to(message, 
                f"*🎉 YOU WON!*\n\n"
                f"*Your bet:* {choice.upper()}\n"
                f"*Result:* {result.upper()}\n\n"
                f"*You won:* {amount * 2} 💰\n"
                f"*New balance:* {new_credits} 💰")
        else:
            # LOSE
            update_credits(user_id, -amount)
            new_credits = get_credits(user_id)
            
            bot.reply_to(message, 
                f"*😞 YOU LOST!*\n\n"
                f"*Your bet:* {choice.upper()}\n"
                f"*Result:* {result.upper()}\n\n"
                f"*You lost:* {amount} 💰\n"
                f"*New balance:* {new_credits} 💰")
                
    except ValueError:
        bot.reply_to(message, "*❌ Invalid amount! Use numbers only*")
    except Exception as e:
        bot.reply_to(message, f"*❌ Error: {str(e)}*")

# ---------- ADMIN ADD CREDITS ----------
@bot.message_handler(commands=['add'])
def add_credits(message):
    # Check if user is admin
    if message.from_user.id not in [7687078555, 1315564307]:
        bot.reply_to(message, "*❌ YOU ARE NOT ADMIN*")
        return
    
    # Check reply to user
    if not message.reply_to_message:
        bot.reply_to(message, "*❌ REPLY TO A USER*\n*Example: /add 5000 (reply to user message)*")
        return
    
    # Get amount
    parts = message.text.split()
    if len(parts) < 2:
        bot.reply_to(message, "*❌ INVALID FORMAT*\n*Use: /add <amount>*\n*Example: /add 5000*")
        return
    
    try:
        amount = int(parts[1])
        if amount <= 0:
            bot.reply_to(message, "*❌ Amount must be positive*")
            return
    except:
        bot.reply_to(message, "*❌ Invalid amount! Use numbers only*")
        return
    
    # Target user
    target_user = message.reply_to_message.from_user
    target_id = str(target_user.id)
    
    # Update credits
    current = get_credits(target_user.id)
    new_total = update_credits(target_user.id, amount)
    
    bot.reply_to(message, 
        f"*✅ CREDITS ADDED SUCCESSFULLY!*\n\n"
        f"*User:* [{target_user.first_name}](tg://user?id={target_user.id})\n"
        f"*Amount Added:* +{amount} 💰\n"
        f"*Previous Balance:* {current} 💰\n"
        f"*New Balance:* {new_total} 💰\n\n"
        f"*Added by Admin* 👑")

# ---------- DICE GAME ----------
@bot.message_handler(commands=['dice'])
def dice_game(message):
    user_id = message.from_user.id
    
    try:
        parts = message.text.split()
        if len(parts) < 2:
            bot.reply_to(message, "*🎲 USE: /dice <amount>*\n*Example: /dice 1000*")
            return
        
        amount = int(parts[1])
        if amount <= 0:
            bot.reply_to(message, "*❌ Amount must be positive*")
            return
        
        # Check credits
        current_credits = get_credits(user_id)
        if amount > current_credits:
            bot.reply_to(message, f"*❌ INSUFFICIENT CREDITS!*\n*You have only {current_credits} 💰*\n*You need {amount} 💰*")
            return
        
        # Roll dice (1-6)
        dice = random.randint(1, 6)
        
        # Multiplier based on dice number
        multipliers = {
            1: 0.0,    # 0x - loss everything
            2: 0.25,   # 0.25x
            3: 0.5,    # 0.5x
            4: 1.25,   # 1.25x
            5: 1.5,    # 1.5x
            6: 2.5     # 2.5x
        }
        
        multiplier = multipliers[dice]
        win_amount = int(amount * multiplier)
        
        # Update credits
        if multiplier > 0:
            # Win - add profit
            profit = win_amount - amount
            update_credits(user_id, profit)
            new_credits = get_credits(user_id)
            
            message_text = (
                f"*🎲 DICE ROLLED ON {dice}!*\n\n"
                f"*You have won {win_amount} 👾 ({multiplier}x)*\n"
                f"*New balance: {new_credits} 💰*"
            )
        else:
            # Loss - amount gone
            update_credits(user_id, -amount)
            new_credits = get_credits(user_id)
            
            message_text = (
                f"*🎲 DICE ROLLED ON {dice}!*\n\n"
                f"*You have won 0 👾 (0x)*\n"
                f"*You lost {amount} 👾*\n"
                f"*New balance: {new_credits} 💰*"
            )
        
        bot.reply_to(message, message_text)
        
    except ValueError:
        bot.reply_to(message, "*❌ Invalid amount! Use numbers only*\n*Example: /dice 1000*")
    except Exception as e:
        bot.reply_to(message, f"*❌ Error: {str(e)}*")


# ---------- CRICKETER SHOPPING SYSTEM ----------

CRICKETERS = {
    # INDIANS (All 200k+)
    "virat": {"name": "Virat Kohli", "price": 1000000, "country": "🇮🇳"},
    "rohit": {"name": "Rohit Sharma", "price": 1000000, "country": "🇮🇳"},
    "dhoni": {"name": "MS Dhoni", "price": 1000000, "country": "🇮🇳"},
    "bumrah": {"name": "Jasprit Bumrah", "price": 450000, "country": "🇮🇳"},
    "hardik": {"name": "Hardik Pandya", "price": 400000, "country": "🇮🇳"},
    "surya": {"name": "Suryakumar Yadav", "price": 350000, "country": "🇮🇳"},
    "jadeja": {"name": "Ravindra Jadeja", "price": 300000, "country": "🇮🇳"},
    "klrahul": {"name": "KL Rahul", "price": 280000, "country": "🇮🇳"},
    "pant": {"name": "Rishabh Pant", "price": 300000, "country": "🇮🇳"},
    "gill": {"name": "Shubman Gill", "price": 250000, "country": "🇮🇳"},
    "iyer": {"name": "Shreyas Iyer", "price": 220000, "country": "🇮🇳"},
    "shami": {"name": "Mohammed Shami", "price": 250000, "country": "🇮🇳"},
    "kuldeep": {"name": "Kuldeep Yadav", "price": 200000, "country": "🇮🇳"},
    "axar": {"name": "Axar Patel", "price": 200000, "country": "🇮🇳"},
    "ishan": {"name": "Ishan Kishan", "price": 200000, "country": "🇮🇳"},
    
    # PAKISTAN
    "babar": {"name": "Babar Azam", "price": 300000, "country": "🇵🇰"},
    "shaheen": {"name": "Shaheen Afridi", "price": 250000, "country": "🇵🇰"},
    "rizwan": {"name": "Mohammad Rizwan", "price": 200000, "country": "🇵🇰"},
    "shadab": {"name": "Shadab Khan", "price": 150000, "country": "🇵🇰"},
    "haris": {"name": "Haris Rauf", "price": 130000, "country": "🇵🇰"},
    "fakhar": {"name": "Fakhar Zaman", "price": 120000, "country": "🇵🇰"},
    "imam": {"name": "Imam-ul-Haq", "price": 100000, "country": "🇵🇰"},
    "naseem": {"name": "Naseem Shah", "price": 110000, "country": "🇵🇰"},
    
    # AUSTRALIA
    "smith": {"name": "Steve Smith", "price": 280000, "country": "🇦🇺"},
    "warner": {"name": "David Warner", "price": 260000, "country": "🇦🇺"},
    "cummins": {"name": "Pat Cummins", "price": 220000, "country": "🇦🇺"},
    "maxwell": {"name": "Glenn Maxwell", "price": 240000, "country": "🇦🇺"},
    "starc": {"name": "Mitchell Starc", "price": 210000, "country": "🇦🇺"},
    "zampa": {"name": "Adam Zampa", "price": 130000, "country": "🇦🇺"},
    "head": {"name": "Travis Head", "price": 140000, "country": "🇦🇺"},
    "hazlewood": {"name": "Josh Hazlewood", "price": 150000, "country": "🇦🇺"},
    
    # NEW ZEALAND
    "kane": {"name": "Kane Williamson", "price": 250000, "country": "🇳🇿"},
    "boult": {"name": "Trent Boult", "price": 190000, "country": "🇳🇿"},
    "conway": {"name": "Devon Conway", "price": 150000, "country": "🇳🇿"},
    "lockie": {"name": "Lockie Ferguson", "price": 120000, "country": "🇳🇿"},
    "daryl": {"name": "Daryl Mitchell", "price": 130000, "country": "🇳🇿"},
    "glenn": {"name": "Glenn Phillips", "price": 110000, "country": "🇳🇿"},
    
    # SOUTH AFRICA
    "quinton": {"name": "Quinton de Kock", "price": 220000, "country": "🇿🇦"},
    "rabada": {"name": "Kagiso Rabada", "price": 200000, "country": "🇿🇦"},
    "markram": {"name": "Aiden Markram", "price": 160000, "country": "🇿🇦"},
    "miller": {"name": "David Miller", "price": 140000, "country": "🇿🇦"},
    "rvdussen": {"name": "Rassie van der Dussen", "price": 120000, "country": "🇿🇦"},
    "shamsi": {"name": "Tabraiz Shamsi", "price": 100000, "country": "🇿🇦"},
    
    # ENGLAND
    "stokes": {"name": "Ben Stokes", "price": 300000, "country": "🏴󠁧󠁢󠁥󠁮󠁧󠁿"},
    "buttler": {"name": "Jos Buttler", "price": 270000, "country": "🏴󠁧󠁢󠁥󠁮󠁧󠁿"},
    "bairstow": {"name": "Jonny Bairstow", "price": 180000, "country": "🏴󠁧󠁢󠁥󠁮󠁧󠁿"},
    "root": {"name": "Joe Root", "price": 200000, "country": "🏴󠁧󠁢󠁥󠁮󠁧󠁿"},
    "moeen": {"name": "Moeen Ali", "price": 130000, "country": "🏴󠁧󠁢󠁥󠁮󠁧󠁿"},
    "archer": {"name": "Jofra Archer", "price": 190000, "country": "🏴󠁧󠁢󠁥󠁮󠁧󠁿"},
    
    # SRI LANKA
    "hasaranga": {"name": "Wanindu Hasaranga", "price": 150000, "country": "🇱🇰"},
    "kusal": {"name": "Kusal Mendis", "price": 100000, "country": "🇱🇰"},
    "pathirana": {"name": "Matheesha Pathirana", "price": 90000, "country": "🇱🇰"},
    
    # BANGLADESH
    "shakib": {"name": "Shakib Al Hasan", "price": 160000, "country": "🇧🇩"},
    "litton": {"name": "Litton Das", "price": 80000, "country": "🇧🇩"},
}

# ---------- SHOP COMMAND ----------
@bot.message_handler(commands=['shop'])
def shop(message):
    text = "*🏪 CRICKETER SHOP*\n\n"
    
    countries = {}
    for key, player in CRICKETERS.items():
        country = player["country"]
        if country not in countries:
            countries[country] = []
        countries[country].append(player)
    
    for country, players in countries.items():
        text += f"\n*{country}*\n"
        for player in players:
            text += f"{player['name']} - {player['price']} 💰\n"
    
    text += f"\n*Total: {len(CRICKETERS)} players*"
    text += "\n\nUse /buy <name> to purchase\nExample: /buy virat"
    
    bot.reply_to(message, text)

# ---------- BUY COMMAND ----------
@bot.message_handler(commands=['buy'])
def buy_player(message):
    user_id = str(message.from_user.id)
    
    try:
        parts = message.text.split()
        if len(parts) < 2:
            bot.reply_to(message, "*❌ USE: /buy <player>*\n*Example: /buy virat*")
            return
        
        player_key = parts[1].lower()
        
        if player_key not in CRICKETERS:
            bot.reply_to(message, "*❌ INVALID PLAYER!*\n*Use /shop to see available players*")
            return
        
        player = CRICKETERS[player_key]
        price = player["price"]
        
        # Check credits
        credits = get_credits(message.from_user.id)
        if credits < price:
            bot.reply_to(message, f"*❌ INSUFFICIENT CREDITS!*\n\n*Need: {price} 💰*\n*You have: {credits} 💰*\n\n*Play /dice to earn more credits!*")
            return
        
        # Load user data
        data = load_data()
        if "collection" not in data:
            data["collection"] = {}
        
        if user_id not in data["collection"]:
            data["collection"][user_id] = []
        
        # Check if already owned
        if player_key in data["collection"][user_id]:
            bot.reply_to(message, f"*❌ YOU ALREADY OWN {player['name']}!*")
            return
        
        # Purchase
        data["collection"][user_id].append(player_key)
        save_data(data)
        
        # Deduct credits
        update_credits(message.from_user.id, -price)
        new_credits = get_credits(message.from_user.id)
        
        bot.reply_to(message, 
            f"*✅ PLAYER ADDED TO COLLECTION!*\n\n"
            f"*{player['name']}* {player['country']}\n"
            f"*Price:* {price} 💰\n"
            f"*Remaining credits:* {new_credits} 💰\n\n"
            f"*Total players:* {len(data['collection'][user_id])}/{len(CRICKETERS)}")
        
    except Exception as e:
        bot.reply_to(message, f"*❌ Error: {str(e)}*")

# ---------- MYTEAM COMMAND ----------
@bot.message_handler(commands=['myteam'])
def myteam(message):
    user_id = str(message.from_user.id)
    
    data = load_data()
    if "collection" not in data or user_id not in data["collection"]:
        bot.reply_to(message, "*❌ YOU HAVE NO PLAYERS!*\n*Use /shop and /buy to get players*")
        return
    
    collection = data["collection"][user_id]
    
    if len(collection) == 0:
        bot.reply_to(message, "*❌ YOU HAVE NO PLAYERS!*\n*Use /shop and /buy to get players*")
        return
    
    # Group by country
    countries = {}
    for player_key in collection:
        if player_key in CRICKETERS:
            player = CRICKETERS[player_key]
            country = player["country"]
            if country not in countries:
                countries[country] = []
            countries[country].append(player["name"])
    
    text = "*👑 YOUR CRICKETER COLLECTION*\n\n"
    for country, players in countries.items():
        text += f"*{country} ({len(players)}):*\n"
        for i, name in enumerate(players, 1):
            text += f"{i}. {name}\n"
        text += "\n"
    
    text += f"*Total: {len(collection)}/{len(CRICKETERS)} players*"
    
    bot.reply_to(message, text)

# ---------- TOP COLLECTORS ----------
@bot.message_handler(commands=['top'])
def top_collectors(message):
    data = load_data()
    
    if "collection" not in data or len(data["collection"]) == 0:
        bot.reply_to(message, "*❌ No collectors found!*")
        return
    
    # Sort users by collection size
    users = []
    for user_id, collection in data["collection"].items():
        try:
            user = bot.get_chat(int(user_id))
            name = user.first_name
        except:
            name = f"User_{user_id[:5]}"
        
        users.append((name, len(collection), user_id))
    
    users.sort(key=lambda x: x[1], reverse=True)
    top_10 = users[:10]
    
    text = "*🏆 TOP 10 COLLECTORS*\n\n"
    
    medals = ["🥇", "🥈", "🥉"]
    for i, (name, count, user_id) in enumerate(top_10, 1):
        medal = medals[i-1] if i <= 3 else f"{i}."
        text += f"{medal} {name} - {count}/{len(CRICKETERS)} players\n"
    
    # Get user's rank
    user_id = str(message.from_user.id)
    user_collection = data["collection"].get(user_id, [])
    user_count = len(user_collection)
    
    rank = 1
    for other_id, collection in data["collection"].items():
        if len(collection) > user_count:
            rank += 1
    
    text += f"\n━━━━━━━━━━━━━━━━━━━━"
    text += f"\n*Your rank:* #{rank} ({user_count}/{len(CRICKETERS)} players)"
    
    bot.reply_to(message, text)

# ---------- DAILY REWARD ----------
@bot.message_handler(commands=['daily'])
def daily_reward(message):
    user_id = str(message.from_user.id)
    
    data = load_data()
    
    # Initialize daily tracking
    if "daily" not in data:
        data["daily"] = {}
    
    import time
    current_time = time.time()
    
    # Check if user has claimed daily reward before
    if user_id in data["daily"]:
        last_claim = data["daily"][user_id]
        time_passed = current_time - last_claim
        hours_passed = time_passed / 3600
        
        if hours_passed < 24:
            remaining = 24 - hours_passed
            hours_left = int(remaining)
            minutes_left = int((remaining - hours_left) * 60)
            
            bot.reply_to(message, 
                f"*⏰ DAILY REWARD ALREADY CLAIMED!*\n\n"
                f"*Next reward available in:*\n"
                f"*{hours_left} hours {minutes_left} minutes*\n\n"
                f"*Come back tomorrow!* 🗓️")
            return
    
    # Give 500 credits
    update_credits(message.from_user.id, 500)
    new_credits = get_credits(message.from_user.id)
    
    # Update last claim time
    data["daily"][user_id] = current_time
    save_data(data)
    
    bot.reply_to(message,
        f"*🎁 DAILY REWARD CLAIMED!*\n\n"
        f"*You received:* +500 💰\n"
        f"*New balance:* {new_credits} 💰\n\n"
        f"*Come back tomorrow for more!* ✅")


# ---------- MINES GAME WITH BUTTONS ----------
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

active_mines_games = {}

@bot.message_handler(commands=['mines'])
def mines_game(message):
    user_id = message.from_user.id
    
    try:
        parts = message.text.split()
        if len(parts) < 2:
            bot.reply_to(message, "*💣 USAGE: /mines <amount> <bombs>*\n*Example: /mines 10000 3*\n*Bombs: 1 to 24*")
            return
        
        amount = int(parts[1])
        if amount <= 0:
            bot.reply_to(message, "*❌ Amount must be positive*")
            return
        
        bombs = 3
        if len(parts) >= 3:
            bombs = int(parts[2])
        
        if bombs < 1 or bombs > 24:
            bot.reply_to(message, "*❌ Invalid bomb count! Use 1 to 24*")
            return
        
        current_credits = get_credits(user_id)
        if amount > current_credits:
            bot.reply_to(message, f"*❌ INSUFFICIENT CREDITS!*\n*Balance: {current_credits} 💰*\n*Required: {amount} 💰*")
            return
        
        update_credits(user_id, -amount)
        
        bomb_positions = random.sample(range(1, 26), bombs)
        
        active_mines_games[user_id] = {
            "bet": amount,
            "bombs": bombs,
            "bomb_positions": bomb_positions,
            "opened": [],
            "game_active": True,
            "message_id": None,
            "chat_id": message.chat.id
        }
        
        send_mines_board(message.chat.id, user_id)
        
    except ValueError:
        bot.reply_to(message, "*❌ Invalid amount! Use numbers only*")
    except Exception as e:
        bot.reply_to(message, f"*❌ Error: {str(e)}*")

def send_mines_board(chat_id, user_id, edit=False):
    game = active_mines_games.get(user_id)
    if not game:
        return
    
    keyboard = InlineKeyboardMarkup(row_width=5)
    
    for row in range(5):
        row_buttons = []
        for col in range(5):
            box_num = row * 5 + col + 1
            if box_num in game["opened"]:
                if box_num in game["bomb_positions"]:
                    text = "💣"
                else:
                    text = "✅"
            else:
                text = "❓"
            row_buttons.append(InlineKeyboardButton(text=text, callback_data=f"mb_{user_id}_{box_num}"))
        keyboard.row(*row_buttons)
    
    keyboard.row(InlineKeyboardButton(text="💰 CASH OUT 💰", callback_data=f"mc_{user_id}"))
    
    multiplier = calculate_multiplier(len(game["opened"]), game["bombs"])
    current_winnings = int(game["bet"] * multiplier)
    safe_boxes = 25 - game["bombs"]
    risk_percent = int((game["bombs"] / 25) * 100)
    
    text = f"*💣 MINES GAME*\n\n"
    text += f"*Bet:* {game['bet']} 💰\n"
    text += f"*Bombs:* {game['bombs']} 💣 (Risk: {risk_percent}%)\n"
    text += f"*Safe Boxes:* {safe_boxes}\n"
    text += f"*Opened:* {len(game['opened'])}/{safe_boxes}\n"
    text += f"*Multiplier:* {multiplier}x\n"
    text += f"*Current Winnings:* {current_winnings} 💰\n\n"
    text += f"*Click ❓ boxes to reveal*"
    
    if edit and game.get("message_id"):
        try:
            bot.edit_message_text(text, chat_id, game["message_id"], parse_mode="Markdown", reply_markup=keyboard)
        except:
            msg = bot.send_message(chat_id, text, parse_mode="Markdown", reply_markup=keyboard)
            game["message_id"] = msg.message_id
    else:
        msg = bot.send_message(chat_id, text, parse_mode="Markdown", reply_markup=keyboard)
        game["message_id"] = msg.message_id

def calculate_multiplier(opened_count, total_bombs):
    safe_boxes = 25 - total_bombs
    
    if opened_count == 0:
        return 1.0
    
    if safe_boxes == 0:
        return 1.0
    
    base_multiplier = safe_boxes / (safe_boxes - opened_count)
    bonus = opened_count * 0.05
    multiplier = base_multiplier + bonus
    
    return round(min(multiplier, 100), 2)

@bot.callback_query_handler(func=lambda call: True)
def mines_callback(call):
    data = call.data
    
    if not data.startswith(("mb_", "mc_")):
        return
    
    parts = data.split("_")
    action = parts[0]
    game_user_id = int(parts[1])
    user_id = call.from_user.id
    
    if user_id != game_user_id:
        bot.answer_callback_query(call.id, "❌ This is not your game!", show_alert=True)
        return
    
    game = active_mines_games.get(user_id)
    if not game or not game["game_active"]:
        bot.answer_callback_query(call.id, "❌ Game over! Use /mines to start new", show_alert=True)
        return
    
    # Cashout
    if action == "mc":
        multiplier = calculate_multiplier(len(game["opened"]), game["bombs"])
        winnings = int(game["bet"] * multiplier)
        
        update_credits(user_id, winnings)
        new_credits = get_credits(user_id)
        
        game["game_active"] = False
        
        keyboard = InlineKeyboardMarkup(row_width=5)
        for row in range(5):
            row_buttons = []
            for col in range(5):
                box_num = row * 5 + col + 1
                if box_num in game["bomb_positions"]:
                    text = "💣"
                elif box_num in game["opened"]:
                    text = "✅"
                else:
                    text = "❓"
                row_buttons.append(InlineKeyboardButton(text=text, callback_data="disabled"))
            keyboard.row(*row_buttons)
        
        text = f"*💰 CASHED OUT*\n\n"
        text += f"*Bet:* {game['bet']} 💰\n"
        text += f"*Multiplier:* {multiplier}x\n"
        text += f"*Won:* {winnings} 💰\n"
        text += f"*Profit:* +{winnings - game['bet']} 💰\n"
        text += f"*New Balance:* {new_credits} 💰"
        
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="Markdown", reply_markup=keyboard)
        del active_mines_games[user_id]
        bot.answer_callback_query(call.id, f"Cashed out {winnings} credits!")
        return
    
    # Open box
    box_num = int(parts[2])
    
    if box_num in game["opened"]:
        bot.answer_callback_query(call.id, "❌ Box already opened!", show_alert=True)
        return
    
    # Bomb hit
    if box_num in game["bomb_positions"]:
        game["opened"].append(box_num)
        game["game_active"] = False
        
        keyboard = InlineKeyboardMarkup(row_width=5)
        for row in range(5):
            row_buttons = []
            for col in range(5):
                box = row * 5 + col + 1
                if box in game["bomb_positions"]:
                    text = "💣"
                elif box in game["opened"]:
                    text = "✅"
                else:
                    text = "❓"
                row_buttons.append(InlineKeyboardButton(text=text, callback_data="disabled"))
            keyboard.row(*row_buttons)
        
        text = f"*💥 BOOM! BOMB HIT*\n\n"
        text += f"*Box {box_num} contained a bomb*\n"
        text += f"*You lost:* {game['bet']} 💰\n\n"
        text += f"*Game over! Use /mines to play again*"
        
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="Markdown", reply_markup=keyboard)
        del active_mines_games[user_id]
        bot.answer_callback_query(call.id, f"💥 Bomb! Lost {game['bet']} credits!")
        return
    
    # Safe box
    game["opened"].append(box_num)
    
    # Check win condition
    safe_boxes = 25 - game["bombs"]
    if len(game["opened"]) == safe_boxes:
        multiplier = calculate_multiplier(len(game["opened"]), game["bombs"])
        winnings = int(game["bet"] * multiplier)
        
        update_credits(user_id, winnings)
        new_credits = get_credits(user_id)
        
        game["game_active"] = False
        
        keyboard = InlineKeyboardMarkup(row_width=5)
        for row in range(5):
            row_buttons = []
            for col in range(5):
                box = row * 5 + col + 1
                if box in game["bomb_positions"]:
                    text = "💣"
                else:
                    text = "✅"
                row_buttons.append(InlineKeyboardButton(text=text, callback_data="disabled"))
            keyboard.row(*row_buttons)
        
        text = f"*🎉 PERFECT! ALL SAFE BOXES OPENED*\n\n"
        text += f"*Final Multiplier:* {multiplier}x\n"
        text += f"*You won:* {winnings} 💰\n"
        text += f"*New Balance:* {new_credits} 💰"
        
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="Markdown", reply_markup=keyboard)
        del active_mines_games[user_id]
        bot.answer_callback_query(call.id, f"🎉 Won {winnings} credits!")
        return
    
    # Update board
    send_mines_board(call.message.chat.id, user_id, edit=True)
    bot.answer_callback_query(call.id, "✅ Safe! Continue playing")

# ---------- SHOP2 - 150 NEW UNIQUE CRICKETERS (Merged with existing) ----------
SHOP2_PLAYERS = {
    # 🇮🇳 INDIA - LEGENDS
    "sachin": {"name": "Sachin Tendulkar", "price": 2000000, "country": "🇮🇳 India"},
    "dravid": {"name": "Rahul Dravid", "price": 1500000, "country": "🇮🇳 India"},
    "ganguly": {"name": "Sourav Ganguly", "price": 1400000, "country": "🇮🇳 India"},
    "laxman": {"name": "VVS Laxman", "price": 1300000, "country": "🇮🇳 India"},
    "sehwag": {"name": "Virender Sehwag", "price": 1350000, "country": "🇮🇳 India"},
    "zaheer": {"name": "Zaheer Khan", "price": 1200000, "country": "🇮🇳 India"},
    "yuvi": {"name": "Yuvraj Singh", "price": 1450000, "country": "🇮🇳 India"},
    "harbhajan": {"name": "Harbhajan Singh", "price": 1100000, "country": "🇮🇳 India"},
    "kumble": {"name": "Anil Kumble", "price": 1250000, "country": "🇮🇳 India"},
    "raina": {"name": "Suresh Raina", "price": 950000, "country": "🇮🇳 India"},
    "gambhir": {"name": "Gautam Gambhir", "price": 1000000, "country": "🇮🇳 India"},
    "chahal": {"name": "Yuzvendra Chahal", "price": 450000, "country": "🇮🇳 India"},
    "siraj": {"name": "Mohammed Siraj", "price": 350000, "country": "🇮🇳 India"},
    
    # 🇵🇰 PAKISTAN - LEGENDS
    "wasim": {"name": "Wasim Akram", "price": 1400000, "country": "🇵🇰 Pakistan"},
    "waqar": {"name": "Waqar Younis", "price": 1300000, "country": "🇵🇰 Pakistan"},
    "imran": {"name": "Imran Khan", "price": 1600000, "country": "🇵🇰 Pakistan"},
    "afridi": {"name": "Shahid Afridi", "price": 1000000, "country": "🇵🇰 Pakistan"},
    "younis": {"name": "Younis Khan", "price": 900000, "country": "🇵🇰 Pakistan"},
    "hafeez": {"name": "Mohammad Hafeez", "price": 600000, "country": "🇵🇰 Pakistan"},
    "amir": {"name": "Mohammad Amir", "price": 500000, "country": "🇵🇰 Pakistan"},
    
    # 🇦🇺 AUSTRALIA - LEGENDS
    "ponting": {"name": "Ricky Ponting", "price": 1700000, "country": "🇦🇺 Australia"},
    "gilchrist": {"name": "Adam Gilchrist", "price": 1600000, "country": "🇦🇺 Australia"},
    "warne": {"name": "Shane Warne", "price": 1500000, "country": "🇦🇺 Australia"},
    "mcgrath": {"name": "Glenn McGrath", "price": 1450000, "country": "🇦🇺 Australia"},
    "brett_lee": {"name": "Brett Lee", "price": 1400000, "country": "🇦🇺 Australia"},
    "hayden": {"name": "Matthew Hayden", "price": 1350000, "country": "🇦🇺 Australia"},
    "clarke": {"name": "Michael Clarke", "price": 1200000, "country": "🇦🇺 Australia"},
    "hussey": {"name": "Mike Hussey", "price": 1050000, "country": "🇦🇺 Australia"},
    
    # 🇳🇿 NEW ZEALAND - LEGENDS
    "hadlee": {"name": "Richard Hadlee", "price": 1300000, "country": "🇳🇿 New Zealand"},
    "mccullum": {"name": "Brendon McCullum", "price": 1100000, "country": "🇳🇿 New Zealand"},
    "vettori": {"name": "Daniel Vettori", "price": 1000000, "country": "🇳🇿 New Zealand"},
    "taylor": {"name": "Ross Taylor", "price": 800000, "country": "🇳🇿 New Zealand"},
    "southee": {"name": "Tim Southee", "price": 500000, "country": "🇳🇿 New Zealand"},
    
    # 🇿🇦 SOUTH AFRICA - LEGENDS
    "kallis": {"name": "Jacques Kallis", "price": 1600000, "country": "🇿🇦 South Africa"},
    "smith": {"name": "Graeme Smith", "price": 1300000, "country": "🇿🇦 South Africa"},
    "abd": {"name": "AB de Villiers", "price": 1500000, "country": "🇿🇦 South Africa"},
    "steyn": {"name": "Dale Steyn", "price": 1400000, "country": "🇿🇦 South Africa"},
    "amla": {"name": "Hashim Amla", "price": 1200000, "country": "🇿🇦 South Africa"},
    "gibbs": {"name": "Herschelle Gibbs", "price": 1100000, "country": "🇿🇦 South Africa"},
    "jonty": {"name": "Jonty Rhodes", "price": 1050000, "country": "🇿🇦 South Africa"},
    
    # 🏴󠁧󠁢󠁥󠁮󠁧󠁿 ENGLAND - LEGENDS
    "botham": {"name": "Ian Botham", "price": 1400000, "country": "🏴󠁧󠁢󠁥󠁮󠁧󠁿 England"},
    "flintoff": {"name": "Andrew Flintoff", "price": 1300000, "country": "🏴󠁧󠁢󠁥󠁮󠁧󠁿 England"},
    "pietersen": {"name": "Kevin Pietersen", "price": 1200000, "country": "🏴󠁧󠁢󠁥󠁮󠁧󠁿 England"},
    "anderson": {"name": "James Anderson", "price": 850000, "country": "🏴󠁧󠁢󠁥󠁮󠁧󠁿 England"},
    "morgan": {"name": "Eoin Morgan", "price": 700000, "country": "🏴󠁧󠁢󠁥󠁮󠁧󠁿 England"},
    
    # 🇱🇰 SRI LANKA - LEGENDS
    "sangakkara": {"name": "Kumar Sangakkara", "price": 1400000, "country": "🇱🇰 Sri Lanka"},
    "jayawardene": {"name": "Mahela Jayawardene", "price": 1300000, "country": "🇱🇰 Sri Lanka"},
    "malinga": {"name": "Lasith Malinga", "price": 1200000, "country": "🇱🇰 Sri Lanka"},
    "dilshan": {"name": "Tillakaratne Dilshan", "price": 900000, "country": "🇱🇰 Sri Lanka"},
    "vaas": {"name": "Chaminda Vaas", "price": 850000, "country": "🇱🇰 Sri Lanka"},
    
    # 🇧🇩 BANGLADESH
    "mortaza": {"name": "Mashrafe Mortaza", "price": 700000, "country": "🇧🇩 Bangladesh"},
    "tamim": {"name": "Tamim Iqbal", "price": 650000, "country": "🇧🇩 Bangladesh"},
    "mushfiqur": {"name": "Mushfiqur Rahim", "price": 600000, "country": "🇧🇩 Bangladesh"},
    "mustafizur": {"name": "Mustafizur Rahman", "price": 500000, "country": "🇧🇩 Bangladesh"},
    
    # 🇿🇼 ZIMBABWE
    "flower": {"name": "Andy Flower", "price": 900000, "country": "🇿🇼 Zimbabwe"},
    "streak": {"name": "Heath Streak", "price": 750000, "country": "🇿🇼 Zimbabwe"},
    "raza": {"name": "Sikandar Raza", "price": 350000, "country": "🇿🇼 Zimbabwe"},
    
    # 🇦🇫 AFGHANISTAN
    "rashid": {"name": "Rashid Khan", "price": 500000, "country": "🇦🇫 Afghanistan"},
    "nabi": {"name": "Mohammad Nabi", "price": 500000, "country": "🇦🇫 Afghanistan"},
    
    # 🇮🇪 IRELAND
    "stirling": {"name": "Paul Stirling", "price": 350000, "country": "🇮🇪 Ireland"},
    "obrien": {"name": "Kevin O'Brien", "price": 320000, "country": "🇮🇪 Ireland"},
}

# ---------- MERGE SHOP2 INTO EXISTING CRICKETERS ----------
# Add all shop2 players to main CRICKETERS dictionary
for key, player in SHOP2_PLAYERS.items():
    if key not in CRICKETERS:
        CRICKETERS[key] = player

# Update shop command to show total count
# Replace your existing /shop command with this:
@bot.message_handler(commands=['shop'])
def shop(message):
    text = "*🏪 CRICKETER SHOP*\n\n"
    
    countries = {}
    for key, player in CRICKETERS.items():
        country = player["country"]
        if country not in countries:
            countries[country] = []
        countries[country].append(player)
    
    for country, players in countries.items():
        text += f"\n*{country}*\n"
        # Show only first 10 players per country to avoid spam
        for player in players[:10]:
            text += f"{player['name']} - {player['price']} 💰\n"
        if len(players) > 10:
            text += f"... and {len(players)-10} more\n"
    
    text += f"\n*Total: {len(CRICKETERS)} players*"
    text += "\n\nUse /buy <name> to purchase\nExample: /buy virat or /buy sachin"
    
    bot.reply_to(message, text)


# ---------- TIP COMMAND (Send credits to other users) ----------
@bot.message_handler(commands=['tip'])
def tip_credits(message):
    user_id = message.from_user.id
    
    try:
        # Check if replying to a user
        if not message.reply_to_message:
            bot.reply_to(message, "*❌ USAGE: Reply to a user's message with /tip <amount>*\n*Example: /tip 5000*")
            return
        
        parts = message.text.split()
        if len(parts) < 2:
            bot.reply_to(message, "*❌ USAGE: /tip <amount>*\n*Example: /tip 5000*")
            return
        
        amount = int(parts[1])
        if amount <= 0:
            bot.reply_to(message, "*❌ Amount must be positive*")
            return
        
        # Get receiver
        receiver = message.reply_to_message.from_user
        receiver_id = receiver.id
        receiver_name = receiver.first_name
        
        # Cannot tip yourself
        if user_id == receiver_id:
            bot.reply_to(message, "*❌ You cannot tip yourself!*")
            return
        
        # Check sender's credits
        sender_credits = get_credits(user_id)
        if amount > sender_credits:
            bot.reply_to(message, f"*❌ INSUFFICIENT CREDITS!*\n\n*You have:* {sender_credits} 💰\n*Need:* {amount} 💰")
            return
        
        # Transfer credits
        update_credits(user_id, -amount)  # Deduct from sender
        update_credits(receiver_id, amount)  # Add to receiver
        
        # Get updated balances
        new_sender_credits = get_credits(user_id)
        new_receiver_credits = get_credits(receiver_id)
        
        # Send confirmation
        bot.reply_to(message,
            f"*💰 TIP SENT!* 💰\n\n"
            f"*To:* [{receiver_name}](tg://user?id={receiver_id})\n"
            f"*Amount:* {amount} 💰\n\n"
            f"*Your new balance:* {new_sender_credits} 💰\n"
            f"*Receiver's new balance:* {new_receiver_credits} 💰")
        
        # Notify the receiver (optional)
        try:
            bot.send_message(receiver_id,
                f"*🎁 YOU RECEIVED A TIP!* 🎁\n\n"
                f"*From:* {message.from_user.first_name}\n"
                f"*Amount:* {amount} 💰\n"
                f"*New balance:* {new_receiver_credits} 💰")
        except:
            pass  # If receiver has blocked the bot
        
    except ValueError:
        bot.reply_to(message, "*❌ Invalid amount! Use numbers only*")
    except Exception as e:
        bot.reply_to(message, f"*❌ Error: {str(e)}*")

# ---------- ADMIN COMMAND: SET PLAYER PRICE ----------
@bot.message_handler(commands=['setprice'])
def set_player_price(message):
    # Check if admin
    if message.from_user.id not in ADMINS:
        bot.reply_to(message, "*❌ YOU ARE NOT ADMIN*")
        return
    
    try:
        parts = message.text.split()
        if len(parts) < 3:
            bot.reply_to(message, "*📝 USAGE: /setprice <player> <new_price>*\n*Example: /setprice virat 2000000*\n\n*Available players:*\n" + ", ".join(list(CRICKETERS.keys())[:20]))
            return
        
        player_key = parts[1].lower()
        new_price = int(parts[2])
        
        if new_price < 0:
            bot.reply_to(message, "*❌ Price cannot be negative*")
            return
        
        if player_key not in CRICKETERS:
            bot.reply_to(message, f"*❌ Player '{player_key}' not found!*\n*Use /shop to see all players*")
            return
        
        old_price = CRICKETERS[player_key]["price"]
        player_name = CRICKETERS[player_key]["name"]
        
        # Update price
        CRICKETERS[player_key]["price"] = new_price
        
        bot.reply_to(message,
            f"*💰 PLAYER PRICE UPDATED!* 💰\n\n"
            f"*Player:* {player_name}\n"
            f"*Old price:* {old_price} 💰\n"
            f"*New price:* {new_price} 💰\n\n"
            f"*Change:* {new_price - old_price:+} 💰")
        
    except ValueError:
        bot.reply_to(message, "*❌ Invalid price! Use numbers only*")
    except Exception as e:
        bot.reply_to(message, f"*❌ Error: {str(e)}*")


# ---------- IPL FANTASY BETTING SYSTEM ----------
import json
import os
from datetime import datetime

MATCHES_FILE = "ipl_matches.json"

def load_matches():
    if not os.path.exists(MATCHES_FILE):
        return {"matches": {}, "bets": {}, "points": {}, "next_id": 1}
    with open(MATCHES_FILE, "r") as f:
        try:
            return json.load(f)
        except:
            return {"matches": {}, "bets": {}, "points": {}, "next_id": 1}

def save_matches(data):
    with open(MATCHES_FILE, "w") as f:
        json.dump(data, f, indent=4)

# ---------- ADMIN: ADD MATCH ----------
@bot.message_handler(commands=['addmatch'])
def add_match(message):
    if message.from_user.id not in ADMINS:
        bot.reply_to(message, "*❌ YOU ARE NOT ADMIN*")
        return
    
    try:
        text = message.text[9:].strip()
        
        vs_index = text.lower().find("vs")
        if vs_index == -1:
            bot.reply_to(message, "*❌ USE: /addmatch TEAM1 vs TEAM2 DATE*\n*Example: /addmatch SRH vs RR 2026-04-13*")
            return
        
        before_vs = text[:vs_index].strip()
        after_vs = text[vs_index + 2:].strip()
        
        after_parts = after_vs.split()
        if len(after_parts) < 2:
            bot.reply_to(message, "*❌ USE: /addmatch TEAM1 vs TEAM2 DATE*")
            return
        
        team1 = before_vs.upper()
        team2 = after_parts[0].upper()
        date = after_parts[1]
        
        match_name = f"{team1} vs {team2}"
        
        data = load_matches()
        match_id = str(data.get("next_id", 1))
        
        if "matches" not in data:
            data["matches"] = {}
        
        data["matches"][match_id] = {
            "name": match_name,
            "date": date,
            "status": "upcoming",
            "winner": None,
            "teams": [team1, team2]
        }
        data["next_id"] = data.get("next_id", 1) + 1
        save_matches(data)
        
        bot.reply_to(message, f"*✅ MATCH ADDED!*\n\n*Match:* {match_name}\n*Date:* {date}\n*Status:* Upcoming")
        
    except Exception as e:
        bot.reply_to(message, f"*❌ Error: {str(e)}*")

# ---------- VIEW MATCHES ----------
@bot.message_handler(commands=['matches'])
def view_matches(message):
    data = load_matches()
    
    text = "*🏏 IPL MATCHES*\n\n"
    found = False
    
    for mid, match in data["matches"].items():
        if match["status"] == "upcoming":
            found = True
            teams = match.get("teams", [])
            team1 = teams[0] if len(teams) > 0 else "Team1"
            team2 = teams[1] if len(teams) > 1 else "Team2"
            
            text += f"*{match['name']}*\n"
            text += f"📅 Date: {match['date']}\n"
            text += f"⏳ Status: {match['status'].upper()}\n"
            text += f"💰 /betmatch {team1} <amount> or /betmatch {team2} <amount>\n\n"
    
    if not found:
        text += "*No upcoming matches*"
    
    text += f"\n*Your balance:* {get_credits(message.from_user.id)} 💰"
    
    bot.reply_to(message, text)

# ---------- PLACE BET ----------
@bot.message_handler(commands=['betmatch'])
def bet_match(message):
    user_id = str(message.from_user.id)
    
    try:
        parts = message.text.split()
        if len(parts) < 3:
            bot.reply_to(message, "*📝 USE: /betmatch <team> <amount>*\n*Example: /betmatch RR 50000*")
            return
        
        team = parts[1].upper()
        amount = int(parts[2])
        
        if amount <= 0:
            bot.reply_to(message, "*❌ Amount must be positive*")
            return
        
        data = load_matches()
        active_match = None
        match_id = None
        
        for mid, match in data["matches"].items():
            if match["status"] == "upcoming":
                teams = match.get("teams", [])
                if team in teams[0] or team in teams[1] if len(teams) > 1 else team in teams[0]:
                    active_match = match
                    match_id = mid
                    break
        
        if not active_match:
            bot.reply_to(message, f"*❌ No upcoming match found for {team}*")
            return
        
        credits = get_credits(message.from_user.id)
        if amount > credits:
            bot.reply_to(message, f"*❌ INSUFFICIENT CREDITS!*\n*You have: {credits} 💰*")
            return
        
        update_credits(message.from_user.id, -amount)
        
        if "bets" not in data:
            data["bets"] = {}
        
        bet_key = f"{user_id}_{match_id}"
        data["bets"][bet_key] = {
            "user_id": user_id,
            "match_id": match_id,
            "match_name": active_match["name"],
            "team": team,
            "amount": amount,
            "status": "active"
        }
        save_matches(data)
        
        bot.reply_to(message,
            f"*✅ BET PLACED!*\n\n"
            f"*Match:* {active_match['name']}\n"
            f"*Team:* {team}\n"
            f"*Amount:* {amount} 💰\n"
            f"*Potential win:* {amount * 2} 💰\n"
            f"*New balance:* {get_credits(message.from_user.id)} 💰")
        
    except ValueError:
        bot.reply_to(message, "*❌ Invalid amount*")
    except Exception as e:
        bot.reply_to(message, f"*❌ Error: {str(e)}*")

# ---------- MY BETS ----------
@bot.message_handler(commands=['mybets'])
def my_bets(message):
    user_id = str(message.from_user.id)
    data = load_matches()
    
    text = "*📋 YOUR ACTIVE BETS*\n\n"
    found = False
    
    for key, bet in data.get("bets", {}).items():
        if bet["user_id"] == user_id and bet["status"] == "active":
            found = True
            text += f"*{bet['match_name']}*\n"
            text += f"Team: {bet['team']}\n"
            text += f"Amount: {bet['amount']} 💰\n"
            text += f"To win: {bet['amount'] * 2} 💰\n\n"
    
    if not found:
        text += "*No active bets*"
    
    bot.reply_to(message, text)

# ---------- CANCEL BET ----------
@bot.message_handler(commands=['cancelbet'])
def cancel_bet(message):
    user_id = str(message.from_user.id)
    
    try:
        parts = message.text.split()
        if len(parts) < 2:
            bot.reply_to(message, "*📝 USE: /cancelbet <match_name>*\n*Example: /cancelbet SRH vs RR*")
            return
        
        match_name = " ".join(parts[1:])
        
        data = load_matches()
        bet_to_cancel = None
        bet_key = None
        
        for key, bet in data.get("bets", {}).items():
            if bet["user_id"] == user_id and bet["status"] == "active" and bet["match_name"].lower() == match_name.lower():
                bet_to_cancel = bet
                bet_key = key
                break
        
        if not bet_to_cancel:
            bot.reply_to(message, f"*❌ No active bet for {match_name}*")
            return
        
        update_credits(message.from_user.id, bet_to_cancel["amount"])
        
        data["bets"][bet_key]["status"] = "cancelled"
        save_matches(data)
        
        bot.reply_to(message,
            f"*✅ BET CANCELLED!*\n\n"
            f"*Match:* {bet_to_cancel['match_name']}\n"
            f"*Refund:* {bet_to_cancel['amount']} 💰\n"
            f"*New balance:* {get_credits(message.from_user.id)} 💰")
        
    except Exception as e:
        bot.reply_to(message, f"*❌ Error: {str(e)}*")

# ---------- ADMIN: DECLARE RESULT ----------
@bot.message_handler(commands=['result'])
def declare_result(message):
    if message.from_user.id not in ADMINS:
        bot.reply_to(message, "*❌ YOU ARE NOT ADMIN*")
        return
    
    try:
        text = message.text[7:].strip()
        
        vs_index = text.lower().find("vs")
        if vs_index == -1:
            bot.reply_to(message, "*📝 USE: /result TEAM1 vs TEAM2 WINNER*\n*Example: /result SRH vs RR RR*")
            return
        
        before_vs = text[:vs_index].strip()
        after_vs = text[vs_index + 2:].strip()
        
        after_parts = after_vs.split()
        if len(after_parts) < 1:
            bot.reply_to(message, "*❌ Specify winner*")
            return
        
        team1 = before_vs.upper()
        team2 = after_parts[0].upper()
        winner = after_parts[1].upper() if len(after_parts) > 1 else after_parts[0].upper()
        
        match_name = f"{team1} vs {team2}"
        
        data = load_matches()
        
        match_id = None
        match = None
        for mid, m in data["matches"].items():
            if m["name"].lower() == match_name.lower():
                match_id = mid
                match = m
                break
        
        if not match:
            bot.reply_to(message, f"*❌ Match '{match_name}' not found*")
            return
        
        if match["status"] != "upcoming":
            bot.reply_to(message, f"*❌ Match already declared! Winner: {match['winner']}*")
            return
        
        match["status"] = "completed"
        match["winner"] = winner
        
        winners_count = 0
        losers_count = 0
        total_payout = 0
        
        for key, bet in data.get("bets", {}).items():
            if bet["match_id"] == match_id and bet["status"] == "active":
                user_id = int(bet["user_id"])
                
                if bet["team"].upper() == winner:
                    win_amount = bet["amount"] * 2
                    update_credits(user_id, bet["amount"])
                    total_payout += win_amount
                    winners_count += 1
                    bet["status"] = "won"
                    
                    if "points" not in data:
                        data["points"] = {}
                    if str(user_id) not in data["points"]:
                        data["points"][str(user_id)] = {"points": 0}
                    data["points"][str(user_id)]["points"] = data["points"][str(user_id)].get("points", 0) + 10
                    
                    try:
                        bot.send_message(user_id,
                            f"*🎉 YOU WON!*\n\n"
                            f"*Match:* {match['name']}\n"
                            f"*Winner:* {winner}\n"
                            f"*Your bet:* {bet['amount']} 💰\n"
                            f"*You won:* {win_amount} 💰\n"
                            f"*Profit:* +{bet['amount']} 💰\n"
                            f"*Fantasy points:* +10 🏆\n"
                            f"*New balance:* {get_credits(user_id)} 💰")
                    except:
                        pass
                else:
                    losers_count += 1
                    bet["status"] = "lost"
                    
                    if "points" not in data:
                        data["points"] = {}
                    if str(user_id) not in data["points"]:
                        data["points"][str(user_id)] = {"points": 0}
                    data["points"][str(user_id)]["points"] = data["points"][str(user_id)].get("points", 0) - 5
                    
                    try:
                        bot.send_message(user_id,
                            f"*😞 YOU LOST!*\n\n"
                            f"*Match:* {match['name']}\n"
                            f"*Winner:* {winner}\n"
                            f"*Your bet:* {bet['amount']} 💰\n"
                            f"*You lost:* {bet['amount']} 💰\n"
                            f"*Fantasy points:* -5 📉\n"
                            f"*New balance:* {get_credits(user_id)} 💰")
                    except:
                        pass
        
        save_matches(data)
        
        bot.reply_to(message,
            f"*📢 MATCH RESULT!*\n\n"
            f"*Match:* {match['name']}\n"
            f"*Winner:* {winner} 🏆\n\n"
            f"✅ Winners: {winners_count}\n"
            f"❌ Losers: {losers_count}\n"
            f"💰 Total payout: {total_payout} 💰")
        
    except Exception as e:
        bot.reply_to(message, f"*❌ Error: {str(e)}*")

# ---------- FANTASY LEADERBOARD ----------
@bot.message_handler(commands=['top_fantasy'])
def top_fantasy(message):
    data = load_matches()
    
    if "points" not in data or len(data["points"]) == 0:
        bot.reply_to(message, "*🏆 No fantasy points data yet*")
        return
    
    users = []
    for user_id, stats in data["points"].items():
        try:
            user = bot.get_chat(int(user_id))
            name = user.first_name
        except:
            name = f"User_{user_id[:5]}"
        
        users.append((name, stats.get("points", 0)))
    
    users.sort(key=lambda x: x[1], reverse=True)
    top_10 = users[:10]
    
    text = "*🏆 FANTASY LEADERBOARD*\n\n"
    
    medals = ["👑", "🥈", "🥉"]
    for i, (name, points) in enumerate(top_10, 1):
        medal = medals[i-1] if i <= 3 else f"{i}."
        text += f"{medal} {name} - {points} pts\n"
    
    user_id = str(message.from_user.id)
    user_points = data["points"].get(user_id, {}).get("points", 0)
    
    rank = 1
    for other_id, stats in data["points"].items():
        if stats.get("points", 0) > user_points:
            rank += 1
    
    text += f"\n━━━━━━━━━━━━━━━━━━━━"
    text += f"\n*Your rank:* #{rank} ({user_points} pts)"
    
    bot.reply_to(message, text)

# ---------- ADMIN: ALL BETS ----------
# ---------- ADMIN: ALL BETS (WITH USERNAME) ----------
@bot.message_handler(commands=['allbets'])
def all_bets(message):
    if message.from_user.id not in ADMINS:
        bot.reply_to(message, "*❌ YOU ARE NOT ADMIN*")
        return
    
    data = load_matches()
    
    text = "*📊 ALL ACTIVE BETS*\n\n"
    found = False
    
    for key, bet in data.get("bets", {}).items():
        if bet["status"] == "active":
            found = True
            
            # Get username instead of user_id
            try:
                user = bot.get_chat(int(bet["user_id"]))
                user_name = user.first_name
            except:
                user_name = bet["user_id"]
            
            text += f"*{bet['match_name']}*\n"
            text += f"User: {user_name}\n"
            text += f"Team: {bet['team']} - {bet['amount']} 💰\n\n"
    
    if not found:
        text += "*No active bets*"
    
    bot.reply_to(message, text)

print("✅ IPL Fantasy System Loaded!")


# ---------- RUN ----------
print("Bot running...")
bot.infinity_polling()
