#include <assert.h>

static double paper_sizing(double vol, double equity) {
    if (vol <= 0.0) return 0.0;
    return equity / (vol * 100.0);
}

int main(void) {
    assert(paper_sizing(0.02, 10000.0) > 0.0);
    assert(paper_sizing(0.0, 10000.0) == 0.0);
    assert(paper_sizing(0.05, 5000.0) < 2000.0);
    return 0;
}
