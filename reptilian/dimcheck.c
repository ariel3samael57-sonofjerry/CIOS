/* freestanding C11 */
enum Unit { U_NONE=0, U_MASS, U_LENGTH, U_TIME };
int dim_check(enum Unit a, enum Unit b) { return a == b; }
