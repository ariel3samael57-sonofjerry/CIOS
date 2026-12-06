double paper_evolve_fitness(double ret[], int n, double max_dd) {
    double base = 0.0;
    for (int i = 0; i < n; i++) base += ret[i];
    return base - 0.5 * max_dd;
}
double paper_fitness(double base, double turnover) {
    const double penalty = 0.05 * turnover;
    return base - penalty;
}

double profit_factor(double gross_profit, double gross_loss) {
    return gross_loss > 0 ? gross_profit / gross_loss : 0.0;
}

double expectancy(double win_rate, double avg_win, double loss_rate, double avg_loss) {
    return (win_rate * avg_win) - (loss_rate * avg_loss);
}
