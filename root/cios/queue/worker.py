import subprocess

def harden_worker_push(branch):
    # Fetch origin before pushing
    subprocess.run(['git', 'fetch', 'origin'])

    try:
        # Attempt to push directly
        subprocess.check_output(['git', 'push', 'origin', branch])
    except subprocess.CalledProcessError as e:
        # Check if the failure was due to a non-fast-forward merge
        output = e.output.decode('utf-8')
        if 'non-fast-forward' in output:
            # Try rebasing onto origin/<branch>
            subprocess.run(['git', 'rebase', 'origin/' + branch])
            # Retry the push
            subprocess.check_output(['git', 'push', 'origin', branch])
        else:
            raise e

    # If still fails after retries, force-push with lease
    try:
        subprocess.check_output(['git', 'push', '--force-with-lease', 'origin', branch])
    except subprocess.CalledProcessError as e:
        print(f"Push failed: {e}")
        raise e

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Usage: python worker.py <branch>")
        sys.exit(1)
    harden_worker_push(sys.argv[1])
