# Http Client

<!-- drafted by the CIOS dev queue (job #573, model tier mid); merged on green CI, reported -->
## SEAL HTTP Client - Loopback-Only Usage  

The SEAL HTTP client is intended exclusively for local, loopback, or paper-testnet interactions. All requests must target the 127.0.0.1 address range or other interfaces that are guaranteed to remain within the same host. Under no circumstances should the client be configured to reach external IP addresses, public DNS names, or any network that could expose real wallets, keys, or production services.  

When initializing the client, set the base URL to a loopback endpoint such as `http://127.0.0.1:8080` or a Unix domain socket that the test harness provides. The client does not open inbound ports; it only issues outbound connections from the local stack. Consequently, there is no need to modify system firewalls (ufw, iptables) or the SSH daemon configuration.  

All data transmitted by the client is considered test data. Do not embed or reference real credentials, API tokens, or private keys in request bodies, headers, or query strings. The client must reject any configuration that attempts to resolve a non-loopback host, and it should log a clear error before aborting.  

This restriction ensures that SEAL remains safe for development, CI pipelines, and paper-testnet validation without risking accidental exposure to live networks or production environments.
