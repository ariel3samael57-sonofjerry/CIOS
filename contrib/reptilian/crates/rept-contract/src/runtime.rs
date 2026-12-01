use std::collections::BTreeMap;
use serde::{Deserialize, Serialize};
use thiserror::Error;
use rept_vm::{ExecutionReceipt, Vm, VmError};
use crate::compiler::CompiledContract;

#[derive(Debug, Error, PartialEq, Eq)]
pub enum ContractError {
    #[error("contract deployment failed: {0}")]
    Deployment(String),
    #[error("function does not exist")]
    UnknownFunction,
    #[error("function is private")]
    PrivateFunction,
    #[error("VM execution failed: {0}")]
    Vm(#[from] VmError),
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct ContractValue {
    pub name: String,
    pub value: i64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ContractReceipt {
    pub contract: String,
    pub function: String,
    pub return_value: Option<i64>,
    pub gas_used: u64,
    pub steps: u64,
    pub logs: Vec<rept_vm::LogEntry>,
}

pub struct ContractInstance {
    name: String,
    abi: crate::ContractAbi,
    functions: BTreeMap<String, rept_vm::Program>,
    vm: Vm,
}

impl ContractInstance {
    pub fn deploy(compiled: CompiledContract, gas_limit: u64) -> Result<Self, ContractError> {
        let mut vm = Vm::default();
        vm.execute(&compiled.initialization, gas_limit)
            .map_err(|e| ContractError::Deployment(e.to_string()))?;
        Ok(Self {
            name: compiled.abi.name.clone(),
            abi: compiled.abi,
            functions: compiled.functions,
            vm,
        })
    }

    /// `external=true` enforces the ABI visibility flag. Internal cross-function
    /// calls are intentionally not exposed in this release.
    pub fn call(&mut self, function: &str, external: bool, gas_limit: u64) -> Result<ContractReceipt, ContractError> {
        let meta = self.abi.functions.iter().find(|f| f.name == function)
            .ok_or(ContractError::UnknownFunction)?;
        if external && !meta.public { return Err(ContractError::PrivateFunction); }
        let program = self.functions.get(function).ok_or(ContractError::UnknownFunction)?;
        let result: ExecutionReceipt = self.vm.execute(program, gas_limit)?;
        Ok(ContractReceipt {
            contract: self.name.clone(),
            function: function.to_string(),
            return_value: result.return_value,
            gas_used: result.gas_used,
            steps: result.steps,
            logs: result.logs,
        })
    }

    pub fn abi(&self) -> &crate::ContractAbi { &self.abi }

    pub fn state_snapshot(&self) -> Vec<ContractValue> {
        self.abi.states.iter().map(|state| {
            let key = decode_hex(&state.key_hex);
            ContractValue { name: state.name.clone(), value: self.vm.get(&key).unwrap_or(0) }
        }).collect()
    }
}

fn decode_hex(s: &str) -> Vec<u8> {
    let bytes = s.as_bytes();
    let mut out = Vec::with_capacity(bytes.len() / 2);
    for pair in bytes.chunks_exact(2) {
        let hi = (pair[0] as char).to_digit(16).unwrap_or(0);
        let lo = (pair[1] as char).to_digit(16).unwrap_or(0);
        out.push(((hi << 4) | lo) as u8);
    }
    out
}
