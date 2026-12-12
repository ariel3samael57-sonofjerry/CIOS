def cmf(high, low, close, volume, period=20):
    mf = ((close - low) - (high - close)) / (high - low) * volume
    cmf_val = mf.rolling(period).sum() / volume.rolling(period).sum()
    return cmf_val

def add_cmf(df):
    df['cmf'] = cmf(df['high'], df['low'], df['close'], df['volume'])
    return df
