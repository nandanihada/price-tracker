# 🚀 Deployment Guide - Oracle Cloud Free Tier (100% FREE Forever)

## Why Oracle Cloud?
- **Always Free** - not a trial, genuinely free forever
- **ARM VM** with 4 CPU cores + 24GB RAM (way more than we need)
- **Cloud IP** - less likely to be blocked by Amazon/Flipkart
- **24/7 uptime** - runs even when your PC is off
- No credit card charges (they ask for card but never charge for free tier)

---

## Step-by-Step Setup

### Step 1: Create Oracle Cloud Account (5 minutes)

1. Go to: https://www.oracle.com/cloud/free/
2. Click **"Start for free"**
3. Fill in your details:
   - Use your real name and email
   - Select **India** as home region (Mumbai or Hyderabad)
   - Enter credit/debit card (for verification only - you will NOT be charged)
4. Wait for account activation email (usually instant)

### Step 2: Create a Free VM Instance (5 minutes)

1. Log into Oracle Cloud Console: https://cloud.oracle.com
2. Click **"Create a VM instance"** (on the dashboard)
3. Configure:
   - **Name:** `price-monitor`
   - **Image:** Ubuntu 22.04 (default)
   - **Shape:** Click "Change Shape" → **Ampere** → **VM.Standard.A1.Flex**
     - Set OCPUs: **1** (free allows up to 4)
     - Set Memory: **6 GB** (free allows up to 24)
   - **Networking:** Keep defaults (public subnet, assign public IP)
   - **SSH Key:** Click "Generate a key pair" → **Download both keys**
     - Save the private key file (e.g., `ssh-key-oracle.key`)
4. Click **"Create"**
5. Wait 1-2 minutes for it to start
6. Copy the **Public IP Address** shown on the instance page

### Step 3: Connect to Your VM (2 minutes)

Open your terminal (PowerShell on Windows):

```powershell
# Fix key permissions (Windows)
icacls ssh-key-oracle.key /inheritance:r /grant:r "$($env:USERNAME):(R)"

# Connect via SSH
ssh -i ssh-key-oracle.key ubuntu@YOUR_PUBLIC_IP
```

Replace `YOUR_PUBLIC_IP` with the IP from Step 2.

### Step 4: Upload and Run Setup (10 minutes)

**Option A: Clone from GitHub (recommended)**
```bash
# On the Oracle VM:
git clone https://github.com/YOUR_USERNAME/price-monitor.git
cd price-monitor
chmod +x setup_oracle.sh
./setup_oracle.sh
```

**Option B: Upload files directly**
```powershell
# From your local machine (PowerShell):
scp -i ssh-key-oracle.key -r ./price-monitor ubuntu@YOUR_PUBLIC_IP:~/
```
Then on the VM:
```bash
cd ~/price-monitor
chmod +x setup_oracle.sh
./setup_oracle.sh
```

The setup script will:
- Install Python 3.11
- Install Playwright + Chromium browser
- Install all dependencies
- Ask for your Telegram bot token and chat ID
- Test the connection
- Start the monitor as a background service

### Step 5: Verify It's Running

```bash
# Check service status
sudo systemctl status apple-monitor

# Watch live logs
sudo journalctl -u apple-monitor -f

# You should see:
# "🚀 Apple Price Monitor starting..."
# "✅ Startup message sent to Telegram"
# "Checking: iPhone 16 128GB"
# etc.
```

Check your Telegram - you should get the startup message!

---

## Managing Your Bot

| Action | Command |
|--------|---------|
| Check status | `sudo systemctl status apple-monitor` |
| View logs (live) | `sudo journalctl -u apple-monitor -f` |
| View last 50 log lines | `sudo journalctl -u apple-monitor -n 50` |
| Restart bot | `sudo systemctl restart apple-monitor` |
| Stop bot | `sudo systemctl stop apple-monitor` |
| Start bot | `sudo systemctl start apple-monitor` |
| Update code | `git pull && sudo systemctl restart apple-monitor` |

---

## Updating Product URLs

When the sale goes live, update `config.py` with actual product page URLs:

```bash
# SSH into your VM
ssh -i ssh-key-oracle.key ubuntu@YOUR_PUBLIC_IP

# Edit config
cd ~/price-monitor
nano config.py

# After editing, restart
sudo systemctl restart apple-monitor
```

---

## Troubleshooting

**"Cannot create VM - Out of capacity"**
- Oracle Free Tier VMs are popular. Try:
  - Different availability domain (AD-1, AD-2, AD-3)
  - Try again in a few hours
  - Try a different region (Hyderabad vs Mumbai)

**"Bot not sending messages"**
- Check logs: `sudo journalctl -u apple-monitor -n 20`
- Verify .env: `cat ~/price-monitor/.env`
- Test manually: `cd ~/price-monitor && source venv/bin/activate && python test_bot.py`

**"Prices not being found"**
- This is normal initially - Amazon/Flipkart may block some requests
- The bot retries every 5 minutes
- Cloud IPs are less blocked than home IPs
- During sales, pages are more accessible (they want traffic!)

---

## Cost: ₹0

Everything used here is genuinely free:
- Oracle Cloud Always Free VM: ₹0/month
- Telegram Bot API: ₹0
- Python + Playwright: ₹0 (open source)
- Total: **₹0 forever**

Oracle's free tier is not a trial. It doesn't expire. Your bot will run 24/7 indefinitely.
