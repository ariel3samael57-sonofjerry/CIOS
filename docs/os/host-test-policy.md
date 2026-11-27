# Host Test Policy

<!-- drafted by the CIOS dev queue (job #578, model tier mid); merged on green CI, reported -->
## CIOS Host-Test Policy for Kernel Patches  

All kernel changes must be compiled and exercised on the developer's host machine before they are submitted to the CI pipeline. The host build environment is required to use the CIOS toolchain located under `~/cios/bin/cios-toolchain`; only allow-listed packages may be installed, and no external scripts (curl|bash) are permitted. The build must succeed with the default `make` target, producing a `kernel.bin` ELF image.  

Host-side tests are limited to unit-style checks that run entirely in user space. These include static analysis, the CIOS-CC subset compiler self-tests, and any kernel-module-level sanity checks that do not require hardware emulation. Tests must be invoked via `make test-host` and must exit with status0 on success.  

Boot-time validation, QEMU execution, and integration of the image with the multiboot loader remain the responsibility of the GitHub CI workflow. Developers must not attempt to boot the generated image on the host, nor should they modify CI scripts to bypass these checks.  

All source files, including `.env` or secret material, must be excluded from the repository. Patches are to be submitted only after the host compile and host tests pass, ensuring that CI receives a clean, verified change set.
