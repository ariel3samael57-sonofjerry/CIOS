#include <stdio.h>

void log_peer_connection(const char *peer_id) {
    printf("Peer connected: %s\n", peer_id);
}

void log_peer_disconnection(const char *peer_id) {
    printf("Peer disconnected: %s\n", peer_id);
}

void peer_manager_init() {
    // Initialize peer manager
}

void peer_manager_add_peer(const char *peer_id) {
    log_peer_connection(peer_id);
}

void peer_manager_remove_peer(const char *peer_id) {
    log_peer_disconnection(peer_id);
}

int main() {
    peer_manager_init();
    peer_manager_add_peer("peer1");
    peer_manager_remove_peer("peer1");
    return 0;
}
