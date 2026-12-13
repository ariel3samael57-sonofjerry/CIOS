int multi_timeframe_alignment_score(int s, int m, int l) {
    int score = 0;
    if ((s > 0) == (m > 0) && (m > 0) == (l > 0)) score += 1;
    if (s == m && m == l) score += 2;
    return score;
}
