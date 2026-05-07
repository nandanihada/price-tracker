"""
Price fetching via comparison/aggregator sites.
These are MORE RELIABLE than scraping Amazon/Flipkart directly because:
1. They don't block scrapers as aggressively
2. They aggregate prices from multiple sources
3. They have cleaner HTML structure

Sources used:
- PriceHistory.in (tracks Amazon India prices)
- 91mobiles.com (aggregates Flipkart + Amazon prices)
"""

import re
import time
import random
import logging
from typing import Optional

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

PARSER = "html.parser"


def get_headers() -> dict:
    return {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-IN,en;q=0.9",
        "Connection": "keep-alive",
    }


def extract_price(text: str) -> Optional[int]:
    """Extract numeric price from text."""
    if not text:
        return None
    cleaned = re.sub(r"[₹,\s\.\-]", "", text)
    match = re.search(r"(\d+)", cleaned)
    if match:
        price = int(match.group(1))
        if 10000 <= price <= 500000:
            return price
    return None


def fetch_from_pricebefore(query: str) -> Optional[dict]:
    """
    Fetch price from pricebefore.com (Indian price comparison site).
    """
    try:
        search_url = f"https://pricebefore.com/search/?q={query.replace(' ', '+')}"
        time.sleep(random.uniform(1, 3))
        response = requests.get(search_url, headers=get_headers(), timeout=15)
        if response.status_code != 200:
            return None

        soup = BeautifulSoup(response.text, PARSER)
        
        # Find product cards
        results = soup.select("div.product-card") or soup.select("div.search-result")
        for result in results[:3]:
            price_elem = result.select_one("span.price") or result.select_one("div.price")
            if price_elem:
                price = extract_price(price_elem.get_text())
                if price:
                    return {"price": price, "source": "PriceBefore"}
        return None
    except Exception as e:
        logger.debug(f"PriceBefore error: {e}")
        return None


def fetch_from_smartprix(query: str) -> Optional[dict]:
    """
    Fetch price from smartprix.com (reliable Indian price aggregator).
    Returns both Amazon and Flipkart prices.
    """
    try:
        search_url = f"https://www.smartprix.com/products/?q={query.replace(' ', '+')}"
        time.sleep(random.uniform(1, 3))
        response = requests.get(search_url, headers=get_headers(), timeout=15)
        if response.status_code != 200:
            return None

        soup = BeautifulSoup(response.text, PARSER)

        # Find product listings
        results = soup.select("div.sm-product") or soup.select("div.product-card")
        for result in results[:3]:
            title_elem = result.select_one("h2") or result.select_one("a.name")
            if title_elem:
                title = title_elem.get_text().lower()
                # Check relevance
                query_terms = [t for t in query.lower().split() if len(t) > 2]
                if sum(1 for t in query_terms if t in title) < len(query_terms) * 0.5:
                    continue

            price_elem = result.select_one("span.price") or result.select_one("div.price")
            if price_elem:
                price = extract_price(price_elem.get_text())
                if price:
                    link_elem = result.select_one("a")
                    link = ""
                    if link_elem and link_elem.get("href"):
                        href = link_elem["href"]
                        if href.startswith("/"):
                            link = "https://www.smartprix.com" + href
                        else:
                            link = href
                    return {"price": price, "source": "Smartprix", "link": link}
        return None
    except Exception as e:
        logger.debug(f"Smartprix error: {e}")
        return None


def fetch_from_91mobiles(product_name: str) -> Optional[dict]:
    """
    Fetch price from 91mobiles.com - very reliable for Apple products.
    They show Amazon + Flipkart prices on their pages.
    """
    try:
        # Convert product name to 91mobiles URL format
        slug = product_name.lower().replace(" ", "-").replace("/", "-")
        url = f"https://www.91mobiles.com/{slug}-price-in-india"
        
        time.sleep(random.uniform(1, 3))
        response = requests.get(url, headers=get_headers(), timeout=15)
        
        if response.status_code != 200:
            # Try search instead
            search_url = f"https://www.91mobiles.com/search?q={product_name.replace(' ', '+')}"
            response = requests.get(search_url, headers=get_headers(), timeout=15)
            if response.status_code != 200:
                return None

        soup = BeautifulSoup(response.text, PARSER)

        result = {"amazon_price": None, "flipkart_price": None, "source": "91mobiles"}

        # Look for store prices
        store_sections = soup.select("div.store_list li") or soup.select("div.offer_card")
        for section in store_sections:
            text = section.get_text().lower()
            price_elem = section.select_one("span.price") or section.select_one("a.price")
            if price_elem:
                price = extract_price(price_elem.get_text())
                if price:
                    if "amazon" in text:
                        result["amazon_price"] = price
                    elif "flipkart" in text:
                        result["flipkart_price"] = price

        # Also try finding price in the main price display
        if not result["amazon_price"] and not result["flipkart_price"]:
            main_price = soup.select_one("span.price_val") or soup.select_one("div.price")
            if main_price:
                price = extract_price(main_price.get_text())
                if price:
                    result["amazon_price"] = price  # Default to showing as amazon

        if result["amazon_price"] or result["flipkart_price"]:
            return result
        return None

    except Exception as e:
        logger.debug(f"91mobiles error: {e}")
        return None


