/* paper-only Ichimoku stub */
int ichimoku_paper_filter(void) {
	return 1; /* allow in paper regime */
    if (price < tenkan && price < kijun) return -1;
}
