import re

class BankCardExtractor:
    PATTERNS = {
        "Банковские карты": r"\b(?:\d{4}[\s\-]?){3}\d{4}\b",
        "CVV коды": r"\b\d{3,4}\b",
        "IBAN": r"\b[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}\b",
        "SWIFT/BIC": r"\b[A-Z]{6}[A-Z0-9]{2}(?:[A-Z0-9]{3})?\b",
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
                    'category': 'Банковские карты'
                })
        return results
