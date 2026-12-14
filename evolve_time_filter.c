int evolve_session_time_filter(int is_paper, long session_start) {
    if (!is_paper) return 0;
    if (session_start <= 0) return 0;
    return 1;
}
