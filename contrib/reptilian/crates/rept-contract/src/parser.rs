use thiserror::Error;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Visibility { Public, Private }

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct StateDecl {
    pub name: String,
    pub initial: i64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum InstructionDecl {
    Push(i64),
    Load(String),
    Store(String),
    Add, Sub, Mul, Div, Equal, LessThan, Dup, Drop,
    Emit(String),
    Halt,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct FunctionDecl {
    pub name: String,
    pub visibility: Visibility,
    pub instructions: Vec<InstructionDecl>,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ContractDecl {
    pub name: String,
    pub states: Vec<StateDecl>,
    pub functions: Vec<FunctionDecl>,
}

#[derive(Debug, Error, Clone, PartialEq, Eq)]
pub enum ParseError {
    #[error("unexpected end of source")]
    UnexpectedEof,
    #[error("unexpected token: {0}")]
    Unexpected(String),
    #[error("invalid integer literal")]
    InvalidInteger,
    #[error("duplicate declaration: {0}")]
    Duplicate(String),
    #[error("unsupported function parameters or return type")]
    UnsupportedSignature,
    #[error("string literal is not terminated")]
    UnterminatedString,
}

#[derive(Debug, Clone, PartialEq, Eq)]
enum Token {
    Ident(String), Number(i64), String(String),
    LBrace, RBrace, LParen, RParen, Colon, Semi, Eq, Arrow,
}

fn lex(src: &str) -> Result<Vec<Token>, ParseError> {
    let chars: Vec<char> = src.chars().collect();
    let mut i = 0;
    let mut out = Vec::new();
    while i < chars.len() {
        let c = chars[i];
        if c.is_whitespace() { i += 1; continue; }
        if c == '/' && chars.get(i + 1) == Some(&'/') {
            i += 2;
            while i < chars.len() && chars[i] != '\n' { i += 1; }
            continue;
        }
        match c {
            '{' => { out.push(Token::LBrace); i += 1; }
            '}' => { out.push(Token::RBrace); i += 1; }
            '(' => { out.push(Token::LParen); i += 1; }
            ')' => { out.push(Token::RParen); i += 1; }
            ':' => { out.push(Token::Colon); i += 1; }
            ';' => { out.push(Token::Semi); i += 1; }
            '=' => { out.push(Token::Eq); i += 1; }
            '-' if chars.get(i + 1) == Some(&'>') => {
                out.push(Token::Arrow); i += 2;
            }
            '"' => {
                i += 1;
                let mut s = String::new();
                let mut closed = false;
                while i < chars.len() {
                    match chars[i] {
                        '"' => { closed = true; i += 1; break; }
                        '\\' => {
                            i += 1;
                            if i >= chars.len() { return Err(ParseError::UnterminatedString); }
                            let escaped = match chars[i] {
                                'n' => '\n', 'r' => '\r', 't' => '\t',
                                '"' => '"', '\\' => '\\',
                                other => other,
                            };
                            s.push(escaped); i += 1;
                        }
                        ch => { s.push(ch); i += 1; }
                    }
                }
                if !closed { return Err(ParseError::UnterminatedString); }
                out.push(Token::String(s));
            }
            '-' | '0'..='9' => {
                let start = i; i += 1;
                while i < chars.len() && chars[i].is_ascii_digit() { i += 1; }
                let raw: String = chars[start..i].iter().collect();
                let value = raw.parse::<i64>().map_err(|_| ParseError::InvalidInteger)?;
                out.push(Token::Number(value));
            }
            ch if ch.is_ascii_alphabetic() || ch == '_' => {
                let start = i; i += 1;
                while i < chars.len() && (chars[i].is_ascii_alphanumeric() || chars[i] == '_') { i += 1; }
                out.push(Token::Ident(chars[start..i].iter().collect()));
            }
            other => return Err(ParseError::Unexpected(other.to_string())),
        }
    }
    Ok(out)
}

struct Parser { tokens: Vec<Token>, pos: usize }

impl Parser {
    fn peek(&self) -> Option<&Token> { self.tokens.get(self.pos) }
    fn take(&mut self) -> Result<Token, ParseError> {
        let t = self.tokens.get(self.pos).cloned().ok_or(ParseError::UnexpectedEof)?;
        self.pos += 1; Ok(t)
    }
    fn ident(&mut self) -> Result<String, ParseError> {
        match self.take()? { Token::Ident(s) => Ok(s), t => Err(ParseError::Unexpected(format!("{t:?}"))) }
    }
    fn expect(&mut self, expected: Token) -> Result<(), ParseError> {
        let got = self.take()?;
        if got == expected { Ok(()) } else { Err(ParseError::Unexpected(format!("{got:?}, expected {expected:?}"))) }
    }
    fn keyword(&mut self, word: &str) -> Result<(), ParseError> {
        match self.take()? {
            Token::Ident(s) if s == word => Ok(()),
            t => Err(ParseError::Unexpected(format!("{t:?}, expected keyword {word}"))),
        }
    }
    fn number(&mut self) -> Result<i64, ParseError> {
        match self.take()? { Token::Number(n) => Ok(n), t => Err(ParseError::Unexpected(format!("{t:?}"))) }
    }
    fn string(&mut self) -> Result<String, ParseError> {
        match self.take()? { Token::String(s) => Ok(s), t => Err(ParseError::Unexpected(format!("{t:?}"))) }
    }
    fn parse_contract(&mut self) -> Result<ContractDecl, ParseError> {
        self.keyword("contract")?;
        let name = self.ident()?;
        self.expect(Token::LBrace)?;
        let mut states = Vec::new();
        let mut functions = Vec::new();
        let mut names = std::collections::BTreeSet::new();
        while self.peek() != Some(&Token::RBrace) {
            match self.peek().cloned() {
                Some(Token::Ident(s)) if s == "state" => {
                    self.keyword("state")?;
                    let state_name = self.ident()?;
                    if !names.insert(format!("state:{state_name}")) { return Err(ParseError::Duplicate(state_name)); }
                    self.expect(Token::Colon)?;
                    let ty = self.ident()?;
                    if ty != "i64" { return Err(ParseError::UnsupportedSignature); }
                    self.expect(Token::Eq)?;
                    let initial = self.number()?;
                    self.expect(Token::Semi)?;
                    states.push(StateDecl { name: state_name, initial });
                }
                Some(Token::Ident(s)) if s == "public" || s == "private" => {
                    let visibility = if self.ident()? == "public" { Visibility::Public } else { Visibility::Private };
                    self.keyword("fn")?;
                    let fn_name = self.ident()?;
                    if !names.insert(format!("fn:{fn_name}")) { return Err(ParseError::Duplicate(fn_name)); }
                    self.expect(Token::LParen)?;
                    self.expect(Token::RParen)?;
                    self.expect(Token::Arrow)?;
                    let ret = self.ident()?;
                    if ret != "i64" { return Err(ParseError::UnsupportedSignature); }
                    self.expect(Token::LBrace)?;
                    let mut instructions = Vec::new();
                    while self.peek() != Some(&Token::RBrace) {
                        let op = self.ident()?;
                        let instruction = match op.as_str() {
                            "push" => InstructionDecl::Push(self.number()?),
                            "load" => InstructionDecl::Load(self.ident()?),
                            "store" => InstructionDecl::Store(self.ident()?),
                            "add" => InstructionDecl::Add,
                            "sub" => InstructionDecl::Sub,
                            "mul" => InstructionDecl::Mul,
                            "div" => InstructionDecl::Div,
                            "eq" => InstructionDecl::Equal,
                            "lt" => InstructionDecl::LessThan,
                            "dup" => InstructionDecl::Dup,
                            "drop" => InstructionDecl::Drop,
                            "emit" => InstructionDecl::Emit(self.string()?),
                            "halt" => InstructionDecl::Halt,
                            _ => return Err(ParseError::Unexpected(format!("unsupported instruction `{op}`"))),
                        };
                        self.expect(Token::Semi)?;
                        instructions.push(instruction);
                    }
                    self.expect(Token::RBrace)?;
                    functions.push(FunctionDecl { name: fn_name, visibility, instructions });
                }
                Some(t) => return Err(ParseError::Unexpected(format!("{t:?}"))),
                None => return Err(ParseError::UnexpectedEof),
            }
        }
        self.expect(Token::RBrace)?;
        if self.peek().is_some() { return Err(ParseError::Unexpected(format!("{:?}", self.peek()))); }
        Ok(ContractDecl { name, states, functions })
    }
}

pub fn parse(source: &str) -> Result<ContractDecl, ParseError> {
    let mut parser = Parser { tokens: lex(source)?, pos: 0 };
    parser.parse_contract()
}
