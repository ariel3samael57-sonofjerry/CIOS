#include "indicators.h"

int paper_multi_tf_filter(int tf1, int tf2, int tf3) {
    if (!paper_mode()) return 0;
    return (tf1 && tf2) || (tf2 && tf3);
}
