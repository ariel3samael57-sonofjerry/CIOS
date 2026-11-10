fn main() {
    cc::Build::new()
        .file("csrc/runtime.c")
        .compile("rept_runtime_host");
    cc::Build::new()
        .file("csrc/freestanding.c")
        .compile("rept_runtime_freestanding");
    println!("cargo:rerun-if-changed=csrc/runtime.c");
    println!("cargo:rerun-if-changed=csrc/freestanding.c");
}