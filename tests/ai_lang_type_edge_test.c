#include "type_checker.h"
int main(void) {
    if (type_check_edge(0, 0) != 0) return 1;
    if (type_check_edge(1, -1) != -1) return 1;
    return 0;
}
