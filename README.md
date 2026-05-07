# Apple Price Monitor Bot 🍎📉

Real-time price tracking for iPhone 16, iPhone 17, and MacBook models on Amazon India & Flipkart.
Sends Telegram alerts when prices drop.

## Features
- Tracks all iPhone 16 models (base, Plus, Pro, Pro Max)
- Tracks all iPhone 17 models (base, Air, Pro, Pro Max)
- Tracks MacBook Air & MacBook Pro models
- Checks prices every 5 minutes
- Compares Amazon vs Flipkart prices
- Sends Telegram alerts with color-coded messages
- 🟢 Price drop from last check
- 🔴 NEW ALL-TIME LOW
- 🏆 Shows cheapest option across sites
- Stores price history for trend tracking

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Create Telegram Bot
1. Open Telegram, search for @BotFather
2. Send `/newbot` and follow instructions
3. Copy the bot token
4. Start a chat with your bot and send any message
5. Get your chat ID from: https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates

### 3. Configure
Copy `.env.example` to `.env` and fill in your details:
```bash
cp .env.example .env
```

### 4. Run
```bash
python monitor.py
```

## Deployment (Oracle Cloud Free Tier)
1. Create free Oracle Cloud account
2. Launch an Always Free ARM instance (Ampere A1)
3. SSH in, clone this repo
4. Install Python 3.11+
5. Run with: `nohup python monitor.py &` or use systemd service (included)

## Deployment (Railway.app)
1. Push to GitHub
2. Connect repo to Railway
3. Set environment variables in Railway dashboard
4. Deploy — it runs automatically

## Deployment (GitHub Actions)
Use the included `.github/workflows/price-monitor.yml` — runs every 5 minutes for free.
