## CIOS self-hosting toolchain plan

Target: port assembler, linker and front-ends for Seal, Borg, Reptilian, Dolphin, Recon, Jin, Snake, Shark into CIOS native languages. Use native assembler/linker as bootstrap only. Provide porting layer for C and Python components with diagnostics gates. All builds must pass perfect-coding checks before assembly.

Acceptance requires assembling and linking one native program from CIOS source inside the test environment, then executing it. One real Contabo component must be ported through the layer with evidence from live-path logs. No stubs or scaffolding allowed; tests must fail without the change. Host gate and CI must remain green. All work stays in test environment.
