#include <stdbool.h>

bool skynet_lint_numeric(const char *s) {
	if (!s) return false;
	int digits = 0, ops = 0;
	for (const char *p = s; *p; ++p) {
		if (*p >= '0' && *p <= '9') ++digits;
		else if (*p == '+' || *p == '-' || *p == '*' || *p == '/') ++ops;
		else return false;
	}
	return digits > 0 && (ops == 0 || digits > ops);
}
