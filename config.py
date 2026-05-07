"""
Product configuration - All Apple products to track.
Uses search-based scraping (more reliable than direct URLs which get blocked).
Real Flipkart URLs included where found.
"""

PRODUCTS = {
    # ============ iPhone 16 Series ============
    "iPhone 16 128GB": {
        "amazon_search": "Apple iPhone 16 128GB",
        "flipkart": "https://www.flipkart.com/apple-iphone-16-white-128-gb/p/itm7c0281cd247be",
        "flipkart_search": "Apple iPhone 16 128GB",
        "category": "iphone_16",
        "target_price": 65000,
    },
    "iPhone 16 256GB": {
        "amazon_search": "Apple iPhone 16 256GB",
        "flipkart_search": "Apple iPhone 16 256GB",
        "category": "iphone_16",
        "target_price": 70000,
    },
    "iPhone 16 Plus 128GB": {
        "amazon_search": "Apple iPhone 16 Plus 128GB",
        "flipkart_search": "Apple iPhone 16 Plus 128GB",
        "category": "iphone_16",
        "target_price": 72000,
    },
    "iPhone 16 Plus 256GB": {
        "amazon_search": "Apple iPhone 16 Plus 256GB",
        "flipkart_search": "Apple iPhone 16 Plus 256GB",
        "category": "iphone_16",
        "target_price": 80000,
    },
    "iPhone 16 Pro 128GB": {
        "amazon_search": "Apple iPhone 16 Pro 128GB",
        "flipkart": "https://www.flipkart.com/apple-iphone-16-pro-white-titanium-128-gb/p/itm50f720fdcec51",
        "flipkart_search": "Apple iPhone 16 Pro 128GB",
        "category": "iphone_16_pro",
        "target_price": 60000,
    },
    "iPhone 16 Pro 256GB": {
        "amazon_search": "Apple iPhone 16 Pro 256GB",
        "flipkart_search": "Apple iPhone 16 Pro 256GB",
        "category": "iphone_16_pro",
        "target_price": 70000,
    },
    "iPhone 16 Pro 512GB": {
        "amazon_search": "Apple iPhone 16 Pro 512GB",
        "flipkart_search": "Apple iPhone 16 Pro 512GB",
        "category": "iphone_16_pro",
        "target_price": 85000,
    },
    "iPhone 16 Pro Max 256GB": {
        "amazon_search": "Apple iPhone 16 Pro Max 256GB",
        "flipkart": "https://www.flipkart.com/apple-iphone-16-pro-max-natural-titanium-256-gb/p/itm05ad8e674782a",
        "flipkart_search": "Apple iPhone 16 Pro Max 256GB",
        "category": "iphone_16_pro",
        "target_price": 80000,
    },
    "iPhone 16 Pro Max 512GB": {
        "amazon_search": "Apple iPhone 16 Pro Max 512GB",
        "flipkart_search": "Apple iPhone 16 Pro Max 512GB",
        "category": "iphone_16_pro",
        "target_price": 95000,
    },
    "iPhone 16 Pro Max 1TB": {
        "amazon_search": "Apple iPhone 16 Pro Max 1TB",
        "flipkart_search": "Apple iPhone 16 Pro Max 1TB",
        "category": "iphone_16_pro",
        "target_price": 110000,
    },
    # ============ iPhone 17 Series ============
    "iPhone 17 128GB": {
        "amazon_search": "Apple iPhone 17 128GB",
        "flipkart_search": "Apple iPhone 17 128GB",
        "category": "iphone_17",
        "target_price": 75000,
    },
    "iPhone 17 256GB": {
        "amazon_search": "Apple iPhone 17 256GB",
        "flipkart_search": "Apple iPhone 17 256GB",
        "category": "iphone_17",
        "target_price": 80000,
    },
    "iPhone 17 Air": {
        "amazon_search": "Apple iPhone 17 Air",
        "flipkart_search": "Apple iPhone 17 Air",
        "category": "iphone_17",
        "target_price": 85000,
    },
    "iPhone 17 Pro 128GB": {
        "amazon_search": "Apple iPhone 17 Pro 128GB",
        "flipkart_search": "Apple iPhone 17 Pro 128GB",
        "category": "iphone_17_pro",
        "target_price": 80000,
    },
    "iPhone 17 Pro 256GB": {
        "amazon_search": "Apple iPhone 17 Pro 256GB",
        "flipkart_search": "Apple iPhone 17 Pro 256GB",
        "category": "iphone_17_pro",
        "target_price": 85000,
    },
    "iPhone 17 Pro 512GB": {
        "amazon_search": "Apple iPhone 17 Pro 512GB",
        "flipkart_search": "Apple iPhone 17 Pro 512GB",
        "category": "iphone_17_pro",
        "target_price": 100000,
    },
    "iPhone 17 Pro Max 256GB": {
        "amazon_search": "Apple iPhone 17 Pro Max 256GB",
        "flipkart_search": "Apple iPhone 17 Pro Max 256GB",
        "category": "iphone_17_pro",
        "target_price": 95000,
    },
    "iPhone 17 Pro Max 512GB": {
        "amazon_search": "Apple iPhone 17 Pro Max 512GB",
        "flipkart_search": "Apple iPhone 17 Pro Max 512GB",
        "category": "iphone_17_pro",
        "target_price": 110000,
    },
    "iPhone 17 Pro Max 1TB": {
        "amazon_search": "Apple iPhone 17 Pro Max 1TB",
        "flipkart_search": "Apple iPhone 17 Pro Max 1TB",
        "category": "iphone_17_pro",
        "target_price": 130000,
    },
    # ============ MacBook Air ============
    "MacBook Air M3 13-inch 8GB/256GB": {
        "amazon_search": "Apple MacBook Air M3 13 inch 8GB 256GB",
        "flipkart_search": "Apple MacBook Air M3 13 inch 8GB 256GB",
        "category": "macbook",
        "target_price": 90000,
    },
    "MacBook Air M3 13-inch 8GB/512GB": {
        "amazon_search": "Apple MacBook Air M3 13 inch 8GB 512GB",
        "flipkart_search": "Apple MacBook Air M3 13 inch 8GB 512GB",
        "category": "macbook",
        "target_price": 100000,
    },
    "MacBook Air M3 15-inch 8GB/256GB": {
        "amazon_search": "Apple MacBook Air M3 15 inch 8GB 256GB",
        "flipkart_search": "Apple MacBook Air M3 15 inch 8GB 256GB",
        "category": "macbook",
        "target_price": 110000,
    },
    "MacBook Air M3 15-inch 8GB/512GB": {
        "amazon_search": "Apple MacBook Air M3 15 inch 8GB 512GB",
        "flipkart_search": "Apple MacBook Air M3 15 inch 8GB 512GB",
        "category": "macbook",
        "target_price": 120000,
    },
    # ============ MacBook Pro ============
    "MacBook Pro M3 14-inch 8GB/512GB": {
        "amazon_search": "Apple MacBook Pro M3 14 inch 8GB 512GB",
        "flipkart_search": "Apple MacBook Pro M3 14 inch 8GB 512GB",
        "category": "macbook",
        "target_price": 130000,
    },
    "MacBook Pro M3 Pro 14-inch 18GB/512GB": {
        "amazon_search": "Apple MacBook Pro M3 Pro 14 inch 18GB 512GB",
        "flipkart_search": "Apple MacBook Pro M3 Pro 14 inch 18GB 512GB",
        "category": "macbook",
        "target_price": 150000,
    },
    "MacBook Pro M3 Pro 16-inch 18GB/512GB": {
        "amazon_search": "Apple MacBook Pro M3 Pro 16 inch 18GB 512GB",
        "flipkart_search": "Apple MacBook Pro M3 Pro 16 inch 18GB 512GB",
        "category": "macbook",
        "target_price": 180000,
    },
}

# Search URL templates
AMAZON_SEARCH_URL = "https://www.amazon.in/s?k={query}&ref=nb_sb_noss"
FLIPKART_SEARCH_URL = "https://www.flipkart.com/search?q={query}&otracker=search&otracker1=search"
