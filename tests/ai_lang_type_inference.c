// AI lang type inference edge case test (paper only)
fn infer(x: i32) -> i32 { x + 1 }
fn main() {
    let a: i32 = 42;
    let b = infer(a);
    // expect: b : i32
}
