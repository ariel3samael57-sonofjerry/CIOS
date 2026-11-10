use crate::place::Place;

#[derive(Debug, Clone)]
pub struct Borrow {
    pub place:         Place,
    pub mutable:       bool,
    pub start_line:    usize,
    pub last_use_line: usize,
    pub scope:         usize,
}

#[derive(Debug, Default)]
pub struct Liveness {
    pub borrows: Vec<Borrow>,
    pub scope_stack: Vec<usize>,
    next_scope: usize,
}

impl Liveness {
    pub fn enter_scope(&mut self) -> usize {
        let s = self.next_scope;
        self.next_scope += 1;
        self.scope_stack.push(s);
        s
    }
    pub fn exit_scope(&mut self) { self.scope_stack.pop(); }
    fn current_scope(&self) -> usize { *self.scope_stack.last().unwrap_or(&0) }

    pub fn open(&mut self, line: usize, place: Place, mutable: bool) {
        self.borrows.push(Borrow {
            place, mutable, start_line: line, last_use_line: line,
            scope: self.current_scope(),
        });
    }
    pub fn touch(&mut self, line: usize, place: &Place) {
        for b in self.borrows.iter_mut() {
            if b.place == *place || place_is_prefix(&b.place, place) {
                b.last_use_line = line;
            }
        }
    }
    pub fn end_line(&self, start_line: usize) -> Option<usize> {
        self.borrows.iter()
            .find(|b| b.start_line == start_line)
            .map(|b| b.last_use_line)
    }
    pub fn live_at(&self, line: usize, scope: usize, place: &Place) -> bool {
        self.borrows.iter().any(|b| {
            b.scope == scope
                && b.last_use_line >= line
                && places_overlap(&b.place, place)
        })
    }
    pub fn live_mut_at(&self, line: usize, scope: usize, place: &Place) -> bool {
        self.borrows.iter().any(|b| {
            b.scope == scope
                && b.mutable
                && b.last_use_line >= line
                && places_overlap(&b.place, place)
        })
    }
}

pub fn places_overlap(a: &Place, b: &Place) -> bool {
    let n = a.0.len().min(b.0.len());
    a.0[..n] == b.0[..n]
}

fn place_is_prefix(a: &Place, b: &Place) -> bool {
    a.0.len() <= b.0.len() && a.0.iter().zip(b.0.iter()).all(|(x, y)| x == y)
}