int krakenbot_session_filter_utc(int hour) {
    if (hour < 0 || hour > 23) return 0;
    return (hour >= 0 && hour < 24);
}
