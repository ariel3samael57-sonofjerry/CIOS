use rept_ast::nodes::*;
use rept_lexer::Token;

pub struct Parser {
    toks: Vec<Token>,
    pos:  usize,
}

impl Parser {
    pub fn new(toks: Vec<Token>) -> Self { Self { toks, pos: 0 } }

    pub fn parse_program(mut self) -> Result<Vec<Stmt>, String> {
        let mut out = Vec::new();
        while !self.check(&Token::Eof) {
            if self.eat(Token::Semi) { continue; }   // stray/empty statement
            out.push(self.parse_statement()?);
            while self.eat(Token::Semi) {}          // optional separators
        }
        Ok(out)
    }

    fn peek(&self) -> &Token { self.toks.get(self.pos).unwrap_or(&Token::Eof) }
    fn peek_at(&self, off: usize) -> &Token { self.toks.get(self.pos + off).unwrap_or(&Token::Eof) }
    fn next(&mut self) -> Token {
        let t = self.toks.get(self.pos).cloned().unwrap_or(Token::Eof);
        self.pos += 1;
        t
    }
    fn check(&self, t: &Token) -> bool {
        std::mem::discriminant(self.peek()) == std::mem::discriminant(t)
    }
    fn eat(&mut self, t: Token) -> bool {
        if self.check(&t) { self.pos += 1; true } else { false }
    }
    fn expect(&mut self, t: Token) -> Result<(), String> {
        if self.eat(t.clone()) { Ok(()) }
        else { Err(format!("expected {:?}, got {:?}", t, self.peek())) }
    }
    fn expect_ident(&mut self) -> Result<String, String> {
        match self.next() {
            Token::Ident(s) => Ok(s),
            other => Err(format!("expected identifier, got {:?}", other)),
        }
    }

    fn parse_statement(&mut self) -> Result<Stmt, String> {
        match self.peek() {
            Token::Let    => self.parse_let(),
            Token::Fn     => self.parse_fn(),
            Token::Agent  => self.parse_agent(),
            Token::Struct => self.parse_struct(),
            Token::If     => self.parse_if(),
            Token::While  => self.parse_while(),
            Token::For    => self.parse_for(),
            Token::Return => self.parse_return(),
            _             => Ok(Stmt::Expr(self.parse_expr()?)),
        }
    }

    fn parse_let(&mut self) -> Result<Stmt, String> {
        self.expect(Token::Let)?;
        let name = self.expect_ident()?;
        let ty = if self.eat(Token::Colon) { Some(self.parse_type()?) } else { Some(TypeAnn::Inferred) };
        self.expect(Token::Assign)?;
        let value = self.parse_expr()?;
        Ok(Stmt::Let { name, ty, value })
    }

    fn parse_fn(&mut self) -> Result<Stmt, String> {
        self.expect(Token::Fn)?;
        let first = self.expect_ident()?;
        // `fn Type::method(...)` — the type comes first, the method
        // name after `::`. Both orders used to be swapped, so method
        // keys (`Type::method`) never matched lookups.
        let (name, self_ty) = if self.eat(Token::ColonColon) {
            let method = self.expect_ident()?;
            (method, Some(first))
        } else {
            (first, None)
        };
        let generics = if self.eat(Token::Lt) { self.parse_generic_names()? } else { Vec::new() };
        let params = self.parse_params()?;
        let ret = if self.eat(Token::Arrow) { Some(self.parse_type()?) } else { None };
        let body = self.parse_block()?;
        Ok(Stmt::Fn { name, self_ty, generics, params, ret, body })
    }

    fn parse_generic_names(&mut self) -> Result<Vec<String>, String> {
        let mut out = Vec::new();
        loop {
            out.push(self.expect_ident()?);
            if !self.eat(Token::Comma) { break; }
        }
        self.expect(Token::Gt)?;
        Ok(out)
    }

