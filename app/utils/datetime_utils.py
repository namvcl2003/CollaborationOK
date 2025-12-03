from datetime import datetime
from zoneinfo import ZoneInfo
from app.config import settings

def get_current_time():
    """Get current time in Vietnam timezone (UTC+7)"""
    return datetime.now(ZoneInfo(settings.TIMEZONE))

def utc_to_vietnam(utc_time):
    """Convert UTC datetime to Vietnam timezone"""
    if utc_time is None:
        return None
    if utc_time.tzinfo is None:
        # If naive datetime, assume it's UTC
        utc_time = utc_time.replace(tzinfo=ZoneInfo('UTC'))
    return utc_time.astimezone(ZoneInfo(settings.TIMEZONE))

def vietnam_now():
    """Alias for get_current_time() - get current Vietnam time"""
    return get_current_time()
