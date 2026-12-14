#include <assert.h>
#include <stdio.h>

int aggregate_signal(int tf1, int tf2, int tf3) {
    int sum = tf1 + tf2 + tf3;
    return (sum > 0) ? 1 : (sum < 0) ? -1 : 0;
}

int main(void) {
    assert(aggregate_signal(1, 1, 1) == 1);
    assert(aggregate_signal(-1, -1, -1) == -1);
    assert(aggregate_signal(1, -1, 0) == 0);
    assert(aggregate_signal(0, 0, 0) == 0);
    printf("krakenbot_multi_timeframe_test: all passed\n");
    return 0;
}
