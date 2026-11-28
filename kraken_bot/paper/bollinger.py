import pandas as pd

def compute_bollinger(df: pd.DataFrame, window: int = 20, num_std: float = 2.0) -> pd.DataFrame:
    """
    Compute Bollinger Bands for a given price DataFrame.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame containing at least a 'close' column with price data.
    window : int, optional
        The rolling window size for the moving average and standard deviation. Default is 20.
    num_std : float, optional
        Number of standard deviations to use for the upper and lower bands. Default is 2.0.

    Returns
    -------
    pd.DataFrame
        Original DataFrame with added columns:
        - 'bb_middle': rolling mean
        - 'bb_upper': rolling mean + num_std * rolling std
        - 'bb_lower': rolling mean - num_std * rolling std
    """
    if 'close' not in df.columns:
        raise ValueError("DataFrame must contain a 'close' column")

    rolling_mean = df['close'].rolling(window=window, min_periods=1).mean()
    rolling_std = df['close'].rolling(window=window, min_periods=1).std()

    df['bb_middle'] = rolling_mean
    df['bb_upper'] = rolling_mean + num_std * rolling_std
    df['bb_lower'] = rolling_mean - num_std * rolling_std

    return df

