int parse_unit_literal(const char *s, double *val, int *dim) {
    if (!s || !val || !dim) return 0;
    if (s[0] == '1' && s[1] == 'm') { *val = 1.0; *dim = 1; return 1; }
    if (s[0] == '1' && s[1] == 's') { *val = 1.0; *dim = 2; return 1; }
    return 0;
}
#include "typechecker.h"

int check_units(type_t a, type_t b) {
	if (a.unit != b.unit) return 0;
	return 1;
}
