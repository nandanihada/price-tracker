#!/bin/bash
# ============================================================
# Oracle Cloud Free Tier - Apple Price Monitor Setup
# ============================================================
# This script sets up everything on a fresh Oracle Cloud VM.
# Run after SSH-ing into your instance.
#
# Prerequisites: Oracle Cloud Always Free ARM instance (Ampere A1)
# OS: Ubuntu 22.04 (default for Oracle Cloud)
# ============================================================

set -e

echo "🚀 Setting up Apple Price Monitor on Oracle Cloud..."
echo ""

# ---- Step 1: System Update ----
echo "📦 Step 1: Updating system packages..."
sudo apt update && sudo apt upgrade -y

# ---- Step 2: Install Python ----
echo "🐍 Step 2: Installing Python 3.11..."
sudo apt install -y python3.11 python3.11-venv python3-pip git

# ---- Step 3: Install Playwright dependencies ----
echo "🌐 Step 3: Installing browser dependencies for Playwright..."
sudo apt install -y \
    libnss3 \
    libnspr4 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libcups2 \
    libdrm2 \
    libxkbcommon0 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxrandr2 \
    libgbm1 \
    libpango-1.0-0 \
    libcairo2 \
    libasound2 \
    libatspi2.0-0 \
    libwayland-client0 \
    fonts-noto-color-emoji \
    fonts-freefont-ttf

# ---- Step 4: Setup project ----
echo "📂 Step 4: Setting up project..."

# If you cloned from git:
# git clone https://github.com/YOUR_USERNAME/price-monitor.git
# cd price-monitor

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Install Playwright browsers (Chromium only - smaller download)
playwright install chromium

echo "✅ Playwright browser installed"

# ---- Step 5: Configure .env ----
echo ""
echo "🔑 Step 5: Configuring Telegram bot..."
echo ""

if [ ! -f .env ]; then
    echo "Please enter your Telegram Bot Token:"
    read -r BOT_TOKEN
    echo "Please enter your Telegram Chat ID:"
    read -r CHAT_ID

    cat > .env << EOF
TELEGRAM_BOT_TOKEN=$BOT_TOKEN
TELEGRAM_CHAT_ID=$CHAT_ID
TARGET_PRICE_IPHONE_16_PRO=60000
TARGET_PRICE_IPHONE_17=80000
TARGET_PRICE_MACBOOK=90000
CHECK_INTERVAL_MINUTES=5
EOF
    echo "✅ .env file created"
else
    echo "✅ .env file already exists, skipping..."
fi

# ---- Step 6: Test the bot ----
echo ""
echo "🧪 Step 6: Testing bot..."
python test_bot.py

# ---- Step 7: Install as systemd service ----
echo ""
echo "⚙️  Step 7: Installing as system service..."

# Update service file with correct paths
WORK_DIR=$(pwd)
PYTHON_PATH="$WORK_DIR/venv/bin/python"

sudo tee /etc/systemd/system/apple-monitor.service > /dev/null << EOF
[Unit]
Description=Apple Price Monitor Bot
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$WORK_DIR
ExecStart=$PYTHON_PATH $WORK_DIR/monitor.py
Restart=always
RestartSec=30
Environment=PYTHONUNBUFFERED=1
Environment=DISPLAY=:99

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable apple-monitor
sudo systemctl start apple-monitor

echo ""
echo "============================================================"
echo "  ✅ SETUP COMPLETE! Monitor is running 24/7"
echo "============================================================"
echo ""
echo "  📱 You'll get Telegram alerts when prices drop!"
echo ""
echo "  Useful commands:"
echo "    Check status:   sudo systemctl status apple-monitor"
echo "    View live logs:  sudo journalctl -u apple-monitor -f"
echo "    Restart:         sudo systemctl restart apple-monitor"
echo "    Stop:            sudo systemctl stop apple-monitor"
echo ""
echo "  The bot will:"
echo "    ✓ Check prices every 5 minutes"
echo "    ✓ Alert you on price drops"
echo "    ✓ Alert when price hits ₹60,000 target"
echo "    ✓ Send hourly summary"
echo "    ✓ Auto-restart if it crashes"
echo "    ✓ Start automatically on server reboot"
echo ""
echo "============================================================"
