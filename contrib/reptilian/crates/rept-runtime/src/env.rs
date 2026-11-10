use crate::value::Value;
use std::collections::HashMap;
use std::sync::{Arc, Mutex};

#[derive(Clone)]
pub struct Env(Arc<Mutex<EnvData>>);

struct EnvData {
    vars:   HashMap<String, Value>,
    parent: Option<Env>,
}

impl Env {
    pub fn new() -> Self {
        Self(Arc::new(Mutex::new(EnvData {
            vars: HashMap::new(),
            parent: None,
        })))
    }

    pub fn child(&self) -> Self {
        Self(Arc::new(Mutex::new(EnvData {
            vars: HashMap::new(),
            parent: Some(self.clone()),
        })))
    }

    pub fn snapshot(&self) -> Self {
        let fresh = Env::new();
        for (k, v) in self.visible_bindings() {
            fresh.define(k, v);
        }
        fresh
    }

    pub fn define(&self, name: String, value: Value) {
        self.0.lock().unwrap().vars.insert(name, value);
    }

    pub fn lookup(&self, name: &str) -> Option<Value> {
        let mut cur = Some(self.clone());
        while let Some(e) = cur {
            let d = e.0.lock().unwrap();
            if let Some(v) = d.vars.get(name) { return Some(v.clone()); }
            cur = d.parent.clone();
        }
        None
    }

    pub fn assign(&self, name: &str, value: Value) -> Result<(), String> {
        let mut cur = Some(self.clone());
        while let Some(e) = cur {
            let mut d = e.0.lock().unwrap();
            if d.vars.contains_key(name) {
                d.vars.insert(name.into(), value);
                return Ok(());
            }
            cur = d.parent.clone();
        }
        Err(format!("undefined variable: {}", name))
    }

    fn visible_bindings(&self) -> HashMap<String, Value> {
        let mut chain = Vec::new();
        let mut cur = Some(self.clone());
        while let Some(e) = cur {
            chain.push(e.clone());
            cur = e.0.lock().unwrap().parent.clone();
        }
        let mut out = HashMap::new();
        for e in chain.into_iter().rev() {
            let d = e.0.lock().unwrap();
            for (k, v) in d.vars.iter() {
                out.insert(k.clone(), v.clone());
            }
        }
        out
    }
}

impl Default for Env { fn default() -> Self { Self::new() } }
