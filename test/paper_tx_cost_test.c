#include <assert.h>

static int paper_tx_cost(int n) { return n * 21; }

int main(void) {
	assert(paper_tx_cost(0) == 0);
	assert(paper_tx_cost(1) == 21);
	assert(paper_tx_cost(3) == 63);
	return 0;
}
