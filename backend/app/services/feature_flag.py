FEATURE_FLAGS = {
    "company_1": ["emotion_detection", "voice_clone"],
    "company_2": ["basic_mode"]
}

def is_enabled(company_id: str, feature: str) -> bool:
    return feature in FEATURE_FLAGS.get(company_id, [])
