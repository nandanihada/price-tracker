"""
Simple JSON-based price history storage.
Tracks current prices, previous prices, and all-time lows.
"""

import json
import os
import logging
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)

PRICE_FILE = "price_history.json"


class PriceStore:
    """Store and compare price history."""

    def __init__(self, filepath: str = PRICE_FILE):
        self.filepath = filepath
        self.data = self._load()

    def _load(self) -> dict:
        """Load price history from file."""
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                logger.error(f"Error loading price history: {e}")
        return {"products": {}, "last_updated": None}

    def _save(self):
        """Save price history to file."""
        try:
            self.data["last_updated"] = datetime.now().isoformat()
            with open(self.filepath, "w") as f:
                json.dump(self.data, f, indent=2)
        except IOError as e:
            logger.error(f"Error saving price history: {e}")

    def get_previous_prices(self, product_name: str) -> dict:
        """Get the last known prices for a product."""
        product_data = self.data["products"].get(product_name, {})
        return {
            "amazon_price": product_data.get("amazon_price"),
            "flipkart_price": product_data.get("flipkart_price"),
        }

    def get_all_time_low(self, product_name: str) -> Optional[int]:
        """Get the all-time lowest price for a product."""
        product_data = self.data["products"].get(product_name, {})
        return product_data.get("all_time_low")

    def update_price(
        self,
        product_name: str,
        amazon_price: Optional[int],
        flipkart_price: Optional[int],
        category: str = "",
    ) -> dict:
        """
        Update price for a product. Returns change info.
        
        Returns dict with:
        - price_dropped: bool
        - is_all_time_low: bool
        - prev_amazon: previous amazon price
        - prev_flipkart: previous flipkart price
        """
        if product_name not in self.data["products"]:
            self.data["products"][product_name] = {
                "amazon_price": None,
                "flipkart_price": None,
                "all_time_low": None,
                "category": category,
                "history": [],
            }

        product = self.data["products"][product_name]
        prev_amazon = product.get("amazon_price")
        prev_flipkart = product.get("flipkart_price")
        prev_all_time_low = product.get("all_time_low")

        # Calculate best current price
        current_prices = [p for p in [amazon_price, flipkart_price] if p is not None]
        best_current = min(current_prices) if current_prices else None

        # Check if price dropped
        prev_prices = [p for p in [prev_amazon, prev_flipkart] if p is not None]
        best_previous = min(prev_prices) if prev_prices else None

        price_dropped = False
        if best_current and best_previous:
            price_dropped = best_current < best_previous

        # Check all-time low
        is_all_time_low = False
        if best_current:
            if prev_all_time_low is None or best_current < prev_all_time_low:
                is_all_time_low = True
                product["all_time_low"] = best_current

        # Update current prices
        product["amazon_price"] = amazon_price
        product["flipkart_price"] = flipkart_price
        product["category"] = category

        # Add to history (keep last 100 entries)
        product.setdefault("history", []).append({
            "timestamp": datetime.now().isoformat(),
            "amazon": amazon_price,
            "flipkart": flipkart_price,
        })
        product["history"] = product["history"][-100:]

        self._save()

        return {
            "price_dropped": price_dropped,
            "is_all_time_low": is_all_time_low,
            "prev_amazon": prev_amazon,
            "prev_flipkart": prev_flipkart,
            "best_current": best_current,
            "best_previous": best_previous,
        }

    def get_all_current_prices(self) -> list:
        """Get summary of all current prices."""
        summary = []
        for name, data in self.data["products"].items():
            amazon = data.get("amazon_price")
            flipkart = data.get("flipkart_price")
            prices = [p for p in [amazon, flipkart] if p is not None]
            best = min(prices) if prices else None
            
            best_source = "N/A"
            if amazon and flipkart:
                best_source = "Amazon" if amazon <= flipkart else "Flipkart"
            elif amazon:
                best_source = "Amazon"
            elif flipkart:
                best_source = "Flipkart"

            summary.append({
                "product": name,
                "amazon_price": amazon,
                "flipkart_price": flipkart,
                "best_price": best,
                "best_source": best_source,
                "all_time_low": data.get("all_time_low"),
                "target_price": data.get("target_price", 0),
                "category": data.get("category", ""),
            })
        return summary
