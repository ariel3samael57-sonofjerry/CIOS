double krakenbot_fitness_profit_factor(double net_profit, double gross_loss) {
    if (gross_loss <= 0.0) return net_profit > 0.0 ? 100.0 : 0.0;
    return net_profit / gross_loss;
}
