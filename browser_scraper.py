"""
Playwright-based browser scraper - renders JavaScript like a real browser.
Much more reliable than requests-based scraping for Amazon/Flipkart.

This uses a headless Chromium browser that looks identical to a real user.
Completely free - no API keys needed.
"""

import re
import time
import random
import logging
from typing import Optional

from playwright.sync_api import sync_playwright, Browser, Page, TimeoutError as PlaywrightTimeout

logger = logging.getLogger(__name__)

# Browser instance (reused across calls)
_browser: Optional[Browser] = None
_playwright = None


def get_browser() -> Browser:
    """Get or create a shared browser instance."""
    global _browser, _playwright
    if _browser is None or not _browser.is_connected():
        _playwright = sync_playwright().start()
        _browser = _playwright.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
                "--disable-gpu",
            ],
        )
        logger.info("Browser launched successfully")
    return _browser


def close_browser():
    """Close the browser instance."""
    global _browser, _playwright
    if _browser:
        _browser.close()
        _browser = None
    if _playwright:
        _playwright.stop()
        _playwright = None


def new_page() -> Page:
    """Create a new browser page with anti-detection settings."""
    browser = get_browser()
    context = browser.new_context(
        viewport={"width": 1366, "height": 768},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        locale="en-IN",
        timezone_id="Asia/Kolkata",
        geolocation={"latitude": 28.6139, "longitude": 77.2090},  # Delhi
        permissions=["geolocation"],
    )

    page = context.new_page()

    # Anti-detection: override navigator.webdriver
    page.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
        Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
        Object.defineProperty(navigator, 'languages', { get: () => ['en-IN', 'en', 'hi'] });
        window.chrome = { runtime: {} };
    """)

    return page


def extract_price(text: str) -> Optional[int]:
    """Extract numeric price from text."""
    if not text:
        return None
    cleaned = re.sub(r"[₹,\s\.]", "", text)
    match = re.search(r"(\d+)", cleaned)
    if match:
        price = int(match.group(1))
        if 10000 <= price <= 500000:
            return price
    return None


def scrape_amazon_price(url: str) -> Optional[int]:
    """Scrape Amazon India product page using headless browser."""
    page = None
    try:
        page = new_page()
        logger.info(f"Browser: Loading Amazon page...")

        page.goto(url, wait_until="domcontentloaded", timeout=20000)
        time.sleep(random.uniform(2, 4))

        # Wait for price to appear
        price_selectors = [
            "#corePrice_feature_div span.a-price-whole",
            "#corePriceDisplay_desktop_feature_div span.a-price-whole",
            "span.a-price-whole",
            "#priceblock_ourprice",
            "#priceblock_dealprice",
            "span.a-offscreen",
        ]

        for selector in price_selectors:
            try:
                element = page.query_selector(selector)
                if element:
                    text = element.inner_text()
                    price = extract_price(text)
                    if price:
                        logger.info(f"Browser Amazon price: ₹{price:,}")
                        return price
            except Exception:
                continue

        logger.warning(f"Browser: Could not find Amazon price at {url}")
        return None

    except PlaywrightTimeout:
        logger.warning(f"Browser: Amazon page timed out: {url}")
        return None
    except Exception as e:
        logger.error(f"Browser: Amazon error: {e}")
        return None
    finally:
        if page:
            page.context.close()


def scrape_amazon_search_browser(query: str) -> Optional[dict]:
    """Search Amazon India using headless browser."""
    page = None
    try:
        page = new_page()
        search_url = f"https://www.amazon.in/s?k={query.replace(' ', '+')}"
        logger.info(f"Browser: Searching Amazon for '{query}'...")

        page.goto(search_url, wait_until="domcontentloaded", timeout=20000)
        time.sleep(random.uniform(3, 5))

        # Scroll down a bit to trigger lazy loading
        page.evaluate("window.scrollBy(0, 300)")
        time.sleep(1)

        # Find search results
        results = page.query_selector_all("div[data-component-type='s-search-result']")

        for result in results[:5]:
            try:
                # Get title
                title_elem = result.query_selector("h2 a span") or result.query_selector("h2 span")
                if not title_elem:
                    continue
                title = title_elem.inner_text()

                # Verify relevance
                query_lower = query.lower()
                title_lower = title.lower()
                key_terms = [t for t in query_lower.split() if len(t) > 2]
                matches = sum(1 for term in key_terms if term in title_lower)
                if matches < len(key_terms) * 0.5:
                    continue

                # Get price
                price_elem = result.query_selector("span.a-price-whole")
                if not price_elem:
                    price_elem = result.query_selector("span.a-offscreen")
                if price_elem:
                    price = extract_price(price_elem.inner_text())
                    if price:
                        # Get link
                        link_elem = result.query_selector("h2 a")
                        link = ""
                        if link_elem:
                            href = link_elem.get_attribute("href") or ""
                            link = "https://www.amazon.in" + href if href.startswith("/") else href
                        return {"price": price, "link": link or search_url, "title": title}
            except Exception:
                continue

        logger.warning(f"Browser: No Amazon results for '{query}'")
        return None

    except PlaywrightTimeout:
        logger.warning(f"Browser: Amazon search timed out for '{query}'")
        return None
    except Exception as e:
        logger.error(f"Browser: Amazon search error: {e}")
        return None
    finally:
        if page:
            page.context.close()


def scrape_flipkart_price(url: str) -> Optional[int]:
    """Scrape Flipkart product page using headless browser."""
    page = None
    try:
        page = new_page()
        logger.info(f"Browser: Loading Flipkart page...")

        page.goto(url, wait_until="domcontentloaded", timeout=20000)
        time.sleep(random.uniform(2, 4))

        # Close login popup if it appears
        try:
            close_btn = page.query_selector("button._2KpZ6l._2doB4z")
            if close_btn:
                close_btn.click()
                time.sleep(0.5)
        except Exception:
            pass

        # Price selectors
        price_selectors = [
            "div.Nx9bqj._4b5DiR",
            "div.Nx9bqj",
            "div._30jeq3._16Jk6d",
            "div._30jeq3",
            "div._16Jk6d",
        ]

        for selector in price_selectors:
            try:
                element = page.query_selector(selector)
                if element:
                    text = element.inner_text()
                    price = extract_price(text)
                    if price:
                        logger.info(f"Browser Flipkart price: ₹{price:,}")
                        return price
            except Exception:
                continue

        logger.warning(f"Browser: Could not find Flipkart price at {url}")
        return None

    except PlaywrightTimeout:
        logger.warning(f"Browser: Flipkart page timed out: {url}")
        return None
    except Exception as e:
        logger.error(f"Browser: Flipkart error: {e}")
        return None
    finally:
        if page:
            page.context.close()


def scrape_flipkart_search_browser(query: str) -> Optional[dict]:
    """Search Flipkart using headless browser."""
    page = None
    try:
        page = new_page()
        search_url = f"https://www.flipkart.com/search?q={query.replace(' ', '+')}"
        logger.info(f"Browser: Searching Flipkart for '{query}'...")

        page.goto(search_url, wait_until="domcontentloaded", timeout=20000)
        time.sleep(random.uniform(3, 5))

        # Close login popup
        try:
            close_btn = page.query_selector("button._2KpZ6l._2doB4z")
            if close_btn:
                close_btn.click()
                time.sleep(0.5)
        except Exception:
            pass

        # Scroll to load results
        page.evaluate("window.scrollBy(0, 400)")
        time.sleep(1)

        # Try to find product cards
        # Flipkart uses various container classes
        all_links = page.query_selector_all("a[href*='/p/']")

        for link_elem in all_links[:10]:
            try:
                # Get the parent card
                card = link_elem

                # Get title from the link or nearby elements
                title_elem = card.query_selector("div.KzDlHZ") or card.query_selector("div._4rR01T") or card.query_selector("a.IRpwTa")
                if not title_elem:
                    # Try getting text from the link itself
                    title = card.get_attribute("title") or ""
                    if not title:
                        continue
                else:
                    title = title_elem.inner_text()

                if not title:
                    continue

                # Verify relevance
                query_lower = query.lower()
                title_lower = title.lower()
                key_terms = [t for t in query_lower.split() if len(t) > 2]
                matches = sum(1 for term in key_terms if term in title_lower)
                if matches < len(key_terms) * 0.5:
                    continue

                # Find price near this element
                parent = link_elem.evaluate_handle("el => el.closest('div[data-id]') || el.parentElement.parentElement.parentElement")
                if parent:
                    price_elem = parent.as_element().query_selector("div.Nx9bqj") or parent.as_element().query_selector("div._30jeq3")
                    if price_elem:
                        price = extract_price(price_elem.inner_text())
                        if price:
                            href = link_elem.get_attribute("href") or ""
                            full_link = "https://www.flipkart.com" + href if href.startswith("/") else href
                            return {"price": price, "link": full_link or search_url, "title": title}

            except Exception:
                continue

        # Fallback: just find any price on the page that looks right
        all_prices = page.query_selector_all("div.Nx9bqj, div._30jeq3")
        for price_elem in all_prices[:3]:
            try:
                price = extract_price(price_elem.inner_text())
                if price:
                    return {"price": price, "link": search_url, "title": query}
            except Exception:
                continue

        logger.warning(f"Browser: No Flipkart results for '{query}'")
        return None

    except PlaywrightTimeout:
        logger.warning(f"Browser: Flipkart search timed out for '{query}'")
        return None
    except Exception as e:
        logger.error(f"Browser: Flipkart search error: {e}")
        return None
    finally:
        if page:
            page.context.close()


def get_price_browser(product_name: str, product_config: dict) -> dict:
    """
    Get prices using headless browser (Playwright).
    More reliable than requests-based scraping.
    """
    result = {
        "product": product_name,
        "amazon_price": None,
        "flipkart_price": None,
        "amazon_link": None,
        "flipkart_link": None,
    }

    # Amazon
    if "amazon" in product_config:
        price = scrape_amazon_price(product_config["amazon"])
        if price:
            result["amazon_price"] = price
            result["amazon_link"] = product_config["amazon"]

    if not result["amazon_price"]:
        search_query = product_config.get("amazon_search", product_name)
        search_result = scrape_amazon_search_browser(search_query)
        if search_result:
            result["amazon_price"] = search_result["price"]
            result["amazon_link"] = search_result["link"]

    # Flipkart
    if "flipkart" in product_config:
        price = scrape_flipkart_price(product_config["flipkart"])
        if price:
            result["flipkart_price"] = price
            result["flipkart_link"] = product_config["flipkart"]

    if not result["flipkart_price"]:
        search_query = product_config.get("flipkart_search", product_name)
        search_result = scrape_flipkart_search_browser(search_query)
        if search_result:
            result["flipkart_price"] = search_result["price"]
            result["flipkart_link"] = search_result["link"]

    return result
