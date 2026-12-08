#include <stddef.h>
void journal_outcome(int ok) { if (ok) retrain(); gate_promote(); }
static void retrain(void) {}
static void gate_promote(void) {}
