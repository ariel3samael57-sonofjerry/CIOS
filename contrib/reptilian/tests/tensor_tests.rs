use rept_lexer::Lexer;
use rept_parser::Parser;
use rept_tensor::check::TensorChecker;
use rept_tensor::tensor::Tensor;

fn check(src: &str) -> rept_tensor::check::TensorReport {
    let toks = Lexer::new(src).tokenize().unwrap();
    let stmts = Parser::new(toks).parse_program().unwrap();
    TensorChecker::new().run(&stmts)
}

#[test]
fn matmul_matching_dims_passes() {
    let r = check("fn main() { let a = Tensor::zeros(2,3)\nlet b = Tensor::zeros(3,4)\nTensor::matmul(a,b) }");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
}

#[test]
fn matmul_mismatched_dims_fails() {
    let r = check("fn main() { let a = Tensor::zeros(2,3)\nlet b = Tensor::zeros(2,4)\nTensor::matmul(a,b) }");
    assert!(!r.errors.is_empty());
}

#[test]
fn tensor_arith() {
    let mut a = Tensor::zeros(2, 2);
    a.data[0] = 1.0; a.data[1] = 2.0;
    let mut b = Tensor::zeros(2, 2);
    b.data[0] = 3.0; b.data[1] = 4.0;
    let c = a.add(&b).unwrap();
    assert_eq!(c.data[0], 4.0);
    assert_eq!(c.data[1], 6.0);
}

#[test]
fn relu() {
    let mut a = Tensor::zeros(2, 2);
    a.data[0] = -1.0; a.data[1] = 2.0;
    let r = a.relu();
    assert_eq!(r.data[0], 0.0);
    assert_eq!(r.data[1], 2.0);
}