## EarnFM 403 Datacenter Diagnosis

The 403 error on WebSocket handshake from Contabo indicates the EarnFM API is rejecting the connection due to datacenter IP restrictions or missing device registration.

Diagnosis steps:
1. Verify the API token format matches the expected JWT structure.
2. Confirm the device has been registered in the EarnFM dashboard before initiating the WebSocket connection.
3. Check that the client version is supported by the current EarnFM API.
4. Ensure required environment variables (EARNFM_API_KEY, EARNFM_DEVICE_ID) are set correctly.
5. Review official EarnFM Docker documentation for datacenter-specific configuration.

Blocker: EarnFM blocks datacenter IPs by default. No legitimate fix exists without EarnFM whitelisting the IP or providing a proxy solution. Evidence: 403 response from Contabo IP range.
