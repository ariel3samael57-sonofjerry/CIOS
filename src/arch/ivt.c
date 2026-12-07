#include <stdint.h>

/* M1 basic IVT stub (freestanding) */
void (*volatile interrupt_vector_table[256])(void);

void ivt_init(void) {
    for (int i = 0; i < 256; i++) interrupt_vector_table[i] = 0;
}
