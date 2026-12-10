int cios_fitness_loss_streak(int streak, int max_allowed) {
    if (streak > max_allowed) return 0;
    return 1;
}
