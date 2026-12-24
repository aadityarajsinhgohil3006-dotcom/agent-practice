STORE_PRICES = {
    "laptop": 1000,
    "mouse": 50,
    "keyboard": 120,
}

STORE_STOCK = {
    "laptop": 4,
    "mouse": 0,
    "keyboard": 12,
}


def get_price(item: str) -> dict:
    """Look up the price of an item in the store by its name."""
    item_key = item.lower().strip()
    if item_key not in STORE_PRICES:
        return {"ok": False, "error": f"Item '{item}' not found in store."}
    return {"ok": True, "item": item_key, "price": STORE_PRICES[item_key]}


def check_stock(item: str) -> dict:
    """Check how many units of an item are currently in stock."""
    item_key = item.lower().strip()
    if item_key not in STORE_STOCK:
        return {"ok": False, "error": f"Item '{item}' not found in inventory."}
    return {"ok": True, "item": item_key, "in_stock": STORE_STOCK[item_key]}


def apply_discount(price: float, percent: float) -> dict:
    """Apply a percentage discount to a numeric price and return the final price."""
    if percent < 0 or percent > 100:
        return {"ok": False, "error": "Discount percent must be between 0 and 100."}
    final_price = round(price * (1 - percent / 100), 2)
    return {"ok": True, "final_price": final_price}


TOOLS = {
    "get_price": get_price,
    "check_stock": check_stock,
    "apply_discount": apply_discount,
}