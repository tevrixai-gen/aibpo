from cryptography.fernet import Fernet
from app.core.config import settings


class CredentialEncryptionService:

    @staticmethod
    def encrypt(value: str) -> str:
        cipher = Fernet(settings.ENCRYPTION_KEY)
        return cipher.encrypt(value.encode()).decode()

    @staticmethod
    def decrypt(value: str) -> str:
        cipher = Fernet(settings.ENCRYPTION_KEY)
        return cipher.decrypt(value.encode()).decode()