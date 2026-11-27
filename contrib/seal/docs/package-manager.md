# Package Manager

<!-- drafted by the CIOS dev queue (job #574, model tier mid); merged on green CI, reported -->
## SEAL Package Manager Offline Workflow and Manifest Layout

The SEAL package manager is designed for fully offline operation, suitable for paper-only or testnet environments where network access to untrusted sources is prohibited. All package data must be pre-fetched, verified, and stored on a trusted removable medium (e.g., an encrypted USB stick) before being introduced to a SEAL node.

### Offline Installation Steps
1. **Prepare a Trusted Media** - Copy the complete package repository directory to the media. The directory must contain a `manifest.json` file and a `packages/` sub-directory with each package as a compressed tarball.
2. **Verify Integrity** - On the host, run `seal verify <media>`; the tool checks SHA-256 hashes listed in the manifest and confirms the GPG signature of the manifest itself. Any mismatch aborts the process.
3. **Mount Media** - Insert the media and mount it read-only at `/mnt/seal-offline`. The mount point is the only location SEAL will read from.
4. **Import Packages** - Execute `seal import --source /mnt/seal-offline`. The manager extracts each tarball into the local package store, updates the local index, and records the import timestamp.
5. **Use Packages** - Packages are now available for `seal install <pkg>` or `seal run <pkg>`. No network calls are made; all dependencies are resolved from the imported set.

### Manifest Layout (`manifest.json`)

{
  "version": "0.99.0",
  "generated_at": "YYYY-MM-DDTHH:MM:SSZ",
  "signature": "<base64-encoded GPG signature>",
  "packages": [
    {
      "name": "example-pkg",
      "version": "1.2.3",
      "file": "packages/example-pkg-1.2.3.tar.gz",
      "sha256": "<hex-digest>",
      "dependencies": ["libfoo >=1.0", "libbar"]
    }
    // ... additional package entries ...
  ]
}

The manifest must be signed with the repository maintainer's private key; the public key is distributed via the SEAL documentation repository. Each package entry lists the exact file path relative to the media root, its SHA-256 hash, and any declared dependencies. By adhering to this layout, SEAL guarantees reproducible, verifiable offline installations without ever contacting external services.
