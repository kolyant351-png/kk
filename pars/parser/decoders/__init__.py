import base64
import binascii
import re
import json
from urllib.parse import unquote
from html import unescape

class BaseDecoder:
    @staticmethod
    def decode_base64(data):
        try:
            return base64.b64decode(data).decode('utf-8', errors='ignore')
        except:
            return None
    
    @staticmethod
    def decode_base32(data):
        try:
            return base64.b32decode(data).decode('utf-8', errors='ignore')
        except:
            return None
    
    @staticmethod
    def decode_base85(data):
        try:
            return base64.b85decode(data).decode('utf-8', errors='ignore')
        except:
            return None
    
    @staticmethod
    def decode_hex(data):
        try:
            return bytes.fromhex(data).decode('utf-8', errors='ignore')
        except:
            return None
    
    @staticmethod
    def decode_base58(data):
        alphabet = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
        try:
            num = 0
            for char in data:
                num = num * 58 + alphabet.index(char)
            return num.to_bytes((num.bit_length() + 7) // 8, 'big').decode('utf-8', errors='ignore')
        except:
            return None
    
    @staticmethod
    def decode_rot13(data):
        try:
            import codecs
            return codecs.decode(data, 'rot_13')
        except:
            return None
    
    @staticmethod
    def decode_pem(data):
        try:
            match = re.search(r'-----BEGIN.*?-----\s*(.*?)\s*-----END.*?-----', data, re.DOTALL)
            if match:
                pem_content = match.group(1).replace('\n', '').replace('\r', '')
                return base64.b64decode(pem_content).decode('utf-8', errors='ignore')
            return None
        except:
            return None
    
    @staticmethod
    def decode_jwt(data):
        try:
            parts = data.split('.')
            if len(parts) == 3:
                header_padding = '=' * (-len(parts[0]) % 4)
                payload_padding = '=' * (-len(parts[1]) % 4)
                header = base64.urlsafe_b64decode(parts[0] + header_padding).decode('utf-8', errors='ignore')
                payload = base64.urlsafe_b64decode(parts[1] + payload_padding).decode('utf-8', errors='ignore')
                return f"Header: {header}\nPayload: {payload}"
            return None
        except:
            return None
    
    @staticmethod
    def decode_url(data):
        try:
            return unquote(data)
        except:
            return None
    
    @staticmethod
    def decode_html(data):
        try:
            return unescape(data)
        except:
            return None
    
    @staticmethod
    def decode_ascii(data):
        try:
            numbers = re.findall(r'\d+', data)
            return ''.join(chr(int(n)) for n in numbers if 0 <= int(n) <= 127)
        except:
            return None
    
    @staticmethod
    def extract_uuid(data):
        pattern = r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}'
        matches = re.findall(pattern, data, re.IGNORECASE)
        return matches if matches else None
    
    @staticmethod
    def detect_md5(data):
        pattern = r'\b[a-f0-9]{32}\b'
        matches = re.findall(pattern, data, re.IGNORECASE)
        return matches if matches else None
