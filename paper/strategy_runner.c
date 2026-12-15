#include <time.h>

static int in_london_ny(time_t t) {
	struct tm *u = gmtime(&t);
	int h = u->tm_hour;
	return h >= 13 && h < 17;
}

int paper_run_strategy(time_t now) {
	if (!in_london_ny(now))
		return 0;
	return 1;
}
