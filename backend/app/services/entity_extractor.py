import re

class EntityExtractor:
    """
    Structured Data Extraction.
    Pulls concrete business data from the conversational transcript without relying on heavy LLMs.
    """
    def extract(self, text: str) -> dict:
        entities = {
            "budget": self.extract_budget(text),
            "location": self.extract_location(text),
            "intent": self.extract_intent(text),
            "name": self.extract_name(text)
        }
        return {k: v for k, v in entities.items() if v is not None}

    def extract_budget(self, text: str):
        match = re.search(r'(\d+\s?(lakhs?|k|thousand|million|crores?))', text.lower())
        return match.group(0) if match else None

    def extract_location(self, text: str):
        keywords = ["hyderabad", "mumbai", "delhi", "vizag", "bangalore", "pune", "chennai"]
        for k in keywords:
            if k in text.lower():
                return k
        return None

    def extract_intent(self, text: str):
        text_lower = text.lower()
        if "buy" in text_lower or "purchase" in text_lower:
            return "buy"
        if "rent" in text_lower or "lease" in text_lower:
            return "rent"
        if "price" in text_lower or "cost" in text_lower:
            return "pricing"
        return "general"

    def extract_name(self, text: str):
        match = re.search(r"(?:my name is|i am|this is) (\w+)", text.lower())
        return match.group(1) if match else None
