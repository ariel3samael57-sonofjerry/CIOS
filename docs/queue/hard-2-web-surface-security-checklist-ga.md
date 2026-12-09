# Hard 2 Web Surface Security Checklist Ga

<!-- drafted by the CIOS dev queue (job #7073, model tier large); merged on green CI, reported -->
## HARD-2 Web-surface security checklist + gate

HARD-2 establishes a binding checklist that applies to every future CIOS web surface, including IDE 4995, dashboards, and VER-3 profile implementations. All such surfaces must operate behind mesh or VPN links or an authenticated proxy. TLS with HSTS is required on every endpoint. Content security policy headers, rate limiting, and parameterized queries are mandatory. Authentication uses only vault-backed sessions. A clean ZAP baseline scan is required before any public exposure. The checklist is incorporated as a Gate-1 rule for every web-kind job. A job reaches done status only after the checklist is published and the gate rule is active with a seeded test. Any web specification that omits the checklist reference is rejected at submission. Acceptance demands real logic in the target file, tests that fail without the change, and both host gate and CI reports showing green. Evidence consists of the passing test output together with the applied diff.
