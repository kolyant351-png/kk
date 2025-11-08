import re

class GiftCardExtractor:
    PATTERNS = {
        "Amazon Gift Card": r"\b[A-Z0-9]{4}-[A-Z0-9]{6}-[A-Z0-9]{4}\b",
        "Steam Key": r"\b[A-Z0-9]{5}-[A-Z0-9]{5}-[A-Z0-9]{5}\b",
        "Google Play": r"\b[A-Z0-9]{16}\b",
        "iTunes Card": r"\b[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}\b",
        "Xbox Code": r"\b[A-Z0-9]{5}-[A-Z0-9]{5}-[A-Z0-9]{5}-[A-Z0-9]{5}-[A-Z0-9]{5}\b",
        "PlayStation": r"\b[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}\b",
        "Netflix Code": r"\b[A-Z0-9]{11}\b",
        "Spotify Premium": r"\b[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}\b",
        "Roblox Card": r"\b[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}\b",
        "Nintendo eShop": r"\b[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}\b",
        "Visa Gift Card": r"\b(?:\d{4}[\s\-]?){3}\d{4}\b",
        "Mastercard Gift": r"\b(?:\d{4}[\s\-]?){3}\d{4}\b",
        "Discord Nitro": r"\b[a-zA-Z0-9]{16,24}\b",
        "Epic Games": r"\b[A-Z0-9]{5}-[A-Z0-9]{5}-[A-Z0-9]{5}-[A-Z0-9]{5}\b",
        "Blizzard Battle.net": r"\b[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}\b",
        "Uber Gift Card": r"\b[A-Z0-9]{12,16}\b",
        "Starbucks Card": r"\b[0-9]{16}\b",
        "Target Gift Card": r"\b[0-9]{15}\b",
        "Walmart eGift": r"\b[0-9]{16}\b",
        "Gift Cards (общие)": r"(?:gift\s*card|voucher|redeem|activation\s*code|promo\s*code|coupon)[:\s=]+[A-Z0-9\-]{6,}",
    }
    
    @classmethod
    def extract(cls, content):
        results = []
        for name, pattern in cls.PATTERNS.items():
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                results.append({
                    'type': name,
                    'value': match.group(0),
                    'category': 'Подарочные карты'
                })
        return results
