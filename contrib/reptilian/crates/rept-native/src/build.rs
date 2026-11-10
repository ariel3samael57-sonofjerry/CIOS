fn main() {
    cc::Build::new()
        .file("csrc/runtime.c")
        .compile("rept_runtime");
    println!("cargo:rerun-if-changed=csrc/runtime.c");
}