def fetch_from_google_shopping(query: str) -> Optional[dict]:
    """
    Google Shopping - shows prices from multiple Indian retailers.
    Most reliable fallback.
    """
    try:
        search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}+price+buy+india&tbm=shop&gl=in&hl=en"
        time.sleep(random.uniform(2, 4))
        
        headers = get_headers()
        headers["User-Agent"] = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
        
        response = requests.get(search_url, headers=headers, timeout=15)
        if response.status_code != 200:
            return None

        soup = BeautifulSoup(response.text, PARSER)

        # Google Shopping shows prices in various formats
        # Look for price patterns in the page
        page_text = soup.get_text()
        
        # Find all prices in the page
        price_matches = re.findall(r'₹\s*[\d,]+', page_text)
        
        amazon_price = None
        flipkart_price = None
        
        # Try to find prices associated with Amazon/Flipkart
        for elem in soup.find_all(string=re.compile(r'amazon|Amazon')):
            parent = elem.parent
            if parent:
                nearby_text = parent.get_text() if parent else ""
                price = extract_price(nearby_text)
                if price:
                    amazon_price = price
                    break
        
        for elem in soup.find_all(string=re.compile(r'flipkart|Flipkart')):
            parent = elem.parent
            if parent:
                nearby_text = parent.get_text() if parent else ""
                price = extract_price(nearby_text)
                if price:
                    flipkart_price = price
                    break

        # If we couldn't find store-specific prices, just get the lowest price
        if not amazon_price and not flipkart_price:
            for price_text in price_matches[:10]:
                price = extract_price(price_text)
                if price:
                    amazon_price = price  # Assign to amazon as generic
                    break

        if amazon_price or flipkart_price:
            return {
                "amazon_price": amazon_price,
                "flipkart_price": flipkart_price,
                "source": "Google Shopping",
            }
        return None

    except Exception as e:
        logger.debug(f"Google Shopping error: {e}")
        return None


def get_price_from_aggregators(product_name: str) -> dict:
    """
    Get prices using price aggregator sites.
    Tries multiple sources for reliability.
    """
    result = {
        "product": product_name,
        "amazon_price": None,
        "flipkart_price": None,
        "amazon_link": None,
        "flipkart_link": None,
    }

    # Strategy 1: Google Shopping (most reliable)
    logger.info(f"  Trying Google Shopping for: {product_name}")
    google_data = fetch_from_google_shopping(product_name)
    if google_data:
        if google_data.get("amazon_price"):
            result["amazon_price"] = google_data["amazon_price"]
            result["amazon_link"] = f"https://www.amazon.in/s?k={product_name.replace(' ', '+')}"
        if google_data.get("flipkart_price"):
            result["flipkart_price"] = google_data["flipkart_price"]
            result["flipkart_link"] = f"https://www.flipkart.com/search?q={product_name.replace(' ', '+')}"

    # Strategy 2: Smartprix (if Google didn't work)
    if not result["amazon_price"] and not result["flipkart_price"]:
        logger.info(f"  Trying Smartprix for: {product_name}")
        smartprix_data = fetch_from_smartprix(product_name)
        if smartprix_data:
            result["amazon_price"] = smartprix_data["price"]
            result["amazon_link"] = smartprix_data.get("link", "")

    # Strategy 3: 91mobiles
    if not result["amazon_price"] and not result["flipkart_price"]:
        logger.info(f"  Trying 91mobiles for: {product_name}")
        data_91 = fetch_from_91mobiles(product_name)
        if data_91:
            if data_91.get("amazon_price"):
                result["amazon_price"] = data_91["amazon_price"]
            if data_91.get("flipkart_price"):
                result["flipkart_price"] = data_91["flipkart_price"]

    return result
