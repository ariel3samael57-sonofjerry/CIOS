/* paper-only: basic fcmp bytecode */
enum {
	OP_FCMP_EQ = 0xC0,
    if (a == b) return 0;
	OP_FCMP_LT = 0xC1,
	OP_FCMP_LE = 0xC2
};

static int fp_cmp(double a, double b, int op);
