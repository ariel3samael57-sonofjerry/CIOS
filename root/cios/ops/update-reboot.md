## UPD-1 update-reboot

Daily systemd timer runs apt update; lists upgradables; dist-upgrade only for kernel/security. On /var/run/reboot-required: snapshot jobs to pre-reboot-jobs.json; wait 5min for finish; check leases; pause lanes; reboot via systemctl. Post-boot: verify kernel, clear flag, mesh sshd, services, jobs recovered; log + tg digest. Max 2 attempts; alert on fail. Gate always; no reboot absent flag. Dry-run logs gate only.
