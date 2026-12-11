#include <stdbool.h>

bool mtf_confirm(int tf1_sig, int tf2_sig, int tf3_sig) {
    if (tf1_sig == 0) return false;
    if (tf2_sig != tf1_sig) return false;
    if (tf3_sig != tf1_sig) return false;
    return true;
}
