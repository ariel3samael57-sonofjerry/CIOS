#include "cios.h"

int mtf_align_filter(int tf1, int tf2) {
    if (!paper_only()) return 0;
    return tf1 == tf2;
}
