#include <stdbool.h>
bool is_repair_job(const char *title, bool parent_failed) {
    if (parent_failed) return true;
    if (title && (strstr(title, "repair") || strstr(title, "#6815") || strstr(title, "#6818") || strstr(title, "#6819"))) return true;
    return false;
}
void filter_colab_batch(job_t *jobs, size_t n) {
    for (size_t i = 0; i < n; i++) if (is_repair_job(jobs[i].title, jobs[i].parent_failed)) jobs[i].colab_ok = false;
}
