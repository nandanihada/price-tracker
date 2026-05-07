"""
Single price check - used by GitHub Actions (runs once per trigger).
Unlike monitor.py which loops forever, this runs one check and exits.
Uses browser scraper with requests fallback.
"""

import os
import sys
import time
import logging
from datetime import datetime

from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)


def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        logger.error("Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID")
        sys.exit(1)

    from config import PRODUCTS
    from price_store import PriceStore
    from notifier import TelegramNotifier

    # Try browser scraper first
    try:
        from browser_scraper import get_price_browser, close_browser
        use_browser = True
        logger.info("Using Playwright browser scraper")
    except Exception as e:
        logger.warning(f"Browser scraper not available: {e}")
        use_browser = False

    from scraper import get_price as get_price_requests

    notifier = TelegramNotifier(token, chat_id)
    store = PriceStore()

    alerts_sent = 0
    successful = 0

    for product_name, product_config in PRODUCTS.items():
        try:
            logger.info(f"Checking: {product_name}")

            # Try browser first, fallback to requests
            price_data = None
            if use_browser:
                try:
                    price_data = get_price_browser(product_name, product_config)
                    if not price_data["amazon_price"] and not price_data["flipkart_price"]:
                        price_data = None
                except Exception:
                    price_data = None

            if not price_data:
                price_data = get_price_requests(product_name, product_config)

            amazon_price = price_data["amazon_price"]
            flipkart_price = price_data["flipkart_price"]

            if not amazon_price and not flipkart_price:
                logger.warning(f"No price found for {product_name}")
                continue

            successful += 1

            change_info = store.update_price(
                product_name,
                amazon_price,
                flipkart_price,
                category=product_config.get("category", ""),
            )

            target_price = product_config.get("target_price", 0)
            best_current = change_info["best_current"]

            should_alert = (
                change_info["price_dropped"]
                or (best_current and best_current <= target_price)
                or (change_info["is_all_time_low"] and change_info["best_previous"] is not None)
            )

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

            time.sleep(3)

        except Exception as e:
            logger.error(f"Error with {product_name}: {e}")

    # Clean up browser
    if use_browser:
        try:
            close_browser()
        except Exception:
            pass

    logger.info(f"Check complete. Successful: {successful}, Alerts: {alerts_sent}")

    # Send summary
    timestamp = datetime.now().strftime("%d %b %Y, %I:%M %p IST")
    all_prices = store.get_all_current_prices()
    if all_prices and successful > 0:
        summary = notifier.format_summary(all_prices, timestamp)
        notifier.send_message(summary)


if __name__ == "__main__":
    main()
