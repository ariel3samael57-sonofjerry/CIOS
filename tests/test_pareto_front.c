#include <stdbool.h>

bool dominates(int a1, int a2, int b1, int b2) {
    return (a1 <= b1 && a2 <= b2) && (a1 < b1 || a2 < b2);
}

int main(void) {
    if (!dominates(1,2,3,4)) return 1;
    if (dominates(3,4,1,2)) return 1;
    if (!dominates(1,1,2,2)) return 1;
    if (dominates(2,2,1,1)) return 1;
    return 0;
}
