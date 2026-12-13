from cryptography.fernet import Fernet

from app.core.config import settings

key = settings.fernet_key
f = Fernet(key)


def encrypt(data: str) -> str:
    plain_text = data.encode()
    encrypt_text = f.encrypt(plain_text).decode()
    return encrypt_text


def decrypt(data: str) -> str:
    encrypted_text = data.encode()
    decrypt_text = f.decrypt(encrypted_text).decode()
    return decrypt_text
