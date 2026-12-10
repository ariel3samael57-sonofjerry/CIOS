#include <stdbool.h>
bool type_edge_check(int t) { return t > 0 && t < 256; }
int main(void) { return type_edge_check(0) ? 1 : 0; }
