import re

class PrivateKeyExtractor:
    PATTERNS = {
        "Private Key (PEM)": r"-----BEGIN\s+(?:PRIVATE\s+KEY|RSA\s+PRIVATE\s+KEY)-----[\s\S]*?-----END\s+(?:PRIVATE\s+KEY|RSA\s+PRIVATE\s+KEY)-----",
        "PGP Private Key": r"-----BEGIN\s+PGP\s+PRIVATE\s+KEY\s+BLOCK-----[\s\S]*?-----END\s+PGP\s+PRIVATE\s+KEY\s+BLOCK-----",
        "Private Key (текст)": r"(?:private[_\s]?key|privatekey)[=:\s]+[a-zA-Z0-9_\-+/]{32,}",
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
                    'category': 'Private Key'
                })
        return results
