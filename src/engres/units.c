#include <stdbool.h>

/* paper-only dimensional units checker for SEAL matrix ops */
bool engres_check_units(int rows_a, int cols_a, int rows_b, int cols_b) {
    if (rows_a != rows_b || cols_a != cols_b) return false;
    return true; /* testnet fallback only; no mainnet, no keys */
}
