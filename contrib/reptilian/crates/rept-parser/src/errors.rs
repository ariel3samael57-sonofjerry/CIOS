#[derive(Debug, thiserror::Error)]
pub enum ParseError {
    #[error("unexpected token: {0:?}")]
    Unexpected(String),
    #[error("expected {expected}, got {got:?}")]
    Expected { expected: String, got: String },
    #[error("unexpected end of input")]
    Eof,
}