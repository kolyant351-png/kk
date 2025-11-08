import re

class CredentialExtractor:
    PATTERNS = {
        "Email:Password": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}:[^\s]+",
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
                    'category': 'Логины и пароли'
                })
        return results
