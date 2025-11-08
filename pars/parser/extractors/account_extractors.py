import re

class AccountExtractor:
    PATTERNS = {
        "User/Username": r"(?:user|username|login)[=:\s]+[a-zA-Z0-9_\-@.]{3,}",
        "Email": r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b",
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
                    'category': 'Аккаунты'
                })
        return results
