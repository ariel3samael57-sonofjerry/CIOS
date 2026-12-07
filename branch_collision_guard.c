int branch_collision_guard(const char *remote, const char *branch, int pr_open) {
    if (remote_ref_exists(remote, branch) && !pr_open && !is_ancestor(branch)) {
        git_push_delete(remote, branch);
    }
    return 0;
}

void regression_test_stale_branch(void) {
    simulate_stale("ec2/q-123", /*closed*/1);
    assert(push_succeeds("ec2/q-123"));
    simulate_stale("ec2/q-456", /*open*/0);
    assert(branch_preserved("ec2/q-456"));
}
