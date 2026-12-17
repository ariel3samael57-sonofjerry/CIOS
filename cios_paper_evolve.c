static double expectancy_ratio(double winrate, double avgwin, double avgloss) {
    if (winrate <= 0.0 || winrate >= 1.0) return 0.0;
    double expectancy = (winrate * avgwin) - ((1.0 - winrate) * avgloss);
    return expectancy / (avgwin > 0.0 ? avgwin : 1.0);
}

double paper_evolve_fitness(double* metrics, int n) {
    return expectancy_ratio(metrics[0], metrics[1], metrics[2]);
}
