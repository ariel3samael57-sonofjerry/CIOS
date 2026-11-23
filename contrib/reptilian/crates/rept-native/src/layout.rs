//! Struct and type layouts for the native backend.
//!
//! Layout rules (v0.8):
//!   - Int    -> i64, 8 bytes, align 8
//!   - Float  -> f64, 8 bytes, align 8
//!   - Bool   -> i8,  1 byte,  align 1
//!   - Str    -> { i8*, i64 }, 16 bytes, align 8
//!   - Struct -> fields in declaration order, no padding rules beyond
//!               Cranelift's natural ABI, size <= 128 bytes
//!
//! Structs larger than 128 bytes are passed by pointer, not value.
//! This is the only layout rule v0.8 enforces.

use rept_ast::nodes::{Stmt, TypeAnn};

#[derive(Debug, Clone, Copy, PartialEq)]
pub enum ScalarTy { Int, Float, Bool }

#[derive(Debug, Clone, Copy, PartialEq)]
pub enum LayoutTy {
    Scalar(ScalarTy),
    Str,
    Struct(usize), // index into the program's struct table
    Unit,
    /// Raw pointer (i64). Currently only produced for the `MemoryMap`
    /// kernel parameter; member access on it lowers to the
    /// `rept_mmap_*` freestanding helpers.
    Ptr,
}

impl LayoutTy {
    pub fn byte_size(&self) -> usize {
        match self {
            LayoutTy::Scalar(ScalarTy::Int)   => 8,
            LayoutTy::Scalar(ScalarTy::Float) => 8,
            LayoutTy::Scalar(ScalarTy::Bool)  => 1,
            LayoutTy::Str                     => 16,
            LayoutTy::Struct(_)               => 0, // filled by LayoutTable
            LayoutTy::Unit                    => 0,
            LayoutTy::Ptr                     => 8,
        }
    }
}

#[derive(Debug, Clone)]
pub struct StructLayout {
    pub name:   String,
    pub fields: Vec<(String, LayoutTy)>,
    pub size:   usize,
    pub align:  usize,
}

#[derive(Debug, Default)]
pub struct LayoutTable {
    pub structs: Vec<StructLayout>,
    by_name: std::collections::HashMap<String, usize>,
}

impl LayoutTable {
    pub fn build(stmts: &[Stmt]) -> Result<Self, String> {
        let mut t = Self::default();
        // Pass 1: register struct names + declared field types.
        for s in stmts {
            if let Stmt::Struct { name, fields, .. } = s {
                let mut layout_fields = Vec::new();
                let mut size = 0usize;
                let mut align = 1usize;
                for (fname, fty) in fields {
                    let lt = t.ann_to_layout(fty, &t)?;
                    let (fsz, fal) = t.size_align(lt, &t)?;
                    size  += fsz;
                    align  = align.max(fal);
                    layout_fields.push((fname.clone(), lt));
                }
                t.by_name.insert(name.clone(), t.structs.len());
                t.structs.push(StructLayout {
                    name: name.clone(),
                    fields: layout_fields,
                    size,
                    align,
                });
            }
        }
        Ok(t)
    }

    pub fn lookup(&self, name: &str) -> Option<&StructLayout> {
        self.by_name.get(name).and_then(|i| self.structs.get(*i))
    }

    /// Index of a struct in the table (used for the `__struct`
    /// marker the emitter stores for struct locals).
    pub fn index_of(&self, name: &str) -> Option<usize> {
        self.by_name.get(name).copied()
    }

    fn ann_to_layout(&self, t: &TypeAnn, table: &LayoutTable) -> Result<LayoutTy, String> {
        match t {
            TypeAnn::Int   => Ok(LayoutTy::Scalar(ScalarTy::Int)),
            TypeAnn::Float => Ok(LayoutTy::Scalar(ScalarTy::Float)),
            TypeAnn::Bool  => Ok(LayoutTy::Scalar(ScalarTy::Bool)),
            TypeAnn::Str   => Ok(LayoutTy::Str),
            TypeAnn::Struct { name, .. } => {
                if let Some(i) = table.by_name.get(name) {
                    Ok(LayoutTy::Struct(*i))
                } else {
                    Err(format!("layout: unknown struct {}", name))
                }
            }
            other => Err(format!(
                "layout: struct fields of type {:?} are not supported natively (only Int, Float, Bool, Str, and structs)",
                other
            )),
        }
    }

    fn size_align(&self, t: LayoutTy, table: &LayoutTable) -> Result<(usize, usize), String> {
        match t {
            LayoutTy::Scalar(ScalarTy::Int)   => Ok((8, 8)),
            LayoutTy::Scalar(ScalarTy::Float) => Ok((8, 8)),
            LayoutTy::Scalar(ScalarTy::Bool)  => Ok((1, 1)),
            LayoutTy::Str                     => Ok((16, 8)),
            LayoutTy::Struct(i) => {
                let s = table.structs.get(i).ok_or("layout: bad struct index")?;
                Ok((s.size, s.align))
            }
            LayoutTy::Unit => Ok((0, 1)),
            LayoutTy::Ptr => Ok((8, 8)),
        }
    }
}