#include "skynet_memory.h"
#include <assert.h>

int main(void) {
    /* Initialize the memory subsystem */
    skynet_mem_init();

    /* Simple allocation / free cycle */
    void *ptr = skynet_malloc(128);
    assert(ptr != NULL);
    skynet_free(ptr);

    /* Verify that no leaks are reported */
    int leaks = skynet_mem_check_leaks();
    assert(leaks == 0);

    /* Clean up the memory subsystem */
    skynet_mem_cleanup();

    return 0;
}

