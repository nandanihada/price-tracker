"""
Price scraper for Amazon India and Flipkart.
Uses multiple strategies to get prices reliably:
1. Direct scraping with browser-like sessions
2. Mobile user agents (less blocking)
3. Google Shopping price extraction as fallback
"""

import re
import time
import random
import logging
from typing import Optional

import requests
from bs4 import BeautifulSoup

from config import AMAZON_SEARCH_URL, FLIPKART_SEARCH_URL

logger = logging.getLogger(__name__)

# Use html.parser (built-in, no C dependencies)
PARSER = "html.parser"

# Realistic browser user agents (mobile gets less blocking)
USER_AGENTS = [
    # Desktop Chrome
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    # Mobile (often less blocked)
    "Mozilla/5.0 (Linux; Android 14; SM-S928B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1",
]


def get_session() -> requests.Session:
    """Create a session with browser-like settings."""
    session = requests.Session()
    ua = random.choice(USER_AGENTS)
    session.headers.update({
        "User-Agent": ua,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
        "Accept-Language": "en-IN,en;q=0.9,hi;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Sec-Fetch-User": "?1",
        "Cache-Control": "max-age=0",
        "sec-ch-ua": '"Google Chrome";v="125", "Chromium";v="125", "Not.A/Brand";v="24"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
    })
    return session


def extract_price(text: str) -> Optional[int]:
    """Extract numeric price from text like '₹1,19,900' or '119900'."""
    if not text:
        return None
    # Remove currency symbols, commas, spaces, dots for Indian format
    cleaned = re.sub(r"[₹,\s\.]", "", text)
    # Find first number sequence
    match = re.search(r"(\d+)", cleaned)
    if match:
        price = int(match.group(1))
        # Sanity check - Apple products range
        if 10000 <= price <= 500000:
            return price
    return None


def scrape_amazon_product(url: str) -> Optional[int]:
    """Scrape price from an Amazon India product page."""
    try:
        time.sleep(random.uniform(2, 4))
        session = get_session()
        response = session.get(url, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, PARSER)

        # Try multiple price selectors
        price_selectors = [
            "#corePrice_feature_div span.a-price-whole",
            "#corePriceDisplay_desktop_feature_div span.a-price-whole",
            "span.a-price-whole",
            "#priceblock_ourprice",
            "#priceblock_dealprice",
            "#priceblock_saleprice",
            "span.a-offscreen",
            "#apex_offerDisplay_desktop span.a-price-whole",
            "#tp_price_block_total_price_ww span.a-price-whole",
        ]

        for selector in price_selectors:
            elements = soup.select(selector)
            for element in elements:
                price = extract_price(element.get_text())
                if price:
                    logger.info(f"Amazon price found: ₹{price:,} from {url}")
                    return price

        logger.warning(f"Could not find price on Amazon: {url}")
        return None

    except Exception as e:
        logger.error(f"Error scraping Amazon {url}: {e}")
        return None


def scrape_amazon_search(query: str) -> Optional[dict]:
    """Search Amazon India and get the first relevant result price."""
    try:
        url = AMAZON_SEARCH_URL.format(query=query.replace(" ", "+"))
        time.sleep(random.uniform(2, 5))
        session = get_session()
        response = session.get(url, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, PARSER)

        # Find search results
        results = soup.select("div[data-component-type='s-search-result']")

        for result in results[:5]:
            title_elem = result.select_one("h2 a span") or result.select_one("h2 span")
            if not title_elem:
                continue
            title = title_elem.get_text().lower()

            # Verify it's the right product (check key words)
            query_lower = query.lower()
            key_terms = [t for t in query_lower.split() if len(t) > 2]
            matches = sum(1 for term in key_terms if term in title)
            if matches < len(key_terms) * 0.6:
                continue

            # Get price
            price_elem = result.select_one("span.a-price-whole")
            if not price_elem:
                price_elem = result.select_one("span.a-price span.a-offscreen")
            if price_elem:
                price = extract_price(price_elem.get_text())
                if price:
                    link_elem = result.select_one("h2 a")
                    link = "https://www.amazon.in" + link_elem["href"] if link_elem else url
                    return {"price": price, "link": link, "title": title_elem.get_text()}

        logger.warning(f"No Amazon search results for: {query}")
        return None

    except Exception as e:
        logger.error(f"Error searching Amazon for '{query}': {e}")
        return None


def scrape_flipkart_product(url: str) -> Optional[int]:
    """Scrape price from a Flipkart product page."""
    try:
        time.sleep(random.uniform(2, 4))
        session = get_session()
        response = session.get(url, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, PARSER)

        # Flipkart price selectors (they change class names often)
        price_selectors = [
            "div._30jeq3._16Jk6d",
            "div._30jeq3",
            "div.Nx9bqj._4b5DiR",
            "div.Nx9bqj",
            "div._25b18c div._30jeq3",
            "div.CEmiEU div._30jeq3",
            "div._16Jk6d",
        ]

        for selector in price_selectors:
            elements = soup.select(selector)
            for element in elements:
                price = extract_price(element.get_text())
                if price:
                    logger.info(f"Flipkart price found: ₹{price:,} from {url}")
                    return price

        logger.warning(f"Could not find price on Flipkart: {url}")
        return None

    except Exception as e:
        logger.error(f"Error scraping Flipkart {url}: {e}")
        return None


