import re

class APITokenExtractor:
    PATTERNS = {
        "API ключи": r"(?:api[_\s]?key|token|bearer)[=:\s]+[a-zA-Z0-9_\-]{16,}",
        "AWS Access Key": r"\bAKIA[0-9A-Z]{16}\b",
        "Stripe API Key": r"\bsk_live_[0-9a-zA-Z]{24,}\b",
        "OpenAI API Key": r"\bsk-[a-zA-Z0-9]{48}\b",
        "GitHub Token": r"\bghp_[a-zA-Z0-9]{36}\b",
        "Slack Token": r"\bxox[baprs]-[0-9a-zA-Z\-]{10,}\b",
        "Twilio API Key": r"\bSK[0-9a-f]{32}\b",
        "JWT токены": r"eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+",
    }
    
    @classmethod
    def extract(cls, content):
        results = []
        for name, pattern in cls.PATTERNS.items():
            matches = re.finditer(pattern, content, re.IGNORECASE | re.DOTALL)
            for match in matches:
                results.append({
                    'type': name,
                    'value': match.group(0),
                    'category': 'API Токены'
                })
        return results
