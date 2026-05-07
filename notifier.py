"""
Telegram notification system for price alerts.
Sends formatted messages with color-coded price changes.
"""

import logging
from typing import Optional

import requests

logger = logging.getLogger(__name__)


class TelegramNotifier:
    """Send price alerts via Telegram Bot API."""

    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}"

    def send_message(self, text: str, parse_mode: str = "HTML") -> bool:
        """Send a message via Telegram."""
        try:
            url = f"{self.base_url}/sendMessage"
            payload = {
                "chat_id": self.chat_id,
                "text": text,
                "parse_mode": parse_mode,
                "disable_web_page_preview": False,
            }
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            logger.info("Telegram message sent successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to send Telegram message: {e}")
            return False

    def format_price_alert(
        self,
        product_name: str,
        amazon_price: Optional[int],
        flipkart_price: Optional[int],
        prev_amazon: Optional[int],
        prev_flipkart: Optional[int],
        target_price: int,
        amazon_link: Optional[str],
        flipkart_link: Optional[str],
        is_all_time_low: bool = False,
    ) -> str:
        """Format a price alert message with HTML formatting."""

        # Determine alert level
        best_price = min(p for p in [amazon_price, flipkart_price] if p is not None)
        
        if is_all_time_low:
            header = "🔴🔴🔴 ALL-TIME LOW PRICE! 🔴🔴🔴"
        elif best_price <= target_price:
            header = "🎯🎯🎯 TARGET PRICE HIT! BUY NOW! 🎯🎯🎯"
        else:
            header = "🟢 PRICE DROP DETECTED"

        lines = [
            f"<b>{header}</b>",
            f"",
            f"📱 <b>{product_name}</b>",
            f"🎯 Target: ₹{target_price:,}",
            f"",
        ]

        # Amazon price
        if amazon_price:
            amazon_change = ""
            if prev_amazon:
                diff = amazon_price - prev_amazon
                if diff < 0:
                    amazon_change = f" (↓₹{abs(diff):,} 📉)"
                elif diff > 0:
                    amazon_change = f" (↑₹{diff:,} 📈)"
                else:
                    amazon_change = " (no change)"
            
            lines.append(f"🛒 <b>Amazon:</b> ₹{amazon_price:,}{amazon_change}")
            if amazon_link:
                lines.append(f"   🔗 <a href='{amazon_link}'>Buy on Amazon</a>")
        else:
            lines.append("🛒 Amazon: Not available / Could not fetch")

        lines.append("")

        # Flipkart price
        if flipkart_price:
            flipkart_change = ""
            if prev_flipkart:
                diff = flipkart_price - prev_flipkart
                if diff < 0:
                    flipkart_change = f" (↓₹{abs(diff):,} 📉)"
                elif diff > 0:
                    flipkart_change = f" (↑₹{diff:,} 📈)"
                else:
                    flipkart_change = " (no change)"
            
            lines.append(f"🛍️ <b>Flipkart:</b> ₹{flipkart_price:,}{flipkart_change}")
            if flipkart_link:
                lines.append(f"   🔗 <a href='{flipkart_link}'>Buy on Flipkart</a>")
        else:
            lines.append("🛍️ Flipkart: Not available / Could not fetch")

        lines.append("")

        # Best deal
        if amazon_price and flipkart_price:
            if amazon_price < flipkart_price:
                savings = flipkart_price - amazon_price
                lines.append(f"🏆 <b>BEST DEAL: Amazon (₹{savings:,} cheaper!)</b>")
            elif flipkart_price < amazon_price:
                savings = amazon_price - flipkart_price
                lines.append(f"🏆 <b>BEST DEAL: Flipkart (₹{savings:,} cheaper!)</b>")
            else:
                lines.append("🏆 Same price on both platforms")
        elif amazon_price:
            lines.append(f"🏆 Only available on Amazon: ₹{amazon_price:,}")
        elif flipkart_price:
            lines.append(f"🏆 Only available on Flipkart: ₹{flipkart_price:,}")

        # Urgency for target price
        if best_price <= target_price:
            lines.append("")
            lines.append("⚡⚡⚡ <b>PRICE IS AT OR BELOW YOUR TARGET!</b> ⚡⚡⚡")
            lines.append("🏃 <b>BUY NOW BEFORE IT GOES BACK UP!</b>")

        return "\n".join(lines)

    def format_summary(self, price_data: list, timestamp: str) -> str:
        """Format a periodic summary of all tracked prices."""
        lines = [
            "📊 <b>PRICE MONITOR SUMMARY</b>",
            f"⏰ {timestamp}",
            "",
            "━━━━━━━━━━━━━━━━━━━━━━━━━━",
        ]

        # Group by category
        categories = {}
        for item in price_data:
            cat = item.get("category", "other")
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(item)

        category_names = {
            "iphone_16": "📱 iPhone 16 Series",
            "iphone_16_pro": "📱 iPhone 16 Pro Series",
            "iphone_17": "📱 iPhone 17 Series",
            "iphone_17_pro": "📱 iPhone 17 Pro Series",
            "macbook": "💻 MacBook Series",
        }

        for cat, items in categories.items():
            lines.append(f"\n<b>{category_names.get(cat, cat)}</b>")
            for item in items:
                name = item["product"]
                best = item.get("best_price")
                source = item.get("best_source", "N/A")
                if best:
                    target = item.get("target_price", 0)
                    indicator = "✅" if best <= target else "⬜"
                    lines.append(f"  {indicator} {name}: ₹{best:,} ({source})")
                else:
                    lines.append(f"  ❌ {name}: Could not fetch")

        lines.append("\n━━━━━━━━━━━━━━━━━━━━━━━━━━")
        lines.append("🔄 Next check in 5 minutes")

        return "\n".join(lines)

    def send_startup_message(self) -> bool:
        """Send a message when the bot starts."""
        msg = (
            "🤖 <b>Apple Price Monitor Started!</b>\n\n"
            "Tracking:\n"
            "📱 iPhone 16 (all models)\n"
            "📱 iPhone 17 (all models)\n"
            "💻 MacBook Air & Pro\n\n"
            "🛒 Sources: Amazon India + Flipkart\n"
            "⏰ Checking every 5 minutes\n\n"
            "You'll get alerts when:\n"
            "🟢 Price drops from last check\n"
            "🔴 New all-time low detected\n"
            "🎯 Price hits your target\n\n"
            "Let's catch those deals! 🎉"
        )
        return self.send_message(msg)

    def send_error_alert(self, error_msg: str) -> bool:
        """Send an error notification."""
        msg = f"⚠️ <b>Monitor Error</b>\n\n{error_msg}\n\nBot will retry on next cycle."
        return self.send_message(msg)
