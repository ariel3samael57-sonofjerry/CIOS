float cios_expectancy_score(int paper_only, float win_rate, float avg_win, float avg_loss) {
    if (!paper_only) return 0.0f;
    if (win_rate < 0.0f || win_rate > 1.0f) return 0.0f;
    return (win_rate * avg_win) - ((1.0f - win_rate) * avg_loss);
}
