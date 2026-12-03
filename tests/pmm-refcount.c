#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>

void test_pmm_refcount() {
    // Mock PMM initialization
    void* mock_pmm = malloc(1024);
    assert(mock_pmm != NULL);

    // Allocate a page
    void* page = pmm_alloc_page();
    assert(page != NULL);

    // Reference count should be 1 initially
    assert(pmm_get_refcount(page) == 1);

    // Duplicate the page
    void* duplicate_page = pmm_duplicate_page(page);
    assert(duplicate_page != NULL);

    // Reference count should be 2 now
    assert(pmm_get_refcount(page) == 2);
    assert(pmm_get_refcount(duplicate_page) == 2);

    // Free one reference
    pmm_free_page(page);
    assert(pmm_get_refcount(duplicate_page) == 1);

    // Free the last reference
    pmm_free_page(duplicate_page);
    assert(pmm_get_refcount(duplicate_page) == 0);

    // Clean up
    free(mock_pmm);
}

int main() {
    test_pmm_refcount();
    printf("PMM Refcount Test Passed\n");
    return 0;
}
