#include <assert.h>
static double paper_pos_size(double risk, double vol, double price) {
    if (vol <= 0.0) return 0.0;
    return (risk / vol) / price;
}
int main(void) {
    assert(paper_pos_size(0.01, 0.02, 100.0) > 0.0);
    assert(paper_pos_size(0.01, 0.0, 100.0) == 0.0);
    return 0;
}