def scrape_flipkart_search(query: str) -> Optional[dict]:
    """Search Flipkart and get the first relevant result price."""
    try:
        url = FLIPKART_SEARCH_URL.format(query=query.replace(" ", "+"))
        time.sleep(random.uniform(2, 5))
        session = get_session()
        response = session.get(url, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, PARSER)

        # Flipkart search result containers (multiple possible structures)
        results = (
            soup.select("div._1AtVbE")
            or soup.select("div._4ddWXP")
            or soup.select("div.cPHDOP")
            or soup.select("div._1sdMkc")
        )

        for result in results[:8]:
            # Get title - try multiple selectors
            title_elem = (
                result.select_one("div._4rR01T")
                or result.select_one("a.s1Q9rs")
                or result.select_one("a.IRpwTa")
                or result.select_one("div.KzDlHZ")
            )
            if not title_elem:
                continue
            title = title_elem.get_text().lower()

            # Verify relevance
            query_lower = query.lower()
            key_terms = [t for t in query_lower.split() if len(t) > 2]
            matches = sum(1 for term in key_terms if term in title)
            if matches < len(key_terms) * 0.6:
                continue

            # Get price - try multiple selectors
            price_elem = (
                result.select_one("div._30jeq3")
                or result.select_one("div.Nx9bqj")
                or result.select_one("div._1_WHN1")
            )
            if price_elem:
                price = extract_price(price_elem.get_text())
                if price:
                    link_elem = (
                        result.select_one("a._1fQZEK")
                        or result.select_one("a.s1Q9rs")
                        or result.select_one("a.CGtC98")
                        or result.select_one("a")
                    )
                    link = ""
                    if link_elem and link_elem.get("href"):
                        href = link_elem["href"]
                        if href.startswith("/"):
                            link = "https://www.flipkart.com" + href
                        else:
                            link = href
                    else:
                        link = url
                    return {"price": price, "link": link, "title": title_elem.get_text()}

        logger.warning(f"No Flipkart search results for: {query}")
        return None

    except Exception as e:
        logger.error(f"Error searching Flipkart for '{query}': {e}")
        return None


def scrape_price_from_google(query: str) -> Optional[dict]:
    """
    Fallback: Use Google Shopping to find prices.
    Google Shopping shows prices from multiple retailers.
    """
    try:
        search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}+price+india&tbm=shop"
        time.sleep(random.uniform(2, 4))
        session = get_session()
        response = session.get(search_url, timeout=15)

        if response.status_code != 200:
            return None

        soup = BeautifulSoup(response.text, PARSER)

        # Google Shopping price elements
        price_elements = soup.find_all(string=re.compile(r"₹[\d,]+"))
        for elem in price_elements[:5]:
            price = extract_price(elem)
            if price:
                return {"price": price, "link": search_url, "title": query, "source": "Google Shopping"}

        return None

    except Exception as e:
        logger.error(f"Error with Google Shopping fallback for '{query}': {e}")
        return None


def get_price(product_name: str, product_config: dict) -> dict:
    """
    Get prices for a product from both Amazon and Flipkart.
    Falls back to Google Shopping if both fail.
    Returns dict with amazon_price, flipkart_price, links.
    """
    result = {
        "product": product_name,
        "amazon_price": None,
        "flipkart_price": None,
        "amazon_link": None,
        "flipkart_link": None,
    }

    # Amazon - try direct URL first, then search
    if "amazon" in product_config:
        price = scrape_amazon_product(product_config["amazon"])
        if price:
            result["amazon_price"] = price
            result["amazon_link"] = product_config["amazon"]

    if not result["amazon_price"] and "amazon_search" in product_config:
        search_result = scrape_amazon_search(product_config["amazon_search"])
        if search_result:
            result["amazon_price"] = search_result["price"]
            result["amazon_link"] = search_result["link"]

    # If direct URL failed, try search as fallback
    if not result["amazon_price"] and "amazon" in product_config:
        search_result = scrape_amazon_search(product_name)
        if search_result:
            result["amazon_price"] = search_result["price"]
            result["amazon_link"] = search_result["link"]

    # Flipkart - try direct URL first, then search
    if "flipkart" in product_config:
        price = scrape_flipkart_product(product_config["flipkart"])
        if price:
            result["flipkart_price"] = price
            result["flipkart_link"] = product_config["flipkart"]

    if not result["flipkart_price"] and "flipkart_search" in product_config:
        search_result = scrape_flipkart_search(product_config["flipkart_search"])
        if search_result:
            result["flipkart_price"] = search_result["price"]
            result["flipkart_link"] = search_result["link"]

    # If direct URL failed, try search as fallback
    if not result["flipkart_price"] and "flipkart" in product_config:
        search_result = scrape_flipkart_search(product_name)
        if search_result:
            result["flipkart_price"] = search_result["price"]
            result["flipkart_link"] = search_result["link"]

    # Google Shopping fallback if both failed
    if not result["amazon_price"] and not result["flipkart_price"]:
        logger.info(f"Trying Google Shopping fallback for: {product_name}")
        google_result = scrape_price_from_google(product_name + " Apple")
        if google_result:
            # Assign to whichever is missing
            result["amazon_price"] = google_result["price"]
            result["amazon_link"] = google_result["link"]
            logger.info(f"Google Shopping found: ₹{google_result['price']:,} for {product_name}")

    return result
