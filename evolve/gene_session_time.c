int gene_session_time_filter(int hour) {
    if (hour < 0 || hour > 23) return 0;
    return (hour >= 9 && hour <= 17) ? 1 : -1;
}
