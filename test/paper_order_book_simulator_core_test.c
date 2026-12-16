#include <assert.h>
#include "paper_order_book_simulator_core.h"

int main(void) {
    order_book_t book;
    paper_order_book_init(&book);
    assert(paper_order_book_place(&book, 100, 10, 1) == 0);
    assert(paper_order_book_match(&book) == 0);
    paper_order_book_free(&book);
    return 0;
}
