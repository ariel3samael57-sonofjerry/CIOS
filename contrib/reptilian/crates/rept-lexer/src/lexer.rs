use crate::token::Token;

pub struct Lexer<'a> {
    src: &'a [u8],
    pos: usize,
}

impl<'a> Lexer<'a> {
    pub fn new(src: &'a str) -> Self {
        Self { src: src.as_bytes(), pos: 0 }
    }

    pub fn tokenize(mut self) -> Result<Vec<Token>, String> {
        let mut out = Vec::new();
        loop {
            let t = self.next_token()?;
            let done = matches!(t, Token::Eof);
            out.push(t);
            if done { break; }
        }
        Ok(out)
    }

    fn peek(&self) -> Option<u8> { self.src.get(self.pos).copied() }
    fn peek2(&self) -> Option<u8> { self.src.get(self.pos + 1).copied() }
    fn bump(&mut self) -> Option<u8> {
        let c = self.peek()?;
        self.pos += 1;
        Some(c)
    }

    fn skip_ws(&mut self) {
        while let Some(c) = self.peek() {
            if c == b'#' {
                while let Some(c) = self.bump() { if c == b'\n' { break; } }
            } else if c.is_ascii_whitespace() {
                self.bump();
            } else { break; }
        }
    }

    fn next_token(&mut self) -> Result<Token, String> {
        self.skip_ws();
        let c = match self.peek() {
            Some(c) => c,
            None => return Ok(Token::Eof),
        };
        match c {
            b'0'..=b'9' => self.read_number(),
            b'"' => self.read_string(),
            b'a'..=b'z' | b'A'..=b'Z' | b'_' => Ok(self.read_ident()),
            _ => self.read_punct(),
        }
    }

    fn read_number(&mut self) -> Result<Token, String> {
        let start = self.pos;
        while matches!(self.peek(), Some(b'0'..=b'9')) { self.bump(); }
        if matches!(self.peek(), Some(b'.')) && matches!(self.peek2(), Some(b'0'..=b'9')) {
            self.bump();
            while matches!(self.peek(), Some(b'0'..=b'9')) { self.bump(); }
            let s = std::str::from_utf8(&self.src[start..self.pos]).unwrap();
            return s.parse::<f64>().map(Token::Float).map_err(|e| e.to_string());
        }
        let s = std::str::from_utf8(&self.src[start..self.pos]).unwrap();
        s.parse::<i64>().map(Token::Int).map_err(|e| e.to_string())
    }

    fn read_string(&mut self) -> Result<Token, String> {
        self.bump();
        let mut s = String::new();
        loop {
            match self.bump() {
                Some(b'"') => return Ok(Token::Str(s)),
                Some(b'\\') => match self.bump() {
                    Some(b'n') => s.push('\n'),
                    Some(b't') => s.push('\t'),
                    Some(b'"') => s.push('"'),
                    Some(b'\\') => s.push('\\'),
                    Some(c) => s.push(c as char),
                    None => return Err("unterminated string".into()),
                },
                Some(c) => s.push(c as char),
                None => return Err("unterminated string".into()),
            }
        }
    }

    fn read_ident(&mut self) -> Token {
        let start = self.pos;
        while matches!(self.peek(), Some(b'a'..=b'z' | b'A'..=b'Z' | b'0'..=b'9' | b'_')) {
            self.bump();
        }
        let s = std::str::from_utf8(&self.src[start..self.pos]).unwrap();
        match s {
            "let" => Token::Let,
            "fn" => Token::Fn,
            "agent" => Token::Agent,
            "on" => Token::On,
            "state" => Token::State,
            "spawn" => Token::Spawn,
            "spawn_on" => Token::SpawnOn,
            "self" => Token::SelfKw,
            "receive" => Token::Receive,
            "if" => Token::If,
            "else" => Token::Else,
            "while" => Token::While,
            "for" => Token::For,
            "in" => Token::In,
            "return" => Token::Return,
            "true" => Token::True,
            "false" => Token::False,
            "nil" => Token::Nil,
            "and" => Token::And,
            "or" => Token::Or,
            "not" => Token::Not,
            "struct" => Token::Struct,
            "move" => Token::Move,
            "shared" => Token::Shared,
            "manual" => Token::Manual,
            "arena" => Token::Arena,
            "Tensor" => Token::TyTensor,
            "Int" => Token::TyInt,
            "Float" => Token::TyFloat,
            "Str" => Token::TyStr,
            "Bool" => Token::TyBool,
            "Nil" => Token::TyNil,
            "Any" => Token::TyAny,
            _ => Token::Ident(s.to_string()),
        }
    }

    fn read_punct(&mut self) -> Result<Token, String> {
        let c = self.bump().unwrap();
        Ok(match c {
            b';' => Token::Semi,
            b'(' => Token::LParen,
            b')' => Token::RParen,
            b'{' => Token::LBrace,
            b'}' => Token::RBrace,
            b'[' => Token::LBracket,
            b']' => Token::RBracket,
            b',' => Token::Comma,
            b':' => {
                if self.peek() == Some(b':') { self.bump(); Token::ColonColon }
                else { Token::Colon }
            }
            b'!' => {
                if self.peek() == Some(b'=') { self.bump(); Token::NotEq }
                else { Token::Bang }
            }
            b'+' => Token::Plus,
            b'*' => Token::Star,
            b'/' => Token::Slash,
            b'&' => Token::Amp,
            b'.' => {
                if self.peek() == Some(b'.') {
                    self.bump();
                    if self.peek() == Some(b'=') { self.bump(); Token::DotDotEq }
                    else { Token::DotDot }
                } else { Token::Dot }
            }
            b'-' => {
                if self.peek() == Some(b'>') { self.bump(); Token::Arrow }
                else { Token::Minus }
            }
            b'=' => {
                if self.peek() == Some(b'=') { self.bump(); Token::EqEq }
                else { Token::Assign }
            }
            b'<' => {
                if self.peek() == Some(b'=') { self.bump(); Token::Le }
                else { Token::Lt }
            }
            b'>' => {
                if self.peek() == Some(b'=') { self.bump(); Token::Ge }
                else { Token::Gt }
            }
            _ => return Err(format!("unexpected char: {}", c as char)),
        })
    }
}