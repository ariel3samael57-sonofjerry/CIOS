use rept_ast::nodes::{Expr, Stmt};
use crate::place::{Place, PlaceState, PlaceTable};
use crate::region::Liveness;

#[derive(Debug, Default)]
pub struct OwnReport {
    pub errors:  Vec<String>,
    pub moves:   usize,
    pub borrows: usize,
    pub borrow_ends: Vec<(String, usize, usize)>,
}

pub struct BorrowChecker {
    places:   PlaceTable,
    liveness: Liveness,
    line:     usize,
    report:   OwnReport,
    // borrow handles: `let y = &x` records alias y -> x so that a
    // later use of y extends the borrow of x (NLL last-use tracking).
    aliases:  std::collections::HashMap<Place, Place>,
    // the place whose `move` expression is currently being checked:
    // that place's own Ident is the move itself, not a use-after-move.
    // `None` inside any other sub-expression.
    moving:   Option<Place>,
}

impl BorrowChecker {
    pub fn new() -> Self {
        Self {
            places:   PlaceTable::default(),
            liveness: Liveness::default(),
            line:     0,
            report:   OwnReport::default(),
            aliases:  std::collections::HashMap::new(),
            moving:   None,
        }
    }

    pub fn run(mut self, stmts: &[Stmt]) -> OwnReport {
        self.liveness.enter_scope();
        for s in stmts { self.check_stmt(s); }
        self.liveness.exit_scope();
        for b in &self.liveness.borrows {
            self.report.borrow_ends.push((
                b.place.display(),
                b.start_line,
                b.last_use_line,
            ));
        }
        self.report
    }

    fn check_stmt(&mut self, s: &Stmt) {
        self.line += 1;
        match s {
            Stmt::Let { name, value, .. } => {
                match value {
                    // `let y = &x` — open the borrow once, record the
                    // alias y -> x, and recurse only into the target
                    // (check_expr would otherwise open it a second time).
                    Expr::Borrow { inner, mutable } => {
                        if let Some(place) = self.expr_as_place(inner) {
                            self.liveness.open(self.line, place.clone(), *mutable);
                            if let Err(e) = self.places.borrow(&place) {
                                self.report.errors.push(e);
                            } else {
                                self.report.borrows += 1;
                            }
                            self.aliases.insert(Place::from_ident(name), place);
                        }
                        self.check_expr(inner);
                    }
                    Expr::Move { inner } => {
                        let mv = self.expr_as_place(inner).map(|place| {
                            self.nll_move(&place);
                            place
                        });
                        let saved = self.moving.take();
                        self.moving = mv;
                        self.check_expr(inner);
                        self.moving = saved;
                    }
                    _ => self.check_expr(value),
                }
                self.places.insert_owned(Place::from_ident(name));
            }
            Stmt::Fn { name, params, body, self_ty, .. } => {
                let mut inner = BorrowChecker::new();
                if self_ty.is_some() {
                    inner.places.insert_owned(Place::from_ident("self"));
                }
                for (p, _) in params { inner.places.insert_owned(Place::from_ident(p)); }
                inner.liveness.enter_scope();
                for s in body { inner.check_stmt(s); }
                inner.liveness.exit_scope();
                self.report.errors.extend(inner.report.errors);
                self.report.moves  += inner.report.moves;
                self.report.borrows += inner.report.borrows;
                self.report.borrow_ends.extend(inner.report.borrow_ends);
                self.places.insert_owned(Place::from_ident(name));
            }
            Stmt::Agent { .. } => {}
            Stmt::Struct { name, .. } => {
                self.places.insert_owned(Place::from_ident(name));
            }
            Stmt::If { cond, then, els } => {
                self.check_expr(cond);
                self.liveness.enter_scope();
                for s in then { self.check_stmt(s); }
                self.liveness.exit_scope();
                if let Some(e) = els {
                    self.liveness.enter_scope();
                    for s in e { self.check_stmt(s); }
                    self.liveness.exit_scope();
                }
            }
            Stmt::While { cond, body } => {
                self.check_expr(cond);
                self.liveness.enter_scope();
                for s in body { self.check_stmt(s); }
                self.liveness.exit_scope();
            }
            Stmt::For { var, iter, body } => {
                self.check_expr(iter);
                self.places.insert_owned(Place::from_ident(var));
                self.liveness.enter_scope();
                for s in body { self.check_stmt(s); }
                self.liveness.exit_scope();
            }
            Stmt::Return(e) => { if let Some(e) = e { self.check_expr(e); } }
            Stmt::Expr(e) => { self.check_expr(e); }
        }
    }

