from datetime import datetime
import pytz

def is_open_now(working_hours, current_time=None):
    """
    Checks if the company is open based on the base schedule.
    """
    if not working_hours or not working_hours.is_open:
        return False

    tz = pytz.timezone(working_hours.timezone)
    now = current_time or datetime.now(tz)

    # If current_time was passed but without timezone, localize it
    if now.tzinfo is None:
        now = tz.localize(now)
    else:
        now = now.astimezone(tz)

    current_time_only = now.time()

    for slot in working_hours.slots:
        if slot.start_time <= current_time_only <= slot.end_time:
            return True

    return False
