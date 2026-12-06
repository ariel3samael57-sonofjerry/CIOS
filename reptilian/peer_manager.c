#include <stdio.h>

// Local node peer manager stub
void reptilian_peer_manager_init() {
    printf("Local node peer manager initialized.\n");
}

void reptilian_add_peer(const char* peer_id) {
    printf("Adding peer: %s\n", peer_id);
}

void reptilian_remove_peer(const char* peer_id) {
    printf("Removing peer: %s\n", peer_id);
}

void reptilian_list_peers() {
    printf("Listing peers:\n");
    // Add actual logic to list peers here
}

int main() {
    reptilian_peer_manager_init();
    reptilian_add_peer("peer1");
    reptilian_add_peer("peer2");
    reptilian_list_peers();
    reptilian_remove_peer("peer1");
    return 0;
}