    fn parse_params(&mut self) -> Result<Vec<(String, Option<TypeAnn>)>, String> {
        self.expect(Token::LParen)?;
        let mut out = Vec::new();
        if !self.check(&Token::RParen) {
            loop {
                let n = match self.next() {
                    Token::Ident(s)  => s,
                    Token::SelfKw    => "self".to_string(),
                    other => return Err(format!("expected identifier, got {:?}", other)),
                };
                let t = if self.eat(Token::Colon) { Some(self.parse_type()?) } else { Some(TypeAnn::Inferred) };
                out.push((n, t));
                if !self.eat(Token::Comma) { break; }
            }
        }
        self.expect(Token::RParen)?;
        Ok(out)
    }

    fn parse_agent(&mut self) -> Result<Stmt, String> {
        self.expect(Token::Agent)?;
        let name = self.expect_ident()?;
        self.expect(Token::LBrace)?;
        let mut state = Vec::new();
        let mut handlers = Vec::new();
        while !self.check(&Token::RBrace) {
            if self.eat(Token::State) {
                self.expect(Token::Assign)?;
                let v = self.parse_expr()?;
                state.push(("state".to_string(), v));
            } else if self.eat(Token::On) {
                let message = self.expect_ident()?;
                self.expect(Token::LParen)?;
                let mut params = Vec::new();
                if !self.check(&Token::RParen) {
                    loop {
                        params.push(self.expect_ident()?);
                        if !self.eat(Token::Comma) { break; }
                    }
                }
                self.expect(Token::RParen)?;
                let body = self.parse_block()?;
                handlers.push(Handler { message, params, body });
            } else {
                return Err(format!("unexpected token in agent: {:?}", self.peek()));
            }
        }
        self.expect(Token::RBrace)?;
        Ok(Stmt::Agent { name, state, handlers })
    }

    fn parse_struct(&mut self) -> Result<Stmt, String> {
        self.expect(Token::Struct)?;
        let name = self.expect_ident()?;
        let generics = if self.eat(Token::Lt) { self.parse_generic_names()? } else { Vec::new() };
        self.expect(Token::LBrace)?;
        let mut fields = Vec::new();
        while !self.check(&Token::RBrace) {
            let fname = self.expect_ident()?;
            self.expect(Token::Colon)?;
            let ty = self.parse_type()?;
            fields.push((fname, ty));
            if !self.eat(Token::Comma) { break; }
        }
        self.expect(Token::RBrace)?;
        Ok(Stmt::Struct { name, generics, fields })
    }

    fn parse_if(&mut self) -> Result<Stmt, String> {
        self.expect(Token::If)?;
        let cond = self.parse_expr()?;
        let then = self.parse_block()?;
        let els = if self.eat(Token::Else) {
            if self.check(&Token::If) { Some(vec![self.parse_if()?]) }
            else { Some(self.parse_block()?) }
        } else { None };
        Ok(Stmt::If { cond, then, els })
    }

    fn parse_while(&mut self) -> Result<Stmt, String> {
        self.expect(Token::While)?;
        let cond = self.parse_expr()?;
        let body = self.parse_block()?;
        Ok(Stmt::While { cond, body })
    }

    fn parse_for(&mut self) -> Result<Stmt, String> {
        self.expect(Token::For)?;
        let var = self.expect_ident()?;
        self.expect(Token::In)?;
        let iter = self.parse_expr()?;
        let body = self.parse_block()?;
        Ok(Stmt::For { var, iter, body })
    }

    fn parse_return(&mut self) -> Result<Stmt, String> {
        self.expect(Token::Return)?;
        if self.check(&Token::RBrace) || self.check(&Token::Eof) {
            Ok(Stmt::Return(None))
        } else {
            Ok(Stmt::Return(Some(self.parse_expr()?)))
        }
    }

    fn parse_block(&mut self) -> Result<Vec<Stmt>, String> {
        self.expect(Token::LBrace)?;
        let mut out = Vec::new();
        while !self.check(&Token::RBrace) {
            if self.eat(Token::Semi) { continue; }
            out.push(self.parse_statement()?);
            while self.eat(Token::Semi) {}
        }
        self.expect(Token::RBrace)?;
        Ok(out)
    }

