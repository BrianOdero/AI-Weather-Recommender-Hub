from typing import List, Dict, Any

PRODUCTS: List[Dict[str, Any]] = [
     # ── Apparel ───────────────────────────────────────────────────────────────
    {
        "id": 1,
        "name": "Heavy Winter Down Jacket",
        "category": "Apparel",
        "weather_tag": "Snow/Cold",
        "description": "Rated to -20°C, 700-fill-power goose down, water-resistant shell.",
        "price_usd": 189.99,
    },
    {
        "id": 2,
        "name": "Water-Resistant Windbreaker",
        "category": "Apparel",
        "weather_tag": "Rain/Windy",
        "description": "Packable ripstop nylon, sealed seams, adjustable hood.",
        "price_usd": 79.99,
    },
    {
        "id": 3,
        "name": "Breathable Running Shorts",
        "category": "Apparel",
        "weather_tag": "Clear/Sunny",
        "description": "Moisture-wicking polyester blend, 5-inch inseam, built-in liner.",
        "price_usd": 34.99,
    },
    {
        "id": 4,
        "name": "Thermal Base-Layer Set",
        "category": "Apparel",
        "weather_tag": "Snow/Cold",
        "description": "Merino wool blend, long-sleeve top + leggings, odour-resistant.",
        "price_usd": 99.99,
    },
 
    # ── Accessories ────────────────────────────────────────────────────────────
    {
        "id": 5,
        "name": "Premium Compact Umbrella",
        "category": "Accessories",
        "weather_tag": "Rain",
        "description": "Wind-vented canopy, auto-open/close, fits in a jacket pocket.",
        "price_usd": 29.99,
    },
    {
        "id": 6,
        "name": "Polarized Sports Sunglasses",
        "category": "Accessories",
        "weather_tag": "Clear/Sunny",
        "description": "UV400 lenses, wraparound frame, anti-scratch coating.",
        "price_usd": 49.99,
    },
    {
        "id": 7,
        "name": "Wide-Brim Sun Hat",
        "category": "Accessories",
        "weather_tag": "Clear/Sunny",
        "description": "UPF 50+ rated, adjustable chin strap, crushable brim.",
        "price_usd": 22.99,
    },
    {
        "id": 8,
        "name": "Waterproof Gloves",
        "category": "Accessories",
        "weather_tag": "Snow/Cold",
        "description": "Touchscreen-compatible fingertips, fleece lining.",
        "price_usd": 39.99,
    },
 
    # ── Gear ───────────────────────────────────────────────────────────────────
    {
        "id": 9,
        "name": "Stainless Steel Hydration Flask",
        "category": "Gear",
        "weather_tag": "Clear/Sunny",
        "description": "32 oz, keeps drinks cold 24 hrs / hot 12 hrs, BPA-free.",
        "price_usd": 44.99,
    },
    {
        "id": 10,
        "name": "Waterproof Dry Bag",
        "category": "Gear",
        "weather_tag": "Rain",
        "description": "20L roll-top closure, 500D PVC tarpaulin, reflective strip.",
        "price_usd": 27.99,
    },
    {
        "id": 11,
        "name": "Portable Electric Hand Warmer",
        "category": "Gear",
        "weather_tag": "Snow/Cold",
        "description": "5000 mAh doubles as a power bank, three heat settings.",
        "price_usd": 35.99,
    },
    {
        "id": 12,
        "name": "SPF 50 Sport Sunscreen (100ml)",
        "category": "Gear",
        "weather_tag": "Clear/Sunny",
        "description": "Water-resistant 80 min, reef-safe, lightweight non-greasy formula.",
        "price_usd": 14.99,
    },
]

def get_all_products() -> List[List[Dict[str, Any]]]:
    """
    Returns the complete list of products.
    """
    return PRODUCTS


def get_platform(tag: str) -> List[Dict[str, Any]]:
    """
    Returns a list of products matching the specified weather tag.
    
    Args:
        tag (str): The weather tag to filter products by (e.g., "Rain", "Snow/Cold", "Clear/Sunny").
    
    Returns:
        List[Dict[str, Any]]: A list of products that match the given weather tag.
    """
    tag_lower = tag.lower()
    return [p for p in PRODUCTS if tag_lower in p["weather_tag"].lower()]