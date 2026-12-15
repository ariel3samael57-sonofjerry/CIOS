#include <stdbool.h>

bool kraken_confluence_check(int tf1, int tf2, int tf3) {
    return (tf1 > 0) && (tf2 > 0) && (tf3 > 0) && ((tf1 + tf2 + tf3) > 2);
}

int paper_kraken_confluence_suite(void) {
    if (!kraken_confluence_check(1, 1, 1)) return 1;
    if (kraken_confluence_check(0, 1, 1)) return 2;
    if (kraken_confluence_check(1, 0, 1)) return 3;
    return 0;
}
