use std::collections::HashMap;
use std::sync::{Arc, RwLock};

use rept_ast::nodes::{Handler, Stmt};

#[derive(Clone, Debug)]
pub struct AgentSpec {
    pub name:     String,
    pub state:    Vec<(String, Stmt)>,
    pub handlers: Vec<Handler>,
}

#[derive(Clone, Default)]
pub struct Registry(Arc<RwLock<HashMap<String, AgentSpec>>>);

impl Registry {
    pub fn new() -> Self { Self::default() }
    pub fn register(&self, spec: AgentSpec) {
        self.0.write().unwrap().insert(spec.name.clone(), spec);
    }
    pub fn get(&self, name: &str) -> Option<AgentSpec> {
        self.0.read().unwrap().get(name).cloned()
    }
}