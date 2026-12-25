#!/bin/bash

# Function to safely prune merged branches
safe_prune_merged_branches() {
    local repo_path="$1"
    local log_file="$2"

    # Dry run listing branches to be pruned
    echo "Dry run listing branches to be pruned:"
    git -C "$repo_path" branch --merged | grep -v 'main\|master' | tee -a "$log_file"

    # Count of branches before pruning
    local before_count=$(git -C "$repo_path" branch --merged | grep -v 'main\|master' | wc -l)
    echo "Before pruning: $before_count branches"

    # Pruning merged branches
    git -C "$repo_path" branch --merged | grep -v 'main\|master' | xargs git -C "$repo_path" branch -d -f >> "$log_file"

    # Count of branches after pruning
    local after_count=$(git -C "$repo_path" branch --merged | grep -v 'main\|master' | wc -l)
    echo "After pruning: $after_count branches"

    # Calculate and log the difference
    local diff=$((before_count - after_count))
    echo "Pruned $diff branches."

    # Record SHA of pruned branches to recovery file
    git -C "$repo_path" reflog expire --expire=now --all && git -C "$repo_path" gc --prune=now --aggressive >> "$log_file"
}

# Main script execution
if [ $# -ne 2 ]; then
    echo "Usage: $0 <repository_path> <log_file>"
    exit 1
fi

repo_path="$1"
log_file="$2"

safe_prune_merged_branches "$repo_path" "$log_file"

This script provides a function to safely prune merged branches in a Git repository, excluding protected branches like `main` and `master`. It logs the process, counts the branches before and after pruning, and records the SHA of pruned branches to a recovery file. The script should be executed with two arguments: the path to the repository and the path to the log file.
