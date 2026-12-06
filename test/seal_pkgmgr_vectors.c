/* SEAL pkgmgr edge vectors */
static const struct { const char *name; int expect; } v[] = {
{"empty", 0},
{"dup", -1},
{"overflow", -2},
{"missing_dep", -3},
{0,0}
};
