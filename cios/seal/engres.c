#include <stdint.h>

static const struct { const char *u; double v; } tbl[] = {
	{"c", 299792458.0}, {"G", 6.67430e-11}, {"h", 6.62607015e-34},
	{"k", 1.380649e-23}, {"e", 1.602176634e-19}, {0, 0.0}
};

double seal_const(const char *unit) {
	for (int i=0; tbl[i].u; i++) if (__builtin_strcmp(unit, tbl[i].u)==0) return tbl[i].v;
	return 0.0;
}
