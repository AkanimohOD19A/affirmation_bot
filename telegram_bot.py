from flask import Flask
from affirmations import get_affirmations
import os
from dotenv import load_dotenv
import telebot
from apscheduler.schedulers.background import BackgroundScheduler
import random
from datetime import datetime

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Telegram Bot Token (get from @BotFather on Telegram)
BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')
CHAT_ID = os.environ.get('TELEGRAM_CHAT_ID')  # Your personal chat ID

# Initialize Telegram bot
bot = telebot.TeleBot(BOT_TOKEN)


def send_affirmation():
    """Send a random affirmation via Telegram"""
    try:
        affirmation = get_affirmations()
        message = f"✨ {affirmation}"

        bot.send_message(CHAT_ID, message)
        print(f"Affirmation sent at {datetime.now()}")
    except Exception as e:
        print(f"Error sending message: {e}")


def schedule_random_affirmations():
    """Schedule affirmations at random times during the day"""
    # Define time windows (8 AM to 10 PM)
    start_hour = 8
    end_hour = 22

    # Number of affirmations per day
    messages_per_day = 3

    # Clear existing jobs first
    scheduler.remove_all_jobs()

    # Generate random times
    scheduled_times = []
    for _ in range(messages_per_day):
        random_hour = random.randint(start_hour, end_hour - 1)
        random_minute = random.randint(0, 59)

        scheduler.add_job(
            send_affirmation,
            'cron',
            hour=random_hour,
            minute=random_minute,
            id=f'affirmation_{random_hour}_{random_minute}',
            replace_existing=True
        )
        scheduled_times.append(f"{random_hour:02d}:{random_minute:02d}")

    print(f"Scheduled affirmations for: {', '.join(scheduled_times)}")


# Bot command handlers
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    welcome_text = """
Welcome to the Affirmations Bot! ✨

Commands:
/affirmation - Get an instant affirmation
/schedule - See today's schedule
/help - Show this message

You'll also receive random affirmations throughout the day!
    """
    bot.reply_to(message, welcome_text)


@bot.message_handler(commands=['affirmation'])
def send_instant_affirmation(message):
    affirmation = get_affirmations()
    bot.reply_to(message, f"✨ {affirmation}")


@bot.message_handler(commands=['schedule'])
def show_schedule(message):
    jobs = scheduler.get_jobs()
    if jobs:
        schedule_info = "Today's affirmations are scheduled for:\n"
        for job in jobs:
            if 'affirmation' in job.id:
                trigger = job.trigger
                schedule_info += f"• {trigger.fields[4]} (hour {trigger.fields[5]})\n"
        bot.reply_to(message, schedule_info)
    else:
        bot.reply_to(message, "No affirmations scheduled yet.")


@bot.message_handler(func=lambda message: True)
def echo_all(message):
    """Respond to any text message"""
    if 'affirmation' in message.text.lower() or 'inspire' in message.text.lower():
        affirmation = get_affirmations()
        bot.reply_to(message, f"✨ {affirmation}")
    else:
        bot.reply_to(message, "Send /affirmation for an inspiring message! ✨")


@app.route('/')
def home():
    return "Telegram Affirmations Bot is running! 🤖"


@app.route('/send-now')
def send_now():
    """Manual endpoint to send affirmation"""
    send_affirmation()
    return "Affirmation sent!"


if __name__ == '__main__':
    # Initialize scheduler
    scheduler = BackgroundScheduler()
    scheduler.start()

    # Schedule random affirmations for the day
    schedule_random_affirmations()

    # Reschedule every day at midnight
    scheduler.add_job(
        schedule_random_affirmations,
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

    # Run Flask app
    print("Bot is running! Check Telegram for messages.")
    app.run(debug=False, use_reloader=False, host='0.0.0.0', port=5000)