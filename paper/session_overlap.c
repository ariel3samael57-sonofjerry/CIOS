int paper_session_overlap(int hour_utc) {
    if (hour_utc >= 13 && hour_utc < 17) return 1; /* London-NY */
    if (hour_utc >= 0 && hour_utc < 9) return 1;  /* Asian */
    if (hour_utc >= 8 && hour_utc < 17) return 1; /* London */
    if (hour_utc >= 13 && hour_utc < 22) return 1; /* NY */
    return 0;
}
