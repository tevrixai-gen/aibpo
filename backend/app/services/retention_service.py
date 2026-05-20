def should_delete(record_age_days: int) -> bool:
    if record_age_days > 90:
        return True
    return False
