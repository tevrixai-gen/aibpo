import re


class PiiMaskingService:

    @staticmethod
    def mask_phone_numbers(text: str):
        return re.sub(r"\b\d{10}\b", "XXXXXXXXXX", text)

    @staticmethod
    def mask_email(text: str):
        return re.sub(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", "masked@email.com", text)

    @classmethod
    def mask(cls, text: str):
        text = cls.mask_phone_numbers(text)
        text = cls.mask_email(text)
        return text