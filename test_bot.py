"""
Quick test script - verifies Telegram + scraping works.
Run: python test_bot.py
"""

import os
import sys

from dotenv import load_dotenv

load_dotenv()


def test_telegram():
    """Test Telegram bot connection."""
    from notifier import TelegramNotifier

    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not token or token == "your_bot_token_here":
        print("❌ TELEGRAM_BOT_TOKEN not set in .env file!")
        return False

    if not chat_id or chat_id == "your_chat_id_here":
        print("❌ TELEGRAM_CHAT_ID not set in .env file!")
        return False

    notifier = TelegramNotifier(token, chat_id)
    success = notifier.send_message(
        "✅ <b>Test Message</b>\n\n"
        "Your Apple Price Monitor bot is configured correctly!\n"
        "You'll receive price alerts here."
    )

    if success:
        print("✅ Telegram bot is working! Check your Telegram.")
        return True
    else:
        print("❌ Failed to send Telegram message. Check your token and chat ID.")
        return False


def test_browser_scraping():
    """Test Playwright browser scraping."""
    print("\n" + "=" * 50)
    print("  Testing Playwright Browser Scraping")
    print("=" * 50)

    try:
        from browser_scraper import scrape_amazon_search_browser, scrape_flipkart_search_browser, close_browser

        # Test Amazon
        print("\n🔍 Testing Amazon (headless browser)...")
        result = scrape_amazon_search_browser("iPhone 16 Pro 128GB")
        if result:
            print(f"   ✅ Amazon: ₹{result['price']:,}")
            print(f"      {result['title'][:60]}")
        else:
            print("   ⚠️  Amazon: No results (may need cloud IP)")

        # Test Flipkart
        print("\n🔍 Testing Flipkart (headless browser)...")
        result = scrape_flipkart_search_browser("iPhone 16 Pro 128GB")
        if result:
            print(f"   ✅ Flipkart: ₹{result['price']:,}")
            print(f"      {result['title'][:60]}")
        else:
            print("   ⚠️  Flipkart: No results (may need cloud IP)")

        close_browser()

    except Exception as e:
        print(f"   ❌ Browser error: {e}")
        print("   Run: playwright install chromium")


def test_requests_scraping():
    """Test requests-based scraping (fallback)."""
    print("\n" + "=" * 50)
    print("  Testing Requests-based Scraping (fallback)")
    print("=" * 50)

    from scraper import scrape_amazon_search, scrape_flipkart_search

    print("\n🔍 Testing Amazon (requests)...")
    result = scrape_amazon_search("iPhone 16 Pro 128GB")
    if result:
        print(f"   ✅ Amazon: ₹{result['price']:,}")
    else:
        print("   ⚠️  Amazon: Blocked (normal for local IP)")

    print("\n🔍 Testing Flipkart (requests)...")
    result = scrape_flipkart_search("iPhone 16 Pro 128GB")
    if result:
        print(f"   ✅ Flipkart: ₹{result['price']:,}")
    else:
        print("   ⚠️  Flipkart: Blocked (normal for local IP)")


if __name__ == "__main__":
    print("=" * 50)
    print("  Apple Price Monitor - Test Suite")
    print("=" * 50)
    print()

    # Test 1: Telegram
    telegram_ok = test_telegram()

    if not telegram_ok:
        print("\n⚠️  Fix Telegram first, then re-run.")
        sys.exit(1)

    # Test 2: Browser scraping
    test_browser_scraping()

    # Test 3: Requests fallback
    test_requests_scraping()

    print("\n" + "=" * 50)
    print("  SUMMARY")
    print("=" * 50)
    print()
    print("  ✅ Telegram: Working")
    print("  ℹ️  Scraping: May fail locally but works better on cloud")
    print()
    print("  Next steps:")
    print("  1. Push to GitHub: git init && git add . && git commit -m 'init' && git push")
    print("  2. Deploy to Oracle Cloud (see DEPLOY_GUIDE.md)")
    print("  3. Prices will be tracked 24/7!")
    print("=" * 50)
