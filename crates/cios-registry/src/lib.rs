use std::collections::HashMap;
use std::sync::Mutex;

pub struct Crate {
    pub name: String,
    pub version: String,
    pub checksum: String,
}

pub struct Registry {
    crates: Mutex<HashMap<String, Crate>>,
}

impl Registry {
    pub fn new() -> Self {
        Self {
            crates: Mutex::new(HashMap::new()),
        }
    }

    pub fn add(&self, name: &str, version: &str, checksum: &str) {
        let mut map = self.crates.lock().unwrap();
        map.insert(
            name.to_string(),
            Crate {
                name: name.to_string(),
                version: version.to_string(),
                checksum: checksum.to_string(),
            },
        );
    }

    pub fn get(&self, name: &str) -> Option<Crate> {
        let map = self.crates.lock().unwrap();
        map.get(name).cloned()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_registry_add_get() {
        let reg = Registry::new();
        reg.add("test-crate", "1.0.0", "abc123");
        let c = reg.get("test-crate").unwrap();
        assert_eq!(c.name, "test-crate");
        assert_eq!(c.version, "1.0.0");
        assert_eq!(c.checksum, "abc123");
    }
}
