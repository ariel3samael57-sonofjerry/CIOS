#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double price;
    double qty;
    double fee_bps;
} KrakenPaperOrder;

typedef struct {
    double cash;
    double base;
} KrakenPaperAccount;

static double kraken_taker_fee(double price, double qty, double fee_bps) {
    if (price <= 0.0 || qty <= 0.0 || fee_bps < 0.0) return 0.0;
    return (price * qty) * (fee_bps / 10000.0);
}

bool kraken_paper_buy(KrakenPaperAccount *acc, KrakenPaperOrder *ord) {
    if (!acc || !ord) return false;
    double cost = ord->price * ord->qty;
    double fee = kraken_taker_fee(ord->price, ord->qty, ord->fee_bps);
    double total = cost + fee;
    if (acc->cash < total) return false;
    acc->cash -= total;
    acc->base += ord->qty;
    return true;
}

bool kraken_paper_sell(KrakenPaperAccount *acc, KrakenPaperOrder *ord) {
    if (!acc || !ord) return false;
    if (acc->base < ord->qty) return false;
    double proceeds = ord->price * ord->qty;
    double fee = kraken_taker_fee(ord->price, ord->qty, ord->fee_bps);
    acc->base -= ord->qty;
    acc->cash += (proceeds - fee);
    return true;
}

double kraken_paper_slippage_estimate(double price, double qty, double spread_bps) {
    if (price <= 0.0 || qty <= 0.0 || spread_bps < 0.0) return 0.0;
    return (price * qty) * (spread_bps / 10000.0);
}
