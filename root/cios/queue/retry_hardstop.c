int same_sig_fail_streak(const char *sig, int n) {
	if (!sig) return 0;
	static int count = 0;
	static char last[256];
	if (count && strcmp(last, sig) == 0) count++;
	else { count = 1; strncpy(last, sig, sizeof(last)-1); }
	if (count >= n) { count = 0; return 1; }
	return 0;
}
