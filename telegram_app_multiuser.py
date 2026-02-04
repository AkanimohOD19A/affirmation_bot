from flask import Flask
from affirmations import get_affirmations
import os
from dotenv import load_dotenv
import telebot
from apscheduler.schedulers.background import BackgroundScheduler
import random
from datetime import datetime
import json

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Telegram Bot Token (get from @BotFather on Telegram)
BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')

# Initialize Telegram bot
bot = telebot.TeleBot(BOT_TOKEN)

# File to store user preferences
USERS_FILE = 'users.json'

# Initialize scheduler
scheduler = BackgroundScheduler()


def load_users():
    """Load user preferences from file"""
    try:
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def save_users(users):
    """Save user preferences to file"""
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)


def send_affirmation_to_user(chat_id):
    """Send a random affirmation to a specific user"""
    try:
        affirmation = get_affirmations()
        message = f"✨ {affirmation}"

        bot.send_message(chat_id, message)
        print(f"Affirmation sent to {chat_id} at {datetime.now()}")
    except Exception as e:
        print(f"Error sending message to {chat_id}: {e}")


def schedule_user_affirmations(chat_id, messages_per_day=3, start_hour=8, end_hour=22):
    """Schedule affirmations for a specific user"""
    # Remove existing jobs for this user
    for job in scheduler.get_jobs():
        if job.id.startswith(f'user_{chat_id}_'):
            scheduler.remove_job(job.id)

    # Generate random times
    for i in range(messages_per_day):
        random_hour = random.randint(start_hour, end_hour - 1)
        random_minute = random.randint(0, 59)

        scheduler.add_job(
            send_affirmation_to_user,
            'cron',
            args=[chat_id],
            hour=random_hour,
            minute=random_minute,
            id=f'user_{chat_id}_msg_{i}',
            replace_existing=True
        )

    print(f"Scheduled {messages_per_day} affirmations for user {chat_id}")


def reschedule_all_users():
    """Reschedule affirmations for all active users (runs daily at midnight)"""
    users = load_users()
    for chat_id, user_data in users.items():
        if user_data.get('active', True):
            schedule_user_affirmations(
                int(chat_id),
                user_data.get('messages_per_day', 3),
                user_data.get('start_hour', 8),
                user_data.get('end_hour', 22)
            )


# Bot command handlers
@bot.message_handler(commands=['start'])
def send_welcome(message):
    chat_id = str(message.chat.id)
    users = load_users()

    # Register new user
    if chat_id not in users:
        users[chat_id] = {
            'active': True,
            'messages_per_day': 3,
            'start_hour': 8,
            'end_hour': 22,
            'first_name': message.from_user.first_name,
            'username': message.from_user.username,
            'joined': datetime.now().isoformat()
        }
        save_users(users)

        # Schedule affirmations for new user
        schedule_user_affirmations(message.chat.id)

        welcome_text = f"""
Welcome {message.from_user.first_name}! ✨

You're now subscribed to receive 3 random affirmations daily between 8 AM - 10 PM.

Commands:
/affirmation - Get an instant affirmation
/schedule - See your schedule
/settings - Change your preferences
/pause - Pause daily affirmations
/resume - Resume daily affirmations
/help - Show this message

Enjoy your daily dose of positivity! 🌟
        """
    else:
        welcome_text = f"""
Welcome back {message.from_user.first_name}! ✨

You're already subscribed. Use /help to see available commands.
        """

    bot.reply_to(message, welcome_text)


@bot.message_handler(commands=['help'])
def send_help(message):
    help_text = """
📱 Available Commands:

/affirmation - Get an instant affirmation
/schedule - See today's schedule
/settings - View/change your preferences
/pause - Pause daily affirmations
/resume - Resume daily affirmations
/stats - See bot statistics
/help - Show this message

💡 You can also just send "affirmation" or "inspire" in a message!
    """
    bot.reply_to(message, help_text)


@bot.message_handler(commands=['affirmation'])
def send_instant_affirmation(message):
    affirmation = get_affirmations()
    bot.reply_to(message, f"✨ {affirmation}")


@bot.message_handler(commands=['schedule'])
def show_schedule(message):
    chat_id = str(message.chat.id)
    jobs = [job for job in scheduler.get_jobs() if job.id.startswith(f'user_{chat_id}_')]

    if jobs:
        times = []
        for job in jobs:
            trigger = job.trigger
            hour = trigger.fields[5].expressions[0].first
            minute = trigger.fields[4].expressions[0].first
            times.append(f"{hour:02d}:{minute:02d}")

        times.sort()
        schedule_info = f"📅 Your affirmations today:\n\n"
        for time in times:
            schedule_info += f"• {time}\n"
        schedule_info += f"\nNext schedule refresh: midnight"
        bot.reply_to(message, schedule_info)
    else:
        bot.reply_to(message, "No affirmations scheduled. Use /resume to start receiving them!")


@bot.message_handler(commands=['settings'])
def show_settings(message):
    chat_id = str(message.chat.id)
    users = load_users()

    if chat_id in users:
        user_data = users[chat_id]
        settings_text = f"""
⚙️ Your Settings:

📊 Messages per day: {user_data.get('messages_per_day', 3)}
🌅 Start time: {user_data.get('start_hour', 8)}:00
🌙 End time: {user_data.get('end_hour', 22)}:00
📱 Status: {'Active' if user_data.get('active', True) else 'Paused'}

To change settings, send:
/set_messages 5 (1-10 messages per day)
/set_hours 9 21 (start and end hours)
        """
        bot.reply_to(message, settings_text)
    else:
        bot.reply_to(message, "Please use /start first to register!")


