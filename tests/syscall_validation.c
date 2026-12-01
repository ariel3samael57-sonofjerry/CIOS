#include <stdio.h>
#include <stdlib.h>
#include <assert.h>

// Mock syscall functions to validate arguments
int mock_skynet_send(int dest, const char *msg) {
    if (dest < 0 || msg == NULL) {
        return -1;
    }
    // Simulate successful send
    return 0;
}

void test_skynet_send() {
    assert(mock_skynet_send(1, "Hello") == 0);
    assert(mock_skynet_send(-1, "Hello") == -1);
    assert(mock_skynet_send(1, NULL) == -1);
    printf("All tests passed!\n");
}

int main() {
    test_skynet_send();
    return 0;
}

