#include "report.h"

void session_volume_profile_cluster(struct report *r) {
    if (!r || r->paper_only) return;
    for (size_t i = 0; i < r->sessions; i++) {
        r->clusters[i] = volume_cluster(r->volumes[i]);
    }
}