    fn parse_type(&mut self) -> Result<TypeAnn, String> {
        match self.peek().clone() {
            Token::TyInt    => { self.next(); Ok(TypeAnn::Int) }
            Token::TyFloat  => { self.next(); Ok(TypeAnn::Float) }
            Token::TyStr    => { self.next(); Ok(TypeAnn::Str) }
            Token::TyBool   => { self.next(); Ok(TypeAnn::Bool) }
            Token::TyNil    => { self.next(); Ok(TypeAnn::Nil) }
            Token::TyAny    => { self.next(); Ok(TypeAnn::Any) }
            Token::TyTensor => {
                self.next();
                self.expect(Token::Lt)?;
                let elem = self.parse_type()?;
                self.expect(Token::Comma)?;
                // shape is a tuple of dims: (M, N) or (N,) or (B, M, N)
                self.expect(Token::LParen)?;
                let mut shape = Vec::new();
                if !self.check(&Token::RParen) {
                    loop {
                        if let Token::Int(n) = self.next() {
                            if n < 0 { return Err("tensor shape must be non-negative".into()); }
                            shape.push(n as usize);
                        } else {
                            // symbolic dims not supported in v0.9
                            return Err("tensor shape must be integer literals in v0.9".into());
                        }
                        if !self.eat(Token::Comma) { break; }
                    }
                }
                self.expect(Token::RParen)?;
                self.expect(Token::Gt)?;
                Ok(TypeAnn::Tensor { elem: Box::new(elem), shape })
            }
            Token::Amp => {
                self.next();
                let mutable = matches!(self.peek(), Token::Ident(n) if n == "mut");
                if mutable { self.next(); }
                let inner = self.parse_type()?;
                Ok(TypeAnn::Ref { mutable, inner: Box::new(inner) })
            }
            Token::Shared => {
                self.next();
                self.expect(Token::LParen)?;
                let inner = self.parse_type()?;
                self.expect(Token::RParen)?;
                Ok(TypeAnn::Shared { inner: Box::new(inner) })
            }
            Token::Fn => {
                self.next();
                self.expect(Token::LParen)?;
                let mut params = Vec::new();
                if !self.check(&Token::RParen) {
                    loop {
                        params.push(self.parse_type()?);
                        if !self.eat(Token::Comma) { break; }
                    }
                }
                self.expect(Token::RParen)?;
                self.expect(Token::Arrow)?;
                let ret = self.parse_type()?;
                Ok(TypeAnn::Fn { params, ret: Box::new(ret) })
            }
            Token::Ident(n) => {
                self.next();
                match n.as_str() {
                    "List" => {
                        let elem = if self.eat(Token::Lt) {
                            let t = self.parse_type()?;
                            self.expect(Token::Gt)?;
                            Some(Box::new(t))
                        } else { None };
                        Ok(TypeAnn::List { elem })
                    }
                    "Map" => {
                        if self.eat(Token::Lt) {
                            let k = self.parse_type()?;
                            self.expect(Token::Comma)?;
                            let v = self.parse_type()?;
                            self.expect(Token::Gt)?;
                            Ok(TypeAnn::Map { key: Some(Box::new(k)), val: Some(Box::new(v)) })
                        } else {
                            Ok(TypeAnn::Map { key: None, val: None })
                        }
                    }
                    _ if n.chars().next().map(|c| c.is_uppercase()).unwrap_or(false) => {
                        let mut generics = Vec::new();
                        if self.eat(Token::Lt) {
                            loop {
                                generics.push(self.parse_type()?);
                                if !self.eat(Token::Comma) { break; }
                            }
                            self.expect(Token::Gt)?;
                        }
                        Ok(TypeAnn::Struct { name: n, generics })
                    }
                    _ => Ok(TypeAnn::Var { name: n }),
                }
            }
            other => Err(format!("expected type, got {:?}", other)),
        }
    }

    fn parse_expr(&mut self) -> Result<Expr, String> { self.parse_assign() }

    fn parse_assign(&mut self) -> Result<Expr, String> {
        let lhs = self.parse_or()?;
        if self.eat(Token::Assign) {
            let value = self.parse_assign()?;
            Ok(Expr::Assign { target: Box::new(lhs), value: Box::new(value) })
        } else { Ok(lhs) }
    }

