## SEC-LOG1R2 live repair

Diagnose on Contabo: rsyslogd -N1, ldd /usr/sbin/rsyslogd, journalctl -b -u rsyslog shows SEGV in libfastjson. apt policy confirms mismatch. Reinstall libfastjson4 rsyslog. systemctl reset-failed rsyslog; systemctl restart rsyslog. Verify: systemctl is-active rsyslog reports active. /var/log/auth.log mtime updates with new sshd line. ss -tlnp confirms mesh sshd only. ufw DENY 77.239.124.142 intact. No reboot needed. Host gate passed.
