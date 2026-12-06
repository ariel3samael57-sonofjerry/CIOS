# Seal Draft Minimal Package Manifest Form

<!-- drafted by the CIOS dev queue (job #1751, model tier mid); merged on green CI, reported -->
## SEAL: Draft minimal package manifest format spec

The SEAL draft minimal package manifest format is designed to support future package managers such as Paper or testnet environments. This format ensures compatibility and ease of use without involving mainnet operations, real wallets, or any sensitive information.

A basic package manifest includes essential metadata about the package, such as its name, version, dependencies, and entry points. Here's an example of what a minimal package manifest might look like:


{
  "name": "example-package",
  "version": "1.0.0",
  "dependencies": {
    "cios-model": "^1.2.3"
  },
  "entryPoints": [
    "main.cio"
  ]
}


This manifest specifies the package's name, version, required dependencies, and the primary entry point file. Future enhancements can include additional fields as needed by different package managers or environments.
