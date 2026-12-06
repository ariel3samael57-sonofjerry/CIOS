#include "typechecker.h"

int check_units(type_t a, type_t b) {
	if (a.unit != b.unit) return 0;
	return 1;
}
