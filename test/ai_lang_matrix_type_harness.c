#include <stdbool.h>
bool check_matrix_type(int rows, int cols) {
    return rows > 0 && cols > 0;
}
int main(void) {
    if (!check_matrix_type(2, 3)) return 1;
    if (check_matrix_type(0, 4)) return 1;
    return 0;
}
