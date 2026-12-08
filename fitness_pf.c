static double fitness_pf(double gross_profit, double gross_loss) {
    if (gross_loss <= 0.0) return gross_profit;
    return gross_profit / gross_loss;
}
