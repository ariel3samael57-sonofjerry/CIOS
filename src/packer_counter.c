#include <stdint.h>

typedef struct {
    uint64_t batch_count;
} PackerCounter;

void init_packer_counter(PackerCounter *counter) {
    counter->batch_count = 0;
}

void increment_batch_counter(PackerCounter *counter) {
    counter->batch_count++;
}

uint64_t get_batch_counter(const PackerCounter *counter) {
    return counter->batch_count;
}

int main() {
    PackerCounter counter;
    init_packer_counter(&counter);
    increment_batch_counter(&counter);
    printf("Batch count: %lu\n", get_batch_counter(&counter));
    return 0;
}

