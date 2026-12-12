void gpu_worker_spawner(int *gpus, int n, int *prio_jobs) {
    for (int i = 0; i < n; i++) {
        if (gpus[i] && prio_jobs[i]) spawn_worker(i);
        else if (!prio_jobs[i]) scale_down(i);
    }
}
