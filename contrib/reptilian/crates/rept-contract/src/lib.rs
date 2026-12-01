//! Reptilian 1.4 experimental contract language and execution wrapper.
//!
//! This is a deliberately small, deterministic, stack-oriented contract DSL.
//! It compiles only to the existing RVM1 instruction set. It does not execute
//! general Reptilian code and does not add host calls to the VM.

mod compiler;
mod parser;
mod runtime;
mod sol_emit;

pub use compiler::{compile, CompiledContract, ContractAbi, ContractFunctionAbi, ContractStateAbi};
pub use parser::{parse, ContractDecl, FunctionDecl, InstructionDecl, StateDecl, Visibility};
pub use runtime::{ContractError, ContractInstance, ContractReceipt, ContractValue};
pub use sol_emit::emit_erc20_solidity;

#[cfg(test)]
mod tests {
    use super::*;

    const SOURCE: &str = r#"
        contract Counter {
            state count: i64 = 0;

            public fn increment() -> i64 {
                load count;
                push 1;
                add;
                store count;
                load count;
                emit "CounterIncremented";
                halt;
            }

            public fn get() -> i64 {
                load count;
                halt;
            }

            private fn reset() -> i64 {
                push 0;
                store count;
                load count;
                halt;
            }
        }
    "#;

    #[test]
    fn compile_generates_abi_and_bytecode() {
        let compiled = compile(SOURCE).unwrap();
        assert_eq!(compiled.abi.name, "Counter");
        assert_eq!(compiled.abi.functions.len(), 3);
        assert_eq!(compiled.abi.functions[0].name, "increment");
        assert!(!compiled.abi.functions[2].public);
        assert!(!compiled.functions["increment"].encode().unwrap().is_empty());
    }

    #[test]
    fn deployment_and_calls_keep_state() {
        let compiled = compile(SOURCE).unwrap();
        let mut instance = ContractInstance::deploy(compiled, 1000).unwrap();
        let first = instance.call("increment", true, 1000).unwrap();
        assert_eq!(first.return_value, Some(1));
        let second = instance.call("increment", true, 1000).unwrap();
        assert_eq!(second.return_value, Some(2));
        let read = instance.call("get", true, 1000).unwrap();
        assert_eq!(read.return_value, Some(2));
    }

    #[test]
    fn private_function_cannot_be_called_externally() {
        let compiled = compile(SOURCE).unwrap();
        let mut instance = ContractInstance::deploy(compiled, 1000).unwrap();
        assert_eq!(instance.call("reset", true, 1000), Err(ContractError::PrivateFunction));
    }

    #[test]
    fn source_rejects_unknown_opcode() {
        let source = r#"contract Bad { public fn run() -> i64 { network; halt; } }"#;
        assert!(compile(source).is_err());
    }

    #[test]
    fn state_initializers_are_applied_at_deploy() {
        let source = r#"
            contract Seeded {
                state total: i64 = 7;
                public fn read() -> i64 { load total; halt; }
            }
        "#;
        let compiled = compile(source).unwrap();
        let mut instance = ContractInstance::deploy(compiled, 100).unwrap();
        assert_eq!(instance.call("read", true, 100).unwrap().return_value, Some(7));
    }
}