@bot.message_handler(commands=['set_messages'])
def set_messages(message):
    try:
        chat_id = str(message.chat.id)
        users = load_users()

        # Parse the number from command
        parts = message.text.split()
        if len(parts) < 2:
            bot.reply_to(message, "Usage: /set_messages 5 (number between 1-10)")
            return

        num_messages = int(parts[1])
        if num_messages < 1 or num_messages > 10:
            bot.reply_to(message, "Please choose between 1-10 messages per day.")
            return

        users[chat_id]['messages_per_day'] = num_messages
        save_users(users)

        # Reschedule with new settings
        schedule_user_affirmations(
            message.chat.id,
            num_messages,
            users[chat_id].get('start_hour', 8),
            users[chat_id].get('end_hour', 22)
        )

        bot.reply_to(message, f"✅ Updated! You'll now receive {num_messages} affirmations per day.")
    except ValueError:
        bot.reply_to(message, "Please provide a valid number. Usage: /set_messages 5")


@bot.message_handler(commands=['set_hours'])
def set_hours(message):
    try:
        chat_id = str(message.chat.id)
        users = load_users()

        parts = message.text.split()
        if len(parts) < 3:
            bot.reply_to(message, "Usage: /set_hours 9 21 (start and end hour in 24h format)")
            return

        start_hour = int(parts[1])
        end_hour = int(parts[2])

        if start_hour < 0 or start_hour > 23 or end_hour < 0 or end_hour > 23:
            bot.reply_to(message, "Hours must be between 0-23")
            return

        if start_hour >= end_hour:
            bot.reply_to(message, "Start hour must be before end hour")
            return

        users[chat_id]['start_hour'] = start_hour
        users[chat_id]['end_hour'] = end_hour
        save_users(users)

        # Reschedule with new settings
        schedule_user_affirmations(
            message.chat.id,
            users[chat_id].get('messages_per_day', 3),
            start_hour,
            end_hour
        )

        bot.reply_to(message, f"✅ Updated! Affirmations will be sent between {start_hour}:00 - {end_hour}:00")
    except ValueError:
        bot.reply_to(message, "Please provide valid hours. Usage: /set_hours 9 21")


@bot.message_handler(commands=['pause'])
def pause_affirmations(message):
    chat_id = str(message.chat.id)
    users = load_users()

    if chat_id in users:
        users[chat_id]['active'] = False
        save_users(users)

        # Remove scheduled jobs
        for job in scheduler.get_jobs():
            if job.id.startswith(f'user_{chat_id}_'):
                scheduler.remove_job(job.id)

        bot.reply_to(message, "⏸️ Paused! You won't receive automatic affirmations. Use /resume to start again.")
    else:
        bot.reply_to(message, "Please use /start first to register!")


@bot.message_handler(commands=['resume'])
def resume_affirmations(message):
    chat_id = str(message.chat.id)
    users = load_users()

    if chat_id in users:
        users[chat_id]['active'] = True
        save_users(users)

        # Reschedule affirmations
        schedule_user_affirmations(
            message.chat.id,
            users[chat_id].get('messages_per_day', 3),
            users[chat_id].get('start_hour', 8),
            users[chat_id].get('end_hour', 22)
        )

        bot.reply_to(message, "▶️ Resumed! You'll receive affirmations again. Check /schedule to see times.")
    else:
        bot.reply_to(message, "Please use /start first to register!")


@bot.message_handler(commands=['stats'])
def show_stats(message):
    users = load_users()
    active_users = sum(1 for u in users.values() if u.get('active', True))
    total_users = len(users)

    stats_text = f"""
📊 Bot Statistics:

👥 Total users: {total_users}
✅ Active users: {active_users}
⏸️ Paused users: {total_users - active_users}
🤖 Running since: Bot startup

Keep spreading positivity! ✨
    """
    bot.reply_to(message, stats_text)


@bot.message_handler(func=lambda message: True)
def echo_all(message):
    """Respond to any text message"""
    text = message.text.lower()
    if 'affirmation' in text or 'inspire' in text or 'motivate' in text:
        affirmation = get_affirmations()
        bot.reply_to(message, f"✨ {affirmation}")
    else:
        bot.reply_to(message, "Send /affirmation for an inspiring message! ✨\nOr use /help to see all commands.")


@app.route('/')
def home():
    users = load_users()
    active_users = sum(1 for u in users.values() if u.get('active', True))
    return f"""
    <h1>Telegram Affirmations Bot 🤖</h1>
    <p>Bot is running!</p>
    <p>Total Users: {len(users)}</p>
    <p>Active Users: {active_users}</p>
    <p>Search for your bot on Telegram to get started!</p>
    """


@app.route('/health')
def health():
    """Health check endpoint for deployment platforms"""
    return {"status": "healthy", "bot": "running"}, 200


if __name__ == '__main__':
    print("🤖 Starting Affirmations Bot...")

    # Initialize scheduler
    scheduler.start()

    # Load existing users and schedule their affirmations
    users = load_users()
    for chat_id, user_data in users.items():
        if user_data.get('active', True):
            schedule_user_affirmations(
                int(chat_id),
                user_data.get('messages_per_day', 3),
                user_data.get('start_hour', 8),
                user_data.get('end_hour', 22)
            )

    print(f"✅ Loaded {len(users)} users")

    # Reschedule all users daily at midnight
    scheduler.add_job(
        reschedule_all_users,
        'cron',
        hour=0,
        minute=1,
        id='daily_reschedule'
    )

    # Start the bot in a separate thread
    import threading

    bot_thread = threading.Thread(target=lambda: bot.infinity_polling())
    bot_thread.daemon = True
    bot_thread.start()

    print("✨ Bot is running! Users can now /start to subscribe.")

    # Run Flask app
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, use_reloader=False, host='0.0.0.0', port=port)