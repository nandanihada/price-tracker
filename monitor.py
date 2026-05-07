"""
Main price monitoring script.
Runs continuously, checking prices every 5 minutes and sending Telegram alerts.

Uses Playwright (headless browser) as primary scraper for reliability.
Falls back to requests-based scraping if browser fails.
"""

import os
import sys
import time
import logging
from datetime import datetime

from dotenv import load_dotenv

from config import PRODUCTS
from browser_scraper import get_price_browser, close_browser
from scraper import get_price as get_price_requests
from price_store import PriceStore
from notifier import TelegramNotifier

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("monitor.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)


def validate_config():
    """Validate required environment variables."""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not token or token == "your_bot_token_here":
        logger.error("TELEGRAM_BOT_TOKEN not configured! Set it in .env file.")
        sys.exit(1)
    if not chat_id or chat_id == "your_chat_id_here":
        logger.error("TELEGRAM_CHAT_ID not configured! Set it in .env file.")
        sys.exit(1)

    return token, chat_id


def get_price_with_fallback(product_name: str, product_config: dict) -> dict:
    """
    Try browser scraper first, fall back to requests-based scraper.
    """
    # Primary: Playwright browser
    try:
        result = get_price_browser(product_name, product_config)
        if result["amazon_price"] or result["flipkart_price"]:
            return result
    except Exception as e:
        logger.warning(f"Browser scraper failed for {product_name}: {e}")

    # Fallback: requests-based
    logger.info(f"Falling back to requests scraper for {product_name}")
    return get_price_requests(product_name, product_config)


def run_price_check(notifier: TelegramNotifier, store: PriceStore, check_count: int):
    """Run a single price check cycle for all products."""
    logger.info(f"=== Starting price check #{check_count} ===")

    alerts_sent = 0
    errors = 0
    successful = 0

    for product_name, product_config in PRODUCTS.items():
        try:
            logger.info(f"Checking: {product_name}")

            # Get current prices
            price_data = get_price_with_fallback(product_name, product_config)
            amazon_price = price_data["amazon_price"]
            flipkart_price = price_data["flipkart_price"]

            # Skip if we couldn't get any price
            if not amazon_price and not flipkart_price:
                logger.warning(f"Could not get any price for {product_name}")
                errors += 1
                continue

            successful += 1

            # Update store and check for changes
            change_info = store.update_price(
                product_name,
                amazon_price,
                flipkart_price,
                category=product_config.get("category", ""),
            )

            # Send alert if price dropped or hit target
            target_price = product_config.get("target_price", 0)
            best_current = change_info["best_current"]

            should_alert = False

            # Alert on price drop
            if change_info["price_dropped"]:
                should_alert = True
                logger.info(
                    f"💰 PRICE DROP: {product_name} "
                    f"₹{change_info['best_previous']:,} → ₹{best_current:,}"
                )

            # Alert on target price hit
            if best_current and best_current <= target_price:
                should_alert = True
                logger.info(f"🎯 TARGET HIT: {product_name} at ₹{best_current:,}")

            # Alert on all-time low
            if change_info["is_all_time_low"] and change_info["best_previous"] is not None:
                should_alert = True
                logger.info(f"🔴 ALL-TIME LOW: {product_name} at ₹{best_current:,}")

            if should_alert:
                msg = notifier.format_price_alert(
                    product_name=product_name,
                    amazon_price=amazon_price,
                    flipkart_price=flipkart_price,
                    prev_amazon=change_info["prev_amazon"],
                    prev_flipkart=change_info["prev_flipkart"],
                    target_price=target_price,
                    amazon_link=price_data.get("amazon_link"),
                    flipkart_link=price_data.get("flipkart_link"),
                    is_all_time_low=change_info["is_all_time_low"],
                )
                notifier.send_message(msg)
                alerts_sent += 1

            # Small delay between products to avoid rate limiting
            time.sleep(random.uniform(3, 6))

        except Exception as e:
            logger.error(f"Error processing {product_name}: {e}")
            errors += 1

    # Send periodic summary every 12 checks (roughly every hour)
    if check_count % 12 == 0:
        timestamp = datetime.now().strftime("%d %b %Y, %I:%M %p IST")
        all_prices = store.get_all_current_prices()
        if all_prices:
            summary = notifier.format_summary(all_prices, timestamp)
            notifier.send_message(summary)

    logger.info(
        f"=== Check #{check_count} complete. "
        f"Success: {successful}, Alerts: {alerts_sent}, Errors: {errors} ==="
    )


# Need random for delay
import random


def main():
    """Main entry point - runs the monitoring loop."""
    logger.info("🚀 Apple Price Monitor starting...")

    # Validate configuration
    token, chat_id = validate_config()

    # Initialize components
    notifier = TelegramNotifier(token, chat_id)
    store = PriceStore()

    # Send startup message
    notifier.send_startup_message()
    logger.info("✅ Startup message sent to Telegram")

    # Get check interval
    interval_minutes = int(os.getenv("CHECK_INTERVAL_MINUTES", "5"))
    interval_seconds = interval_minutes * 60

    logger.info(f"⏰ Check interval: {interval_minutes} minutes")
    logger.info(f"📦 Tracking {len(PRODUCTS)} products")
    logger.info(f"🌐 Using Playwright headless browser for scraping")

    # Main loop
    check_count = 0
    try:
        while True:
            check_count += 1
            try:
                run_price_check(notifier, store, check_count)
            except Exception as e:
                logger.error(f"Unexpected error in check cycle: {e}")
                try:
                    notifier.send_error_alert(str(e))
                except Exception:
                    pass

            logger.info(f"💤 Sleeping {interval_minutes} minutes until next check...")
            time.sleep(interval_seconds)
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    finally:
        close_browser()
        logger.info("Browser closed. Goodbye!")


if __name__ == "__main__":
    main()
