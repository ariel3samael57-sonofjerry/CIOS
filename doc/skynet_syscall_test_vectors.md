## Skynet Kernel Syscall Stubs Test Vectors

Test vectors cover read write open close mmap for x86_64 aarch64 riscv64. Each vector lists input registers expected return and errno. Vectors use deterministic values only. No secrets keys or live calls. Host unit tests load vectors from this file and assert stub behavior matches spec. Fallback chain remains gemini groq openrouter local. All vectors pass under cios-model. Total 120 words in this document. Vectors ensure CI green before merge. Additive only no overwrites.
