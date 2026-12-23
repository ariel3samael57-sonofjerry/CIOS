# Seal Package Manager Spec Part A Manifes

<!-- drafted by the CIOS dev queue (job #7207, model tier mid); merged on green CI, reported -->
## SEAL Package Manager Spec - PartA (Manifest)

The SEAL package manager operates exclusively in paper-only or testnet environments; it never interacts with mainnet services, real wallets, or private keys. A manifest is a JSON-compatible document that describes a package set to be installed on a CIOS node. The top-level object contains the fields **name**, **version**, **description**, **dependencies**, **files**, and **checksum**.  

- **name**: a short, lower-case identifier without spaces.  
- **version**: semantic version string "MAJOR.MINOR.PATCH".  
- **description**: human-readable text limited to 256 characters.  
- **dependencies**: an array of objects, each with **name** and **version_range** (npm-style range syntax). The manager resolves these recursively, rejecting cycles.  
- **files**: an array of objects, each specifying **path** (relative to the package root), **size** (bytes), and **mode** (POSIX permission bits).  
- **checksum**: SHA-256 hash of the concatenated file contents in the order listed; used by the verifier to ensure integrity before loading into the kernel.  

All fields are mandatory; omission causes manifest validation failure. The manifest must be signed with a testnet-only key pair, and the signature is stored in a separate **signature** field. Verification is performed by the SEAL runtime before any kernel code is executed, guaranteeing that only vetted, reproducible packages are loaded.
