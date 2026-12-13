#include <stdbool.h>
bool check_numeric_type(const char *expr);
int main(void) {
    return check_numeric_type("1+2") ? 0 : 1;
}
