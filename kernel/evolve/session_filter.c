int cios_session_filter(int hour_utc) {
    if (hour_utc >= 0 && hour_utc < 8) return 1;  /* Asian */
    if (hour_utc >= 7 && hour_utc < 16) return 2; /* European */
    if (hour_utc >= 13 && hour_utc < 22) return 3; /* US */
    return 0;
}
