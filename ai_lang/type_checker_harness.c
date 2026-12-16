#include <stdbool.h>
bool type_check_basic(int t) { return t > 0; }
int main(void) { return type_check_basic(1) ? 0 : 1; }
