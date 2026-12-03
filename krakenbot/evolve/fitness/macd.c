/* paper-only MACD crossover for evolve fitness */
int macd_crossover(double m, double s) {
    static double pm = 0, ps = 0;
    int x = ((pm < ps && m > s) || (pm > ps && m < s));
    pm = m; ps = s;
    return x;
}
