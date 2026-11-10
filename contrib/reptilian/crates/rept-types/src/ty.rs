use rept_ast::nodes::TypeAnn;

#[derive(Debug, Clone, PartialEq)]
pub enum Ty {
    Int, Float, Str, Bool, Nil, Any,
    List(Option<Box<Ty>>),
    Map(Option<Box<Ty>>, Option<Box<Ty>>),
    Ref    { mutable: bool, inner: Box<Ty> },
    Shared { inner: Box<Ty> },
    Fn     { params: Vec<Ty>, ret: Box<Ty> },
    Struct { name: String, generics: Vec<Ty> },
    Tensor { elem: Box<Ty>, shape: Vec<usize> },
    MemoryMap,
    Var    { name: String },
    Meta(u32),
}

impl Ty {
    pub fn from_ann(a: &TypeAnn) -> Self {
        match a {
            TypeAnn::Int   => Ty::Int,
            TypeAnn::Float => Ty::Float,
            TypeAnn::Str   => Ty::Str,
            TypeAnn::Bool  => Ty::Bool,
            TypeAnn::Nil   => Ty::Nil,
            TypeAnn::Any   => Ty::Any,
            TypeAnn::Inferred => Ty::Any,
            TypeAnn::List { elem } => Ty::List(elem.as_ref().map(|b| Box::new(Ty::from_ann(b)))),
            TypeAnn::Map { key, val } => Ty::Map(
                key.as_ref().map(|b| Box::new(Ty::from_ann(b))),
                val.as_ref().map(|b| Box::new(Ty::from_ann(b))),
            ),
            TypeAnn::Ref { mutable, inner } => Ty::Ref {
                mutable: *mutable,
                inner: Box::new(Ty::from_ann(inner)),
            },
            TypeAnn::Shared { inner } => Ty::Shared { inner: Box::new(Ty::from_ann(inner)) },
            TypeAnn::Fn { params, ret } => Ty::Fn {
                params: params.iter().map(Ty::from_ann).collect(),
                ret: Box::new(Ty::from_ann(ret)),
            },
            TypeAnn::Struct { name, generics } => {
                if name == "MemoryMap" {
                    Ty::MemoryMap
                } else {
                    Ty::Struct {
                        name: name.clone(),
                        generics: generics.iter().map(Ty::from_ann).collect(),
                    }
                }
            }
            TypeAnn::Tensor { elem, shape } => Ty::Tensor {
                elem: Box::new(Ty::from_ann(elem)),
                shape: shape.clone(),
            },
            TypeAnn::Var { name } => Ty::Var { name: name.clone() },
        }
    }

    pub fn is_compatible(&self, other: &Ty) -> bool {
        if self == other || matches!(self, Ty::Any) || matches!(other, Ty::Any) { return true; }
        if matches!(self, Ty::Var { .. }) || matches!(other, Ty::Var { .. }) { return true; }
        if matches!(self, Ty::Meta(_)) || matches!(other, Ty::Meta(_)) { return true; }
        match (self, other) {
            (Ty::Ref { inner: a, .. }, b) => a.is_compatible(b),
            (a, Ty::Ref { inner: b, .. }) => a.is_compatible(b),
            (Ty::Shared { inner: a }, b)  => a.is_compatible(b),
            (a, Ty::Shared { inner: b })  => a.is_compatible(b),
            (Ty::List(a), Ty::List(b)) => match (a, b) {
                (Some(a), Some(b)) => a.is_compatible(b),
                _ => true,
            },
            (Ty::Tensor { elem: ae, shape: as_ }, Ty::Tensor { elem: be, shape: bs }) =>
                ae.is_compatible(be) && as_ == bs,
            (Ty::Struct { name: a, generics: ga }, Ty::Struct { name: b, generics: gb }) =>
                a == b
                    && ga.len() == gb.len()
                    && ga.iter().zip(gb.iter()).all(|(x, y)| x.is_compatible(y)),
            _ => false,
        }
    }
}