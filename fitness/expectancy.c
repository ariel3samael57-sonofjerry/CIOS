static double paper_expectancy(double wr, double aw, double al, double comm) {
    double net_win = aw - comm;
    double net_loss = al + comm;
    return wr * net_win - (1.0 - wr) * net_loss;
}
