double tx_cost_model(double vol, double slip) {
    if (vol <= 0.0) return 0.0;
    return vol * slip * 0.0005 + vol * 0.0001;
}
