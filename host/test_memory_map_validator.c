#include <stdbool.h>
#include <stddef.h>

bool validate_memory_map(void);

int main(void) {
    if (!validate_memory_map()) return 1;
    return 0;
}