    fn check_expr(&mut self, e: &Expr) {
        match e {
            Expr::Ident(n) => {
                let p = Place::from_ident(n);
                self.liveness.touch(self.line, &p);
                // Using a borrow handle (y) counts as a use of the
                // borrowed place (x): extend x's borrow last-use line.
                if let Some(borrowed) = self.aliases.get(&p).cloned() {
                    self.liveness.touch(self.line, &borrowed);
                }
                if self.moving.as_ref() != Some(&p) {
                    if let Some(PlaceState::Moved) = self.places.state(&p) {
                        self.report.errors.push(format!("use of moved value: {}", p.display()));
                    }
                }
            }
            Expr::Member { obj, name } => {
                if let Some(p) = self.expr_as_place(obj).map(|p| p.field(name)) {
                    self.liveness.touch(self.line, &p);
                }
                self.check_expr(obj);
            }
            Expr::Borrow { inner, mutable } => {
                if let Some(place) = self.expr_as_place(inner) {
                    let scope = *self.liveness.scope_stack.last().unwrap_or(&0);
                    if *mutable && self.liveness.live_mut_at(self.line, scope, &place) {
                        self.report.errors.push(format!(
                            "cannot create &mut {}: another mutable borrow is live",
                            place.display()));
                    }
                    if !*mutable && self.liveness.live_mut_at(self.line, scope, &place) {
                        self.report.errors.push(format!(
                            "cannot read {} while &mut {} is live",
                            place.display(), place.display()));
                    }
                    self.liveness.open(self.line, place.clone(), *mutable);
                    if let Err(e) = self.places.borrow(&place) {
                        self.report.errors.push(e);
                    } else {
                        self.report.borrows += 1;
                    }
                }
                self.check_expr(inner);
            }
            Expr::Move { inner } => {
                let mv = self.expr_as_place(inner).map(|place| {
                    self.nll_move(&place);
                    place
                });
                let saved = self.moving.take();
                self.moving = mv;
                self.check_expr(inner);
                self.moving = saved;
            }
            Expr::StructLit { fields, .. } => {
                for (_, v) in fields { self.check_expr(v); }
            }
            Expr::ManualBlock { body } => {
                self.liveness.enter_scope();
                for s in body { self.check_stmt(s); }
                self.liveness.exit_scope();
            }
            Expr::Unary { rhs, .. } => self.check_expr(rhs),
            Expr::Deref { inner } => self.check_expr(inner),
            Expr::Binary { lhs, rhs, .. } => { self.check_expr(lhs); self.check_expr(rhs); }
            Expr::Assign { target, value } => { self.check_expr(target); self.check_expr(value); }
            Expr::Call { callee, args, .. } => {
                self.check_expr(callee);
                for a in args { self.check_expr(a); }
            }
            Expr::Index { obj, idx } => { self.check_expr(obj); self.check_expr(idx); }
            Expr::Send { target, msg } => { self.check_expr(target); self.check_expr(msg); }
            Expr::Spawn { .. } | Expr::SpawnOn { .. } => {}
            Expr::FnLit { body, .. } => {
                self.liveness.enter_scope();
                for s in body { self.check_stmt(s); }
                self.liveness.exit_scope();
            }
            Expr::SharedOf { inner } => self.check_expr(inner),
            Expr::Range { start, end, .. } => { self.check_expr(start); self.check_expr(end); }
            _ => {}
        }
    }

    /// Move `place` with NLL semantics: borrows whose last use is before
    /// this line are dead and do not block the move.
    fn nll_move(&mut self, place: &Place) {
        if let Some(PlaceState::Moved) = self.places.state(place) {
            self.report.errors.push(format!("use of moved value: {}", place.display()));
            return;
        }
        let scope = *self.liveness.scope_stack.last().unwrap_or(&0);
        if self.liveness.live_at(self.line, scope, place) {
            if let Err(e) = self.places.move_out(place) {
                self.report.errors.push(e);
            } else {
                self.report.moves += 1;
            }
        } else {
            // All overlapping borrows ended before this line (NLL):
            // the move is legal; force the place to Moved.
            self.places.set(place.clone(), PlaceState::Moved);
            self.report.moves += 1;
        }
    }

    fn expr_as_place(&self, e: &Expr) -> Option<Place> {
        match e {
            Expr::Ident(n) => Some(Place::from_ident(n)),
            Expr::Member { obj, name } => self.expr_as_place(obj).map(|p| p.field(name)),
            _ => None,
        }
    }
}