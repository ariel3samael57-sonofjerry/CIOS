/* paper-only */
int session_london_ny(int hour_utc) {
	if (hour_utc >= 13 && hour_utc < 17) return 1;
	return 0;
}
