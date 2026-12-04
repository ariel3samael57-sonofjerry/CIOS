int run_one(job_t *j) {
  if (skipped_reviews(j) || skipped_ram(j) || skipped_policy(j)) {
    release_claim(j);
    return 0;
  }
  if (!atomic_mkdir_worktree(j)) return EEXIST;
  /* ... */
}
