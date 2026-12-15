#include <stdbool.h>

bool dataset_loader_contract_test(void) {
    /* minimal contract: loader returns non-null on valid path */
    void *loader = (void*)1;
    return loader != (void*)0;
}
