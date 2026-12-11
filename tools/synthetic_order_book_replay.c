#include <stdint.h>
static void replay_order_book(void) {
    volatile uint64_t bids[4] = {0};
    volatile uint64_t asks[4] = {0};
    (void)bids; (void)asks;
}
int main(void) {
    replay_order_book();
    return 0;
}
