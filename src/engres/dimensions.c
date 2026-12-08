/* Minimal dimensional analysis parser for ENGRES stdlib.
 * Supports a limited set of units required by the test suite:
 *   m, km, s, h, kg, N (newton)
 * Handles multiplication, division and integer exponents.
 * Produces a 7‑element dimension vector (L,M,T,I,Θ,N,J) and a scale factor.
 */

/* Dimension indices */
enum { DIM_L=0, DIM_M, DIM_T, DIM_I, DIM_THETA, DIM_N, DIM_J, DIM_COUNT };

/* Simple string utilities (freestanding safe) */
static int str_eq(const char *a, const char *b) {
    while (*a && *b) {
        if (*a != *b) return 0;
        a++; b++;
    }
    return *a == *b;
}

static int is_digit(char c) { return c >= '0' && c <= '9'; }

/* Integer power for double base */
static double ipow(double base, int exp) {
    double res = 1.0;
    int e = exp >= 0 ? exp : -exp;
    while (e) {
        if (e & 1) res *= base;
        base *= base;
        e >>= 1;
    }
    return exp >= 0 ? res : 1.0 / res;
}

/* Unit definition */
struct unit_def {
    const char *name;
    int dim[DIM_COUNT];
    double scale;   /* scale to base SI unit */
};

static const struct unit_def unit_table[] = {
    { "m",  {1,0,0,0,0,0,0}, 1.0 },
    { "km", {1,0,0,0,0,0,0}, 1000.0 },
    { "s",  {0,0,1,0,0,0,0}, 1.0 },
    { "h",  {0,0,1,0,0,0,0}, 3600.0 },
    { "kg", {0,1,0,0,0,0,0}, 1.0 },
    { "N",  {1,1,-2,0,0,0,0}, 1.0 } /* newton = kg·m·s⁻² */
};

/* Look up a unit token; returns pointer or NULL */
static const struct unit_def *lookup_unit(const char *tok) {
    for (size_t i = 0; i < sizeof(unit_table)/sizeof(unit_table[0]); ++i) {
        if (str_eq(tok, unit_table[i].name))
            return &unit_table[i];
    }
    return 0;
}
