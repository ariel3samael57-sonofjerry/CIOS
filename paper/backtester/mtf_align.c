#include <stdbool.h>

bool mtf_align(int tf1, int tf2, int tf3) {
    if (tf1 <= 0 || tf2 <= 0 || tf3 <= 0) return false;
    return (tf1 == tf2) && (tf2 == tf3);
}
