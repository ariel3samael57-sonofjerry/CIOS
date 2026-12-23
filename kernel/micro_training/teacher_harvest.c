#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint64_t id;
    uint64_t start_time;
    uint64_t end_time;
} Job;

typedef struct {
    uint64_t teacher_id;
    uint64_t shard_id;
    Job jobs[10];
    size_t job_count;
} TeacherShard;

bool add_job(TeacherShard *ts, Job job) {
    if (ts->job_count >= 10) {
        return false;
    }
    ts->jobs[ts->job_count++] = job;
    return true;
}

void process_jobs(TeacherShard *ts) {
    for (size_t i = 0; i < ts->job_count; ++i) {
        // Process each job here
        printf("Processing job %llu\n", ts->jobs[i].id);
    }
}

int main() {
    TeacherShard ts = {0};
    Job job = {1, 1639424400, 1639428000}; // Example job
    add_job(&ts, job);
    process_jobs(&ts);
    return 0;
}
