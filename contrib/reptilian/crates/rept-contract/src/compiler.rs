use std::collections::{BTreeMap, BTreeSet};
use serde::{Deserialize, Serialize};
use thiserror::Error;
use rept_vm::{Instruction, Program};
use crate::parser::{parse, ContractDecl, InstructionDecl, ParseError, Visibility};

#[derive(Debug, Error)]
pub enum CompileError {
    #[error(transparent)]
    Parse(#[from] ParseError),
    #[error("unknown state variable `{0}`")]
    UnknownState(String),
    #[error("function `{0}` must end with halt")]
    MissingHalt(String),
    #[error("VM verifier rejected function `{function}`: {source}")]
    InvalidProgram { function: String, source: rept_vm::VmError },
    #[error("duplicate or invalid contract metadata")]
    InvalidMetadata,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct ContractStateAbi {
    pub name: String,
    pub key_hex: String,
    pub initial_value: i64,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct ContractFunctionAbi {
    pub name: String,
    pub public: bool,
    pub inputs: Vec<String>,
    pub output: String,
    pub bytecode_version: u16,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct ContractAbi {
    pub abi_version: u16,
    pub name: String,
    pub vm: String,
    pub states: Vec<ContractStateAbi>,
    pub functions: Vec<ContractFunctionAbi>,
}

#[derive(Debug, Clone)]
pub struct CompiledContract {
    pub abi: ContractAbi,
    pub initialization: Program,
    pub functions: BTreeMap<String, Program>,
}

pub fn compile(source: &str) -> Result<CompiledContract, CompileError> {
    let contract = parse(source)?;
    compile_decl(contract)
}

fn compile_decl(contract: ContractDecl) -> Result<CompiledContract, CompileError> {
    let mut state_keys = BTreeMap::new();
    let mut states = Vec::new();
    let mut init = Vec::new();
    for state in &contract.states {
        let key = storage_key(&contract.name, &state.name);
        state_keys.insert(state.name.clone(), key.clone());
        states.push(ContractStateAbi {
            name: state.name.clone(),
            key_hex: hex(&key),
            initial_value: state.initial,
        });
        init.push(Instruction::Push(state.initial));
        init.push(Instruction::Store(key));
    }
    init.push(Instruction::Halt);
    let initialization = Program { instructions: init };
    initialization.verify().map_err(|source| CompileError::InvalidProgram {
        function: "__init".into(), source
    })?;

    let declared: BTreeSet<String> = state_keys.keys().cloned().collect();
    let mut functions = BTreeMap::new();
    let mut abi_functions = Vec::new();
    for function in &contract.functions {
        let mut code = Vec::new();
        for ins in &function.instructions {
            code.push(match ins {
                InstructionDecl::Push(n) => Instruction::Push(*n),
                InstructionDecl::Load(name) => Instruction::Load(
                    state_keys.get(name).ok_or_else(|| CompileError::UnknownState(name.clone()))?.clone()
                ),
                InstructionDecl::Store(name) => Instruction::Store(
                    state_keys.get(name).ok_or_else(|| CompileError::UnknownState(name.clone()))?.clone()
                ),
                InstructionDecl::Add => Instruction::Add,
                InstructionDecl::Sub => Instruction::Sub,
                InstructionDecl::Mul => Instruction::Mul,
                InstructionDecl::Div => Instruction::Div,
                InstructionDecl::Equal => Instruction::Equal,
                InstructionDecl::LessThan => Instruction::LessThan,
                InstructionDecl::Dup => Instruction::Dup,
                InstructionDecl::Drop => Instruction::Drop,
                InstructionDecl::Emit(topic) => Instruction::Emit(topic.as_bytes().to_vec()),
                InstructionDecl::Halt => Instruction::Halt,
            });
        }
        if !matches!(code.last(), Some(Instruction::Halt)) {
            return Err(CompileError::MissingHalt(function.name.clone()));
        }
        let program = Program { instructions: code };
        program.verify().map_err(|source| CompileError::InvalidProgram {
            function: function.name.clone(), source
        })?;
        functions.insert(function.name.clone(), program);
        abi_functions.push(ContractFunctionAbi {
            name: function.name.clone(),
            public: matches!(function.visibility, Visibility::Public),
            inputs: Vec::new(),
            output: "i64".into(),
            bytecode_version: rept_vm::BYTECODE_VERSION,
        });
    }
    if states.iter().any(|s| s.name.is_empty()) || abi_functions.len() != functions.len() {
        return Err(CompileError::InvalidMetadata);
    }
    let _ = declared;
    Ok(CompiledContract {
        abi: ContractAbi {
            abi_version: 1,
            name: contract.name,
            vm: "RVM1".into(),
            states,
            functions: abi_functions,
        },
        initialization,
        functions,
    })
}

pub(crate) fn storage_key(contract: &str, state: &str) -> Vec<u8> {
    let mut key = b"rept:contract:".to_vec();
    key.extend_from_slice(contract.as_bytes());
    key.push(b':');
    key.extend_from_slice(state.as_bytes());
    key
}

fn hex(bytes: &[u8]) -> String {
    const H: &[u8; 16] = b"0123456789abcdef";
    let mut out = String::with_capacity(bytes.len() * 2);
    for b in bytes { out.push(H[(b >> 4) as usize] as char); out.push(H[(b & 15) as usize] as char); }
    out
}
