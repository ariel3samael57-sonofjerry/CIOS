double order_book_imbalance(double bid_vol, double ask_vol) {
    if (bid_vol + ask_vol == 0) return 0.0;
    return (bid_vol - ask_vol) / (bid_vol + ask_vol);
}
