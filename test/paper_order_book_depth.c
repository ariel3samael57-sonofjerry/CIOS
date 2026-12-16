#include <assert.h>
#include "paper_order_book.h"

int main(void) {
    order_book_t book = {0};
    paper_order_book_init(&book);
    paper_order_book_add(&book, 100.0, 5, 1);
    paper_order_book_add(&book, 101.0, 3, 1);
    assert(paper_order_book_depth(&book, 0) == 8);
    assert(paper_order_book_depth(&book, 100.5) == 3);
    paper_order_book_clear(&book);
    assert(paper_order_book_depth(&book, 0) == 0);
    return 0;
}
