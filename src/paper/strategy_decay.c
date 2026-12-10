#include <stdbool.h>

struct decay_state {
    double sum;
    int count;
};

static struct decay_state st = {0};

bool strategy_decay_update(double perf, double threshold) {
    st.sum += perf;
    st.count++;
    double avg = st.sum / st.count;
    return avg < threshold;
}
