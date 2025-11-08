import re

class PasswordExtractor:
    PATTERNS = {
        "Base64": r"[A-Za-z0-9+/]{40,}={0,2}",
        "Base58": r"[123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz]{26,44}",
        "Base32": r"\b[A-Z2-7]{16,}\b",
        "Base85": r"[!-u]{20,}",
        "Base52": r"\b[A-Za-z]{20,}\b",
        "Hex": r"\b[a-fA-F0-9]{32,64}\b",
        "MD5": r"\b[a-fA-F0-9]{32}\b",
        "SHA1": r"\b[a-fA-F0-9]{40}\b",
        "SHA256": r"\b[a-fA-F0-9]{64}\b",
        "UUID": r"\b[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}\b",
        "HTML ссылки": r"<a\s+href=[\"'](https?://[^\"']+)[\"']",
        "URL-encoding": r"%[0-9A-Fa-f]{2}(?:%[0-9A-Fa-f]{2}){2,}",
        "HTML Entities": r"&(?:lt|gt|amp|quot|#x27|#[0-9]{2,4});",
    }
    
    @classmethod
    def extract(cls, content):
        results = []
        for name, pattern in cls.PATTERNS.items():
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                if 'MD5' in name or 'SHA' in name or 'Hex' in name:
                    category = 'Хэши'
                else:
                    category = 'Кодировки'
                results.append({
                    'type': name,
                    'value': match.group(0),
                    'category': category
                })
        return results
