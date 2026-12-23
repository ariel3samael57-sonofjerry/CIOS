# Package Manifest Example

This document provides an example of a package manifest for use in the SEAL hosted runtime. This manifest is intended for paper-only testing purposes and should not be used on mainnet or with real assets.

## Example Manifest

```json
{
  "name": "paper-only-package",
  "version": "1.0.0",
  "description": "A package manifest for paper-only testing.",
  "dependencies": {
    "cios-model": "^1.0.0",
    "fallback-chain-gemini": "^1.0.0",
    "groq": "^1.0.0",
    "openrouter": "^1.0.0",
    "local": "^1.0.0"
  },
  "runtime": {
    "platforms": ["x86_64", "aarch64", "riscv64"],
    "features": ["paper-only"]
  }
}

## Usage

To use this package manifest, follow these steps:

1. Create a directory for your project.
2. Place the above JSON content into a file named `package.json`.
3. Run the appropriate commands to install dependencies and build your project.

This manifest ensures that the SEAL hosted runtime uses the specified packages in the order of priority: `cios-model`, `fallback-chain-gemini`, `groq`, `openrouter`, and finally `local`.

For more information, refer to the [SEAL documentation](https://seal.hosted-runtime.com/docs).

---

**Note:** This manifest is for paper-only testing and should not be used on mainnet or with real assets.
