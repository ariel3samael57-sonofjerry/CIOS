#include <stdbool.h>

bool validate_memory_map(void) {
    /* static sweep: check kernel map bounds */
    extern char _start[], _end[];
    return (_end > _start);
}