    fn parse_or(&mut self) -> Result<Expr, String> {
        let mut lhs = self.parse_and()?;
        while self.eat(Token::Or) {
            let rhs = self.parse_and()?;
            lhs = Expr::Binary { op: BinOp::Or, lhs: Box::new(lhs), rhs: Box::new(rhs) };
        }
        Ok(lhs)
    }

    fn parse_and(&mut self) -> Result<Expr, String> {
        let mut lhs = self.parse_eq()?;
        while self.eat(Token::And) {
            let rhs = self.parse_eq()?;
            lhs = Expr::Binary { op: BinOp::And, lhs: Box::new(lhs), rhs: Box::new(rhs) };
        }
        Ok(lhs)
    }

    fn parse_eq(&mut self) -> Result<Expr, String> {
        let mut lhs = self.parse_cmp()?;
        loop {
            let op = if self.eat(Token::EqEq) { BinOp::Eq }
                else if self.eat(Token::NotEq) { BinOp::Ne }
                else { break };
            let rhs = self.parse_cmp()?;
            lhs = Expr::Binary { op, lhs: Box::new(lhs), rhs: Box::new(rhs) };
        }
        Ok(lhs)
    }

    fn parse_cmp(&mut self) -> Result<Expr, String> {
        let mut lhs = self.parse_term()?;
        loop {
            let op = if self.eat(Token::Lt) { BinOp::Lt }
                else if self.eat(Token::Le) { BinOp::Le }
                else if self.eat(Token::Gt) { BinOp::Gt }
                else if self.eat(Token::Ge) { BinOp::Ge }
                else { break };
            let rhs = self.parse_term()?;
            lhs = Expr::Binary { op, lhs: Box::new(lhs), rhs: Box::new(rhs) };
        }
        Ok(lhs)
    }

    fn parse_term(&mut self) -> Result<Expr, String> {
        let mut lhs = self.parse_factor()?;
        loop {
            let op = if self.eat(Token::Plus) { BinOp::Add }
                else if self.eat(Token::Minus) { BinOp::Sub }
                else { break };
            let rhs = self.parse_factor()?;
            lhs = Expr::Binary { op, lhs: Box::new(lhs), rhs: Box::new(rhs) };
        }
        Ok(lhs)
    }

    fn parse_factor(&mut self) -> Result<Expr, String> {
        let mut lhs = self.parse_unary()?;
        loop {
            let op = if self.eat(Token::Star) { BinOp::Mul }
                else if self.eat(Token::Slash) { BinOp::Div }
                else { break };
            let rhs = self.parse_unary()?;
            lhs = Expr::Binary { op, lhs: Box::new(lhs), rhs: Box::new(rhs) };
        }
        Ok(lhs)
    }

    fn parse_unary(&mut self) -> Result<Expr, String> {
        if self.eat(Token::Not) { return Ok(Expr::Unary { op: UnOp::Not, rhs: Box::new(self.parse_unary()?) }); }
        if self.eat(Token::Minus) { return Ok(Expr::Unary { op: UnOp::Neg, rhs: Box::new(self.parse_unary()?) }); }
        if self.eat(Token::Star) { return Ok(Expr::Deref { inner: Box::new(self.parse_unary()?) }); }
        self.parse_send()
    }

    fn parse_send(&mut self) -> Result<Expr, String> {
        let mut lhs = self.parse_postfix()?;
        while self.eat(Token::Bang) {
            // The message is a call: `c ! Inc(5)` sends Inc with arg 5.
            // parse_postfix (not parse_primary) so `Inc(5)` and member
            // chains are consumed as part of the message.
            let rhs = self.parse_postfix()?;
            lhs = Expr::Send { target: Box::new(lhs), msg: Box::new(rhs) };
        }
        Ok(lhs)
    }

