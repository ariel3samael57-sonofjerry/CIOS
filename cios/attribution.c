#include <stdint.h>
#include <stddef.h>

typedef struct {
    double pnl;
    double signal;
    double sizing;
    double timing;
    double slippage;
} TradeAttribution;

typedef struct {
    double entry_price;
    double exit_price;
    double quantity;
    double expected_signal;
    double actual_signal;
    double expected_size;
    double actual_size;
    double expected_timing;
    double actual_timing;
    double expected_slippage;
    double actual_slippage;
} TradeData;

TradeAttribution attribute_trade(const TradeData *trade) {
    TradeAttribution attr;
    double gross_pnl = (trade->exit_price - trade->entry_price) * trade->quantity;
    
    attr.pnl = gross_pnl;
    attr.signal = (trade->actual_signal - trade->expected_signal) * trade->quantity;
    attr.sizing = (trade->actual_size - trade->expected_size) * (trade->exit_price - trade->entry_price);
    attr.timing = (trade->actual_timing - trade->expected_timing) * trade->quantity;
    attr.slippage = (trade->actual_slippage - trade->expected_slippage) * trade->quantity;
    
    return attr;
}

void aggregate_attribution(const TradeAttribution *trades, size_t count, TradeAttribution *total) {
    total->pnl = 0.0;
    total->signal = 0.0;
    total->sizing = 0.0;
    total->timing = 0.0;
    total->slippage = 0.0;
    
    for (size_t i = 0; i < count; i++) {
        total->pnl += trades[i].pnl;
        total->signal += trades[i].signal;
        total->sizing += trades[i].sizing;
        total->timing += trades[i].timing;
        total->slippage += trades[i].slippage;
    }
}
