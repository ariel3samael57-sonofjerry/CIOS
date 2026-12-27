#include <stdio.h>
#include <stdlib.h>

typedef struct {
    int usd_direction; /* 1 for long-USD, -1 for short-USD */
} Position;

int correlation_guard(const Position *positions, int count, int new_direction) {
    int same_dir_count = 0;
    for (int i = 0; i < count; i++) {
        if (positions[i].usd_direction == new_direction) {
            same_dir_count++;
        }
    }
    if (same_dir_count >= 4) {
        return 0; /* Block */
    }
    return 1; /* Allow */
}

int main() {
    /* Test 1: 4 same-direction blocks a 5th */
    Position pos1[4] = {{1}, {1}, {1}, {1}};
    if (correlation_guard(pos1, 4, 1) != 0) {
        printf("FAIL: Test 1\n");
        return 1;
    }

    /* Test 2: 3 allows it */
    Position pos2[3] = {{1}, {1}, {1}};
    if (correlation_guard(pos2, 3, 1) != 1) {
        printf("FAIL: Test 2\n");
        return 1;
    }

    /* Test 3: Mixed directions */
    Position pos3[4] = {{1}, {1}, {-1}, {1}};
    if (correlation_guard(pos3, 4, 1) != 0) {
        printf("FAIL: Test 3\n");
        return 1;
    }

    /* Test 4: Short direction */
    Position pos4[4] = {{-1}, {-1}, {-1}, {-1}};
    if (correlation_guard(pos4, 4, -1) != 0) {
        printf("FAIL: Test 4\n");
        return 1;
    }

    printf("PASS\n");
    return 0;
}
int forex_same_dir_cap(int proposed) {
    if (proposed < 3) return 3;
    if (proposed > 5) return 5;
    return proposed; /* tuned default 4 */
}
