//! Type schemes for polymorphic functions. v0.8 uses a simple
//! generalization step: each function declaration produces a scheme
//! whose free metavariables are the function's quantifiers. Call sites
//! instantiate the scheme with fresh metavariables.

use std::collections::HashSet;
use crate::ty::Ty;

#[derive(Debug, Clone)]
pub struct Scheme {
    pub vars: Vec<u32>,
    pub body: Ty,
}

impl Scheme {
    pub fn mono(t: Ty) -> Self {
        Self { vars: Vec::new(), body: t }
    }

    pub fn free_metas(&self) -> HashSet<u32> {
        let mut out = HashSet::new();
        collect(&self.body, &mut out);
        out
    }
}

fn collect(t: &Ty, out: &mut HashSet<u32>) {
    match t {
        Ty::Meta(n) => { out.insert(*n); }
        Ty::List(Some(inner)) => collect(inner, out),
        Ty::List(None) => {}
        Ty::Map(k, v) => {
            if let Some(k) = k { collect(k, out); }
            if let Some(v) = v { collect(v, out); }
        }
        Ty::Ref { inner, .. } => collect(inner, out),
        Ty::Shared { inner } => collect(inner, out),
        Ty::Fn { params, ret } => {
            for p in params { collect(p, out); }
            collect(ret, out);
        }
        Ty::Struct { generics, .. } => for g in generics { collect(g, out); },
        Ty::Tensor { elem, .. } => collect(elem, out),
        _ => {}
    }
}