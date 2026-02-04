"""
Quick script to help you find your Telegram Chat ID
Run this after creating your bot and sending it a message
"""

import requests
import sys
from dotenv import load_dotenv
from flask import Flask
import os

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Telegram Bot Token (get from @BotFather on Telegram)
bot_token = os.environ.get('TELEGRAM_BOT_TOKEN')

def get_chat_id(bot_token):
    """Fetch and display your Telegram Chat ID"""
    url = f"https://api.telegram.org/bot{bot_token}/getUpdates"

    try:
        response = requests.get(url)
        data = response.json()

        if not data.get('ok'):
            print("❌ Error: Invalid bot token or no messages found")
            return

        results = data.get('result', [])

        if not results:
            print("❌ No messages found!")
            print("\n💡 Make sure you:")
            print("   1. Started a chat with your bot on Telegram")
            print("   2. Sent at least one message to your bot")
            print("\nThen run this script again.")
            return

        print("\n✅ Found your chat information!\n")

        # Get unique chat IDs
        chat_ids = set()
        for result in results:
            if 'message' in result:
                chat = result['message'].get('chat', {})
                chat_id = chat.get('id')
                first_name = chat.get('first_name', 'Unknown')
                username = chat.get('username', 'No username')

                if chat_id:
                    chat_ids.add((chat_id, first_name, username))

        print("=" * 50)
        for chat_id, name, username in chat_ids:
            print(f"📱 Name: {name}")
            print(f"👤 Username: @{username}")
            print(f"🆔 Chat ID: {chat_id}")
            print("-" * 50)

        print("\n💾 Add this to your .env file:")
        # Use the first chat ID found
        first_chat_id = list(chat_ids)[0][0]
        print(f"TELEGRAM_CHAT_ID={first_chat_id}")
        print("\n")

    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    print("=" * 50)
    print("  📱 Telegram Chat ID Finder")
    print("=" * 50)

    if len(sys.argv) > 1:
        bot_token = sys.argv[1]
    else:
        print("\n🤖 Enter your bot token from @BotFather:")
        print("   (It looks like: 1234567890:ABCdefGHIjklMNOpqrsTUVwxyz)")
        bot_token = input("\nBot Token: ").strip()

    if not bot_token:
        print("❌ Bot token is required!")
        sys.exit(1)

    get_chat_id(bot_token)