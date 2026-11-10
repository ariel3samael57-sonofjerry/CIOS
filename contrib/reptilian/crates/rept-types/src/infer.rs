use std::collections::HashMap;
use crate::ty::Ty;

pub struct InferState {
    pub(crate) next: u32,
    subs: HashMap<u32, Ty>,
}

impl InferState {
    pub fn new() -> Self { Self { next: 0, subs: HashMap::new() } }

    pub fn fresh(&mut self) -> Ty {
        let m = self.next;
        self.next += 1;
        Ty::Meta(m)
    }

    pub fn next_id(&self) -> u32 { self.next }

    pub fn resolve(&self, t: &Ty) -> Ty {
        match t {
            Ty::Meta(n) => match self.subs.get(n) {
                Some(t) => self.resolve(t),
                None    => t.clone(),
            },
            Ty::List(Some(inner)) => Ty::List(Some(Box::new(self.resolve(inner)))),
            Ty::List(None)        => Ty::List(None),
            Ty::Map(k, v) => Ty::Map(
                k.as_ref().map(|x| Box::new(self.resolve(x))),
                v.as_ref().map(|x| Box::new(self.resolve(x))),
            ),
            Ty::Ref { mutable, inner } => Ty::Ref {
                mutable: *mutable,
                inner: Box::new(self.resolve(inner)),
            },
            Ty::Shared { inner } => Ty::Shared { inner: Box::new(self.resolve(inner)) },
            Ty::Fn { params, ret } => Ty::Fn {
                params: params.iter().map(|p| self.resolve(p)).collect(),
                ret: Box::new(self.resolve(ret)),
            },
            Ty::Struct { name, generics } => Ty::Struct {
                name: name.clone(),
                generics: generics.iter().map(|g| self.resolve(g)).collect(),
            },
            Ty::Tensor { elem, shape } => Ty::Tensor {
                elem: Box::new(self.resolve(elem)),
                shape: shape.clone(),
            },
            Ty::MemoryMap => Ty::MemoryMap,
            other => other.clone(),
        }
    }

    pub fn unify(&mut self, a: &Ty, b: &Ty) -> Result<(), String> {
        let a = self.resolve(a);
        let b = self.resolve(b);
        if a == b { return Ok(()); }
        match (&a, &b) {
            (Ty::Meta(n), other) | (other, Ty::Meta(n)) => {
                if let Ty::Meta(m) = other { if m == n { return Ok(()); } }
                if occurs(*n, other) {
                    return Err(format!("infinite type: {:?} occurs in {:?}", a, b));
                }
                self.subs.insert(*n, other.clone());
                Ok(())
            }
            (Ty::Int, Ty::Int) | (Ty::Float, Ty::Float) | (Ty::Str, Ty::Str)
            | (Ty::Bool, Ty::Bool) | (Ty::Nil, Ty::Nil) | (Ty::MemoryMap, Ty::MemoryMap)
            | (Ty::Any, _) | (_, Ty::Any) => Ok(()),
            (Ty::List(a), Ty::List(b)) => match (a, b) {
                (Some(a), Some(b)) => self.unify(a, b),
                _ => Ok(()),
            },
            (Ty::Tensor { elem: ae, shape: as_ }, Ty::Tensor { elem: be, shape: bs }) => {
                if as_ != bs { return Err("tensor shape mismatch".into()); }
                self.unify(ae, be)
            }
            (Ty::Ref { inner: ai, .. }, Ty::Ref { inner: bi, .. }) => self.unify(ai, bi),
            (Ty::Shared { inner: ai }, Ty::Shared { inner: bi }) => self.unify(ai, bi),
            (Ty::Fn { params: ap, ret: ar }, Ty::Fn { params: bp, ret: br }) => {
                if ap.len() != bp.len() {
                    return Err(format!("fn arity mismatch: {} vs {}", ap.len(), bp.len()));
                }
                for (x, y) in ap.iter().zip(bp.iter()) { self.unify(x, y)?; }
                self.unify(ar, br)
            }
            (Ty::Struct { name: an, generics: ag }, Ty::Struct { name: bn, generics: bg }) => {
                if an != bn { return Err(format!("struct mismatch: {} vs {}", an, bn)); }
                if ag.len() != bg.len() { return Err("generic arity mismatch".into()); }
                for (x, y) in ag.iter().zip(bg.iter()) { self.unify(x, y)?; }
                Ok(())
            }
            (Ty::Var { .. }, _) | (_, Ty::Var { .. }) => Ok(()),
            _ => Err(format!("cannot unify {:?} with {:?}", a, b)),
        }
    }
}

fn occurs(m: u32, t: &Ty) -> bool {
    match t {
        Ty::Meta(n) => *n == m,
        Ty::List(Some(inner)) => occurs(m, inner),
        Ty::List(None) => false,
        Ty::Map(k, v) => {
            k.as_ref().map(|k| occurs(m, k)).unwrap_or(false)
                || v.as_ref().map(|v| occurs(m, v)).unwrap_or(false)
        }
        Ty::Ref { inner, .. } => occurs(m, inner),
        Ty::Shared { inner } => occurs(m, inner),
        Ty::Fn { params, ret } => params.iter().any(|p| occurs(m, p)) || occurs(m, ret),
        Ty::Struct { generics, .. } => generics.iter().any(|g| occurs(m, g)),
        Ty::Tensor { elem, .. } => occurs(m, elem),
        Ty::MemoryMap => false,
        _ => false,
    }
}

impl Default for InferState { fn default() -> Self { Self::new() } }