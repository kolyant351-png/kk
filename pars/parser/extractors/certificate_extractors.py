import re

class CertificateExtractor:
    PATTERNS = {
        "PEM Сертификаты": r"-----BEGIN\s+(?:CERTIFICATE|PUBLIC\s+KEY)-----[\s\S]*?-----END\s+(?:CERTIFICATE|PUBLIC\s+KEY)-----",
        "PGP/GPG ключи": r"-----BEGIN\s+PGP\s+(?:MESSAGE|PUBLIC\s+KEY\s+BLOCK|SIGNATURE)-----[\s\S]*?-----END\s+PGP\s+(?:MESSAGE|PUBLIC\s+KEY\s+BLOCK|SIGNATURE)-----",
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
                    'category': 'Сертификаты'
                })
        return results