    fn parse_postfix(&mut self) -> Result<Expr, String> {
        let mut e = self.parse_primary()?;
        loop {
            if self.eat(Token::DotDot) {
                let end = self.parse_primary()?;
                e = Expr::Range { start: Box::new(e), end: Box::new(end), inclusive: false };
            } else if self.eat(Token::DotDotEq) {
                let end = self.parse_primary()?;
                e = Expr::Range { start: Box::new(e), end: Box::new(end), inclusive: true };
            } else if self.eat(Token::LParen) {
                let args = self.parse_args_until(Token::RParen)?;
                e = Expr::Call { callee: Box::new(e), args, type_args: Vec::new() };
            } else if self.eat(Token::Dot) {
                let name = self.expect_ident()?;
                if self.eat(Token::LParen) {
                    let args = self.parse_args_until(Token::RParen)?;
                    let member = Expr::Member { obj: Box::new(e), name };
                    e = Expr::Call { callee: Box::new(member), args, type_args: Vec::new() };
                } else {
                    e = Expr::Member { obj: Box::new(e), name };
                }
            } else if self.eat(Token::LBracket) {
                let idx = self.parse_expr()?;
                self.expect(Token::RBracket)?;
                e = Expr::Index { obj: Box::new(e), idx: Box::new(idx) };
            } else { break; }
        }
        Ok(e)
    }

    fn parse_args_until(&mut self, end: Token) -> Result<Vec<Expr>, String> {
        let mut out = Vec::new();
        if !self.check(&end) {
            loop {
                out.push(self.parse_expr()?);
                if !self.eat(Token::Comma) { break; }
            }
        }
        self.expect(end)?;
        Ok(out)
    }

    /// True when the tokens at the cursor look like a struct literal:
    /// `{}` or `{ field: ... }`. Called with the cursor on `{`.
    /// A bare `Ident {` is ambiguous: it may be a struct literal
    /// (`Point { x: 1 }`) or an identifier followed by a block
    /// (`if c { ... }`, `while c { ... }`, `for x in xs { ... }`).
    /// Struct literals always start with a field initializer
    /// (`ident :`), so require that shape instead of treating every
    /// `Ident {` as a literal. Any `Ident { ... }` that fails this
    /// check could never have parsed as a literal anyway (the field
    /// loop demands `ident :`), so this only rescues the block cases.
    fn looks_like_struct_lit(&self) -> bool {
        if !self.check(&Token::LBrace) { return false; }
        match self.peek_at(1) {
            Token::RBrace => true,
            Token::Ident(_) => matches!(self.peek_at(2), Token::Colon),
            _ => false,
        }
    }

