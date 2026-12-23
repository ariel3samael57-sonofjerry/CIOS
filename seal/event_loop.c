/*
 * Simple event loop skeleton for SEAL stdlib
 */

#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

typedef struct {
    int fd;
    void (*handler)(int);
} EventSource;

void event_loop(EventSource sources[], size_t count) {
    while (1) {
        // Poll for events
        for (size_t i = 0; i < count; ++i) {
            if (/* check for event on sources[i].fd */) {
                sources[i].handler(sources[i].fd);
            }
        }
        sleep(1); // Sleep briefly to avoid busy-waiting
    }
}

void handle_event(int fd) {
    printf("Event on FD %d\n", fd);
}

int main() {
    EventSource sources[] = {
        { STDIN_FILENO, handle_event },
        { STDOUT_FILENO, handle_event }
    };
    event_loop(sources, sizeof(sources) / sizeof(sources[0]));
    return 0;
}
