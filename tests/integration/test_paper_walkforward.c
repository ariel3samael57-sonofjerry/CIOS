#include <assert.h>
#include <stdio.h>

static int aggregate_walkforward(int *results, int n) {
    int sum = 0;
    for (int i = 0; i < n; i++) sum += results[i];
    return sum / n;
}

int main(void) {
    int paper_results[] = {42, 43, 41};
    int agg = aggregate_walkforward(paper_results, 3);
    assert(agg == 42);
    puts("paper walk-forward aggregation: OK");
    return 0;
}
