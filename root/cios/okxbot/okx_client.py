def guard(endpoint, method):
    allow = {"/api/v5/market/tickers","/api/v5/market/ticker","/api/v5/market/candles","/api/v5/public/instruments","/api/v5/account/balance","/api/v5/account/config"}
    if method != "GET" or endpoint not in allow:
        raise GuardViolation("write blocked")
    return True