    fn parse_primary(&mut self) -> Result<Expr, String> {
        match self.peek().clone() {
            Token::Int(i)   => { self.next(); Ok(Expr::Int(i)) }
            Token::Float(f) => { self.next(); Ok(Expr::Float(f)) }
            Token::Str(s)   => { self.next(); Ok(Expr::Str(s)) }
            Token::True     => { self.next(); Ok(Expr::Bool(true)) }
            Token::False    => { self.next(); Ok(Expr::Bool(false)) }
            Token::Nil      => { self.next(); Ok(Expr::Nil) }
            Token::SelfKw   => { self.next(); Ok(Expr::Ident("self".into())) }
            // `state` is a keyword only in agent declarations; in expressions
            // (e.g. inside handlers) it is an ordinary variable name.
            Token::State    => { self.next(); Ok(Expr::Ident("state".into())) }
            // `receive` is an ordinary identifier followed by `()`;
            // parse_postfix builds the call. (A Call wrapper here made
            // `receive()` parse as Call(Call(Ident)) and run twice.)
            Token::Receive  => { self.next(); Ok(Expr::Ident("receive".into())) }
            Token::Spawn => {
                self.next();
                let name = self.expect_ident()?;
                self.expect(Token::LParen)?;
                self.expect(Token::RParen)?;
                Ok(Expr::Spawn { agent: name })
            }
            Token::SpawnOn => {
                self.next();
                self.expect(Token::LParen)?;
                let addr = self.parse_expr()?;
                self.expect(Token::Comma)?;
                let agent = self.expect_ident()?;
                self.expect(Token::LParen)?;
                self.expect(Token::RParen)?;
                self.expect(Token::RParen)?;
                Ok(Expr::SpawnOn { addr: Box::new(addr), agent })
            }
            Token::Amp => {
                self.next();
                let mutable = matches!(self.peek(), Token::Ident(n) if n == "mut");
                if mutable { self.next(); }
                let inner = self.parse_unary()?;
                Ok(Expr::Borrow { mutable, inner: Box::new(inner) })
            }
            Token::Move => {
                self.next();
                let inner = self.parse_unary()?;
                Ok(Expr::Move { inner: Box::new(inner) })
            }
            Token::Shared => {
                self.next();
                self.expect(Token::LParen)?;
                let inner = self.parse_expr()?;
                self.expect(Token::RParen)?;
                Ok(Expr::SharedOf { inner: Box::new(inner) })
            }
            Token::Manual => {
                self.next();
                self.expect(Token::LBrace)?;
                let mut body = Vec::new();
                while !self.check(&Token::RBrace) {
                    if self.eat(Token::Semi) { continue; }
                    body.push(self.parse_statement()?);
                    while self.eat(Token::Semi) {}
                }
                self.expect(Token::RBrace)?;
                Ok(Expr::ManualBlock { body })
            }
            Token::Arena => {
                self.next();
                // `arena.alloc(..)` / `arena.reset()` use `arena` as a namespace;
                // only `arena { ... }` starts a block.
                if self.check(&Token::Dot) { return Ok(Expr::Ident("arena".into())); }
                self.expect(Token::LBrace)?;
                let mut body = Vec::new();
                while !self.check(&Token::RBrace) {
                    if self.eat(Token::Semi) { continue; }
                    body.push(self.parse_statement()?);
                    while self.eat(Token::Semi) {}
                }
                self.expect(Token::RBrace)?;
                Ok(Expr::ArenaBlock { body })
            }
            Token::Fn => {
                self.next();
                let generics = if self.eat(Token::Lt) { self.parse_generic_names()? } else { Vec::new() };
                let params = self.parse_params()?;
                let ret = if self.eat(Token::Arrow) { Some(self.parse_type()?) } else { None };
                let body = self.parse_block()?;
                Ok(Expr::FnLit { generics, params, body, ret })
            }
            Token::LParen => {
                self.next();
                let e = self.parse_expr()?;
                self.expect(Token::RParen)?;
                Ok(e)
            }
            Token::LBracket => {
                self.next();
                let items = self.parse_args_until(Token::RBracket)?;
                Ok(Expr::List(items))
            }
            Token::LBrace => {
                self.next();
                let mut entries = Vec::new();
                if !self.check(&Token::RBrace) {
                    loop {
                        let k = self.parse_expr()?;
                        self.expect(Token::Colon)?;
                        let v = self.parse_expr()?;
                        entries.push((k, v));
                        if !self.eat(Token::Comma) { break; }
                    }
                }
                self.expect(Token::RBrace)?;
                Ok(Expr::Map(entries))
            }
            Token::TyTensor => {
                // `Tensor::zeros(...)` as a call site.
                self.next();
                self.expect(Token::ColonColon)?;
                let fn_name = self.expect_ident()?;
                let obj = Expr::Ident("Tensor".into());
                let member = Expr::Member { obj: Box::new(obj), name: fn_name };
                self.expect(Token::LParen)?;
                let args = self.parse_args_until(Token::RParen)?;
                Ok(Expr::Call {
                    callee: Box::new(member),
                    args,
                    type_args: Vec::new(),
                })
            }
            Token::Ident(name) => {
                self.next();
                // Only a `{}` or `{ field: ... }` after the name is a
                // struct literal; anything else (e.g. the body block
                // of `if c { ... }`) leaves a plain identifier.
                if self.looks_like_struct_lit() {
                    self.next();
                    let mut fields = Vec::new();
                    if !self.check(&Token::RBrace) {
                        loop {
                            let fname = self.expect_ident()?;
                            self.expect(Token::Colon)?;
                            let value = self.parse_expr()?;
                            fields.push((fname, value));
                            if !self.eat(Token::Comma) { break; }
                        }
                    }
                    self.expect(Token::RBrace)?;
                    Ok(Expr::StructLit { name, generics: Vec::new(), fields })
                } else {
                    Ok(Expr::Ident(name))
                }
            }
            other => Err(format!("unexpected token: {:?}", other)),
        }
    }
}