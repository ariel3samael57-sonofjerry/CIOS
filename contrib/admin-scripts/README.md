# Admin scripts

Proposed repo path: `contrib/admin-scripts/`. This fills the placeholder that `contrib/README.md` describes.

Sources:
- `ec2/`: Drive 1 `Amazon EC2/admin-scripts/`.
- `linux/lnx_sys_mait.py`: Drive 1 `bots/`.

None of this is part of the kernel build.

| File | What it does |
|---|---|
| ec2/aws-cleanup-dry-run.sh | Lists unattached EBS volumes and snapshots older than 90 days. Delete commands stay commented out. |
| ec2/backup-dir.sh | Tarball of /var/www into /var/backups, keeping 7 days |
| ec2/check-service.sh | Shows whether httpd is active and port 80 is listening |
| ec2/health-snapshot.sh | Writes a one-file health report (uptime, memory, disk, top processes) |
| ec2/monitor-disk-inode.sh | Mails an alert when disk or inode use passes 90 %. The addresses are example.com placeholders. |
| ec2/snapshot-etc.sh | Dated tarball of /etc |
| ec2/universal-update.sh | Package update through dnf, yum or apt-get |
| ec2/update-ssh-sg.sh | Moves the SSH (22) security-group rule to your current IP. `SG_ID` is the placeholder `sg-xxxxxxxx`. |
| ec2/why-slow.sh | Quick load, memory and IO triage |
| ec2/cloud-config.lamp.yaml | cloud-init user data for a LAMP stack |
| linux/lnx_sys_mait.py | VPS maintenance: updates, log rotation, temp cleanup, disk check, service restarts |

Changes from the Drive copies:
- CRLF line endings were converted to LF, and missing final newlines were added.
- In `cloud-config`, `#cloud-config` was moved to the first line, as cloud-init requires. The original had prose above it.
- `php8.1-mysqld` was corrected to `php8.1-mysqlnd`.
- The public `phpinfo.php` line is commented out.

All `.sh` files pass `bash -n`.

Not imported: `Key Reminders for EC2.txt`. It is a personal notes file, not code, and it was not downloaded.
