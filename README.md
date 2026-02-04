# ✨ Telegram Affirmations Bot

A free, open-source Telegram bot that sends random affirmations and motivational messages throughout the day.

## 🌟 Features

- 📱 **Multi-user support** - Anyone can use the bot
- 🎲 **Random scheduling** - Affirmations sent at random times
- ⚙️ **Customizable** - Users can set preferences
- 💬 **Interactive** - Respond to commands and messages
- 🆓 **Completely free** - No limits, no subscriptions

## 🚀 Quick Start

### For Users
1. Find the bot on Telegram: [@YOUR_BOT_USERNAME](https://t.me/YOUR_BOT_USERNAME)
2. Send `/start` to subscribe
3. Receive daily affirmations automatically!

### For Developers

#### Local Setup
```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/affirmations-bot.git
cd affirmations-bot

# Install dependencies
pip install -r requirements_telegram.txt

# Create .env file
echo "TELEGRAM_BOT_TOKEN=your_token_here" > .env

# Run the bot
python telegram_app_multiuser.py
```

#### Deploy to Render (Free 24/7 hosting)
1. Fork this repo
2. Sign up at [Render.com](https://render.com)
3. Create a new Web Service from your GitHub repo
4. Add environment variable: `TELEGRAM_BOT_TOKEN`
5. Deploy!

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for detailed instructions.

## 📝 Commands

- `/start` - Subscribe to daily affirmations
- `/affirmation` - Get an instant affirmation
- `/schedule` - See today's schedule
- `/settings` - View/change your preferences
- `/pause` - Pause daily affirmations
- `/resume` - Resume daily affirmations
- `/help` - Show all commands

## ⚙️ Customization

Users can customize:
- Number of messages per day (1-10)
- Time window (e.g., 8 AM - 10 PM)
- Pause/resume subscription

## 🛠️ Tech Stack

- Python 3.11
- Flask (web server)
- pyTelegramBotAPI (Telegram integration)
- APScheduler (scheduling)

## 📂 Project Structure

```
affirmations-bot/
├── telegram_app_multiuser.py  # Main bot application
├── affirmations.py            # Affirmations data/logic
├── requirements_telegram.txt   # Python dependencies
├── render.yaml                # Render deployment config
├── users.json                 # User preferences (auto-created)
└── .env                       # Environment variables (create this)
```

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Add more affirmations
- Improve the bot's features
- Fix bugs
- Improve documentation

## 📄 License

MIT License - feel free to use this project however you'd like!

## 🙏 Credits

Built with ❤️ to spread positivity and motivation.

## 📞 Support

Having issues? Open an [issue](https://github.com/YOUR_USERNAME/affirmations-bot/issues) on GitHub.

---

**Spread the positivity!** ✨ Share this bot with your friends and help make the world a more positive place.