"""
Single price check - used by GitHub Actions.
Runs once and exits. Uses multiple scraping strategies for reliability.

Strategy order:
1. Playwright browser (best for direct Amazon/Flipkart)
2. Requests-based scraping (lighter fallback)
3. Price aggregator sites (Google Shopping, Smartprix, 91mobiles)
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


def get_price_multi_strategy(product_name: str, product_config: dict) -> dict:
    """Try multiple strategies to get the price."""
    
    result = {
        "product": product_name,
        "amazon_price": None,
        "flipkart_price": None,
        "amazon_link": None,
        "flipkart_link": None,
    }

    # Strategy 1: Playwright browser
    try:
        from browser_scraper import get_price_browser
        browser_result = get_price_browser(product_name, product_config)
        if browser_result.get("amazon_price") or browser_result.get("flipkart_price"):
            logger.info(f"  ✓ Browser scraper worked for {product_name}")
            return browser_result
    except Exception as e:
        logger.debug(f"  Browser failed: {e}")

    # Strategy 2: Requests-based scraping
    try:
        from scraper import get_price as get_price_requests
        req_result = get_price_requests(product_name, product_config)
        if req_result.get("amazon_price") or req_result.get("flipkart_price"):
            logger.info(f"  ✓ Requests scraper worked for {product_name}")
            return req_result
    except Exception as e:
        logger.debug(f"  Requests failed: {e}")

    # Strategy 3: Price aggregator sites (most reliable fallback)
    try:
        from price_api import get_price_from_aggregators
        agg_result = get_price_from_aggregators(product_name)
        if agg_result.get("amazon_price") or agg_result.get("flipkart_price"):
            logger.info(f"  ✓ Aggregator sites worked for {product_name}")
            return agg_result
    except Exception as e:
        logger.debug(f"  Aggregators failed: {e}")

    logger.warning(f"  ✗ All strategies failed for {product_name}")
    return result


def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        logger.error("Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID")
        sys.exit(1)

    from config import PRODUCTS
    from price_store import PriceStore
    from notifier import TelegramNotifier

    notifier = TelegramNotifier(token, chat_id)
    store = PriceStore()

    alerts_sent = 0
    successful = 0
    total = len(PRODUCTS)

    logger.info(f"Starting price check for {total} products...")

    for product_name, product_config in PRODUCTS.items():
        try:
            logger.info(f"Checking: {product_name}")

            price_data = get_price_multi_strategy(product_name, product_config)
            amazon_price = price_data["amazon_price"]
            flipkart_price = price_data["flipkart_price"]

            if not amazon_price and not flipkart_price:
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

    # Close browser if it was used
    try:
        from browser_scraper import close_browser
        close_browser()
    except Exception:
        pass

    logger.info(f"Done. Found prices for {successful}/{total} products. Alerts: {alerts_sent}")

    # Send summary if we got any prices
    if successful > 0:
        timestamp = datetime.now().strftime("%d %b %Y, %I:%M %p IST")
        all_prices = store.get_all_current_prices()
        if all_prices:
            summary = notifier.format_summary(all_prices, timestamp)
            notifier.send_message(summary)
    else:
        notifier.send_message(
            "⚠️ <b>Price Check Report</b>\n\n"
            f"Could not fetch prices for any of the {total} products.\n"
            "All scrapers were blocked. Will retry in 5 minutes.\n\n"
            "This is common during non-sale periods. "
            "During sales, sites are less aggressive with blocking."
        )


if __name__ == "__main__":
    main()
