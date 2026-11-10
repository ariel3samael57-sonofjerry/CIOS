use std::collections::HashMap;

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct Place(pub Vec<String>);

impl Place {
    pub fn from_ident(n: &str) -> Self { Self(vec![n.into()]) }
    pub fn field(&self, name: &str) -> Self {
        let mut v = self.0.clone(); v.push(name.into()); Self(v)
    }
    pub fn display(&self) -> String { self.0.join(".") }
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub enum PlaceState {
    Owned,
    Borrowed { count: usize },
    Moved,
}

#[derive(Debug, Default)]
pub struct PlaceTable {
    map: HashMap<Place, PlaceState>,
}

impl PlaceTable {
    pub fn insert_owned(&mut self, p: Place) {
        self.map.insert(p, PlaceState::Owned);
    }
    pub fn state(&self, p: &Place) -> Option<PlaceState> {
        let mut path = p.0.clone();
        while !path.is_empty() {
            let probe = Place(path.clone());
            if let Some(s) = self.map.get(&probe) {
                return Some(*s);
            }
            path.pop();
        }
        None
    }
    pub fn set(&mut self, p: Place, s: PlaceState) { self.map.insert(p, s); }
    pub fn borrow(&mut self, p: &Place) -> Result<(), String> {
        match self.state(p) {
            Some(PlaceState::Owned)                 => { self.map.insert(p.clone(), PlaceState::Borrowed { count: 1 }); Ok(()) }
            Some(PlaceState::Borrowed { count })    => { self.map.insert(p.clone(), PlaceState::Borrowed { count: count + 1 }); Ok(()) }
            Some(PlaceState::Moved)                 => Err(format!("use of moved value: {}", p.display())),
            None                                    => Err(format!("unknown place: {}", p.display())),
        }
    }
    pub fn move_out(&mut self, p: &Place) -> Result<(), String> {
        match self.state(p) {
            Some(PlaceState::Owned) => { self.map.insert(p.clone(), PlaceState::Moved); Ok(()) }
            Some(PlaceState::Borrowed { .. }) => Err(format!("cannot move while borrowed: {}", p.display())),
            Some(PlaceState::Moved) => Err(format!("use of moved value: {}", p.display())),
            None => Err(format!("unknown place: {}", p.display())),
        }
    }
}