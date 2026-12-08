#include "planner.h"

static const char *denylist[] = {
	"reptilian import",
	"reptilian run",
	"live trading",
	"keys/wallets",
	"guard removal",
	"mainnet",
	NULL
};

int planner_denylist_check(const char *topic)
{
	for (const char **p = denylist; *p; p++)
		if (strstr(topic, *p)) return 1;
	return 0;
}
