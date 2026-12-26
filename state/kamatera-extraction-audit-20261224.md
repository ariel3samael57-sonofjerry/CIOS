## Kamatera Final Extraction Audit

Status: Blocked. Kamatera host (195.88.24.195) is unreachable.

Diagnostics:
SSH connection to kamatera failed. Error: Connection timed out.
Disk headroom verification on both hosts could not be completed due to remote unavailability.

Inventory:
No inventory generated. Remote host inaccessible.

Retrieval:
No files retrieved.

Deduplication:
Comparison against /root/cios/state/kamatera-final-backup-20261223.tar.gz not performed.

Risk:
High. Termination deadline is Dec 25 10:00 ET.
Unique data on Kamatera may be lost if connectivity is not restored.

Actions Required:
1. Verify network route to 195.88.24.195.
2. Check Kamatera console for instance status.
3. Retry SSH with verbose logging.
4. If reachable, execute full inventory and extraction.

Evidence:
Command: ssh -o ConnectTimeout=10 kamatera "echo ok"
Result: ssh: connect to host 195.88.24.195 port 22: Connection timed out

No secrets exposed.
No files deleted or stopped on Kamatera.

Counts:
Total candidates: 0
Unique to Kamatera: 0
Identical on Contabo: 0
Reproducible/Cache: 0
Retrieved: 0
Hash matches: 0

Destination:
/root/cios/state/kamatera-extraction-20261224/ (not created)

Report Path:
/root/cios/state/kamatera-extraction-audit-20261224.md

Next Steps:
Escalate to infrastructure team for Kamatera connectivity.
Do not terminate Kamatera until data extraction is verified.
