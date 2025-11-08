import json
import email
from email import policy
from email.parser import BytesParser

class FileParser:
    @staticmethod
    def parse_txt(file_path):
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    
    @staticmethod
    def parse_json(file_path):
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            data = json.load(f)
            return json.dumps(data, indent=2)
    
    @staticmethod
    def parse_eml(file_path):
        with open(file_path, 'rb') as f:
            msg = BytesParser(policy=policy.default).parse(f)
        
        content_parts = []
        content_parts.append(f"От: {msg.get('From', 'Неизвестно')}")
        content_parts.append(f"Кому: {msg.get('To', 'Неизвестно')}")
        content_parts.append(f"Тема: {msg.get('Subject', 'Без темы')}")
        content_parts.append(f"Дата: {msg.get('Date', 'Неизвестно')}")
        content_parts.append("")
        
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                if content_type == 'text/plain':
                    try:
                        payload = part.get_payload(decode=True)
                        if payload:
                            content_parts.append(payload.decode('utf-8', errors='ignore'))
                    except:
                        pass
                elif content_type == 'text/html':
                    try:
                        payload = part.get_payload(decode=True)
                        if payload:
                            content_parts.append(payload.decode('utf-8', errors='ignore'))
                    except:
                        pass
        else:
            try:
                payload = msg.get_payload(decode=True)
                if payload:
                    content_parts.append(payload.decode('utf-8', errors='ignore'))
            except:
                pass
        
        return '\n'.join(content_parts)
    
    @staticmethod
    def parse_file(file_path):
        if file_path.endswith('.eml'):
            return FileParser.parse_eml(file_path)
        elif file_path.endswith('.json'):
            return FileParser.parse_json(file_path)
        else:
            return FileParser.parse_txt(file_path)
