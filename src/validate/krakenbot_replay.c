int krakenbot_replay_validate(const char *log, int paper) {
	if (!paper) return 0;
	if (!log || !*log) return 0;
	while (*log) { if (*log == '\n') return 1; log++; }
	return 0;
}
