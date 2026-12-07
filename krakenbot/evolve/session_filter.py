def session_of(hour_utc):
    if not 0 <= hour_utc <= 23:
        raise ValueError
    if 0 <= hour_utc <= 7: return 'asian'
    if 8 <= hour_utc <= 12: return 'london'
    if 13 <= hour_utc <= 16: return 'overlap'
    if 17 <= hour_utc <= 20: return 'ny'
    return 'asian'

def in_session(hour, allowed):
    if hour < 0 or hour > 23: raise ValueError
    return session_of(hour) in allowed

if __name__ == '__main__':
    v = {0:'asian',9:'london',14:'overlap',18:'ny',22:'asian'}
    for h,s in v.items(): assert session_of(h) == s
    for h in [0,7,8,12,13,16,17,20,21,23]: assert session_of(h)
    try: session_of(24); assert False
    except ValueError: pass
    try: session_of(-1); assert False
    except ValueError: pass
    print('PASS')
