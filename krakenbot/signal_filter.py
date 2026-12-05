import datetime
import pytz

def filter_entry_signal(signal):
    et = pytz.timezone('US/Eastern')
    hour = datetime.datetime.now(et).hour
    if 12 <= hour < 20:
        return None
    return signal
