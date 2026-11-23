//! Reptilian deterministic contract VM prototype (1.3).
//!
//! The VM has no filesystem, network, clock, randomness, threads, or native
//! calls. Execution is metered and state changes are committed only on success.
//! This is an experimental reference VM, not an audited production runtime.

use std::collections::{BTreeMap, VecDeque};
use thiserror::Error;

pub const BYTECODE_MAGIC: &[u8; 4] = b"RVM1";
pub const BYTECODE_VERSION: u16 = 1;
pub const MAX_CODE_BYTES: usize = 1_048_576;
pub const MAX_STACK_ITEMS: usize = 1024;
pub const MAX_STORAGE_ENTRIES: usize = 4096;
pub const MAX_STORAGE_VALUE_BYTES: usize = 65_536;
pub const MAX_LOG_BYTES: usize = 65_536;

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Instruction {
    Push(i64),       // 0x01 + i64 BE
    Add,             // 0x02
    Sub,             // 0x03
    Mul,             // 0x04
    Div,             // 0x05
    Equal,           // 0x06
    LessThan,        // 0x07
    Dup,             // 0x08
    Drop,            // 0x09
    Load(Vec<u8>),   // 0x0a + u16 length + key
    Store(Vec<u8>),  // 0x0b + u16 length + key
    Emit(Vec<u8>),   // 0x0c + u32 length + topic
    Jump(u32),       // 0x0d + absolute instruction index
    JumpIfZero(u32), // 0x0e + absolute instruction index
    Halt,            // 0xff
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Program {
    pub instructions: Vec<Instruction>,
}

#[derive(Debug, Error, Clone, PartialEq, Eq)]
pub enum VmError {
    #[error("malformed bytecode")]
    MalformedBytecode,
    #[error("unsupported bytecode version")]
    UnsupportedVersion,
    #[error("program exceeds maximum code size")]
    CodeTooLarge,
    #[error("invalid instruction or jump target")]
    InvalidInstruction,
    #[error("stack underflow")]
    StackUnderflow,
    #[error("stack limit exceeded")]
    StackOverflow,
    #[error("invalid stack shape at control-flow merge")]
    StackShapeMismatch,
    #[error("program has no reachable halt")]
    MissingHalt,
    #[error("arithmetic overflow or division by zero")]
    ArithmeticFault,
    #[error("out of gas")]
    OutOfGas,
    #[error("storage limit exceeded")]
    StorageLimit,
    #[error("log limit exceeded")]
    LogLimit,
    #[error("execution step limit exceeded")]
    StepLimit,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct LogEntry {
    pub topic: Vec<u8>,
    pub value: i64,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ExecutionReceipt {
    pub success: bool,
    pub gas_used: u64,
    pub steps: u64,
    pub return_value: Option<i64>,
    pub logs: Vec<LogEntry>,
}

#[derive(Debug, Clone)]
pub struct Vm {
    storage: BTreeMap<Vec<u8>, i64>,
    pub max_steps: u64,
}

impl Default for Vm {
    fn default() -> Self { Self { storage: BTreeMap::new(), max_steps: 1_000_000 } }
}

impl Program {
    pub fn encode(&self) -> Result<Vec<u8>, VmError> {
        let mut out = Vec::new();
        out.extend_from_slice(BYTECODE_MAGIC);
        out.extend_from_slice(&BYTECODE_VERSION.to_be_bytes());
        let count = u32::try_from(self.instructions.len()).map_err(|_| VmError::CodeTooLarge)?;
        out.extend_from_slice(&count.to_be_bytes());
        for ins in &self.instructions {
            match ins {
                Instruction::Push(n) => { out.push(0x01); out.extend_from_slice(&n.to_be_bytes()); }
                Instruction::Add => out.push(0x02),
                Instruction::Sub => out.push(0x03),
                Instruction::Mul => out.push(0x04),
                Instruction::Div => out.push(0x05),
                Instruction::Equal => out.push(0x06),
                Instruction::LessThan => out.push(0x07),
                Instruction::Dup => out.push(0x08),
                Instruction::Drop => out.push(0x09),
                Instruction::Load(k) => { out.push(0x0a); put_u16_bytes(&mut out, k)?; }
                Instruction::Store(k) => { out.push(0x0b); put_u16_bytes(&mut out, k)?; }
                Instruction::Emit(t) => {
                    out.push(0x0c);
                    let n = u32::try_from(t.len()).map_err(|_| VmError::CodeTooLarge)?;
                    out.extend_from_slice(&n.to_be_bytes()); out.extend_from_slice(t);
                }
                Instruction::Jump(i) => { out.push(0x0d); out.extend_from_slice(&i.to_be_bytes()); }
                Instruction::JumpIfZero(i) => { out.push(0x0e); out.extend_from_slice(&i.to_be_bytes()); }
                Instruction::Halt => out.push(0xff),
            }
            if out.len() > MAX_CODE_BYTES { return Err(VmError::CodeTooLarge); }
        }
        Ok(out)
    }

    pub fn decode(bytes: &[u8]) -> Result<Self, VmError> {
        if bytes.len() > MAX_CODE_BYTES { return Err(VmError::CodeTooLarge); }
        if bytes.len() < 10 || &bytes[..4] != BYTECODE_MAGIC { return Err(VmError::MalformedBytecode); }
        let version = u16::from_be_bytes([bytes[4], bytes[5]]);
        if version != BYTECODE_VERSION { return Err(VmError::UnsupportedVersion); }
        let count = u32::from_be_bytes(bytes[6..10].try_into().unwrap()) as usize;
        if count > MAX_CODE_BYTES { return Err(VmError::CodeTooLarge); }
        let mut pos = 10usize;
        let mut instructions = Vec::with_capacity(count);
        for _ in 0..count {
            let op = take(bytes, &mut pos, 1)?[0];
            let ins = match op {
                0x01 => Instruction::Push(i64::from_be_bytes(take(bytes, &mut pos, 8)?.try_into().unwrap())),
                0x02 => Instruction::Add,
                0x03 => Instruction::Sub,
                0x04 => Instruction::Mul,
                0x05 => Instruction::Div,
                0x06 => Instruction::Equal,
                0x07 => Instruction::LessThan,
                0x08 => Instruction::Dup,
                0x09 => Instruction::Drop,
                0x0a | 0x0b => {
                    let n = u16::from_be_bytes(take(bytes, &mut pos, 2)?.try_into().unwrap()) as usize;
                    let key = take(bytes, &mut pos, n)?.to_vec();
                    if op == 0x0a { Instruction::Load(key) } else { Instruction::Store(key) }
                }
                0x0c => {
                    let n = u32::from_be_bytes(take(bytes, &mut pos, 4)?.try_into().unwrap()) as usize;
                    if n > MAX_LOG_BYTES { return Err(VmError::LogLimit); }
                    Instruction::Emit(take(bytes, &mut pos, n)?.to_vec())
                }
                0x0d => Instruction::Jump(u32::from_be_bytes(take(bytes, &mut pos, 4)?.try_into().unwrap())),
                0x0e => Instruction::JumpIfZero(u32::from_be_bytes(take(bytes, &mut pos, 4)?.try_into().unwrap())),
                0xff => Instruction::Halt,
                _ => return Err(VmError::InvalidInstruction),
            };
            instructions.push(ins);
        }
        if pos != bytes.len() { return Err(VmError::MalformedBytecode); }
        Ok(Self { instructions })
    }

    /// Static control-flow and stack-depth verification before execution.
    pub fn verify(&self) -> Result<(), VmError> {
        // Enforce the exact same size and operand bounds whether code arrives
        // as decoded bytes or as a host-constructed Program value.
        let _canonical = self.encode()?;
        if self.instructions.is_empty() { return Err(VmError::MissingHalt); }
        let n = self.instructions.len();
        let mut depths: Vec<Option<usize>> = vec![None; n];
        let mut queue = VecDeque::new();
        depths[0] = Some(0); queue.push_back(0usize);
        let mut saw_halt = false;
        while let Some(pc) = queue.pop_front() {
            let depth = depths[pc].unwrap();
            let ins = &self.instructions[pc];
            let (need, delta) = stack_effect(ins);
            if depth < need { return Err(VmError::StackUnderflow); }
            let next_depth = depth.checked_add_signed(delta).ok_or(VmError::StackUnderflow)?;
            if next_depth > MAX_STACK_ITEMS { return Err(VmError::StackOverflow); }
            match ins {
                Instruction::Halt => saw_halt = true,
                Instruction::Jump(target) => enqueue_target(*target as usize, next_depth, n, &mut depths, &mut queue)?,
                Instruction::JumpIfZero(target) => {
                    enqueue_target(*target as usize, next_depth, n, &mut depths, &mut queue)?;
                    if pc + 1 < n { enqueue_target(pc + 1, next_depth, n, &mut depths, &mut queue)?; }
                }
                _ => {
                    if pc + 1 < n { enqueue_target(pc + 1, next_depth, n, &mut depths, &mut queue)?; }
                }
            }
        }
        if saw_halt { Ok(()) } else { Err(VmError::MissingHalt) }
    }
}

impl Vm {
    pub fn get(&self, key: &[u8]) -> Option<i64> { self.storage.get(key).copied() }
    pub fn storage_len(&self) -> usize { self.storage.len() }

    /// Execute with a fresh gas budget. State commits only if execution halts normally.
    pub fn execute(&mut self, program: &Program, gas_limit: u64) -> Result<ExecutionReceipt, VmError> {
        program.verify()?;
        let mut working = self.storage.clone();
        let mut stack: Vec<i64> = Vec::new();
        let mut logs = Vec::new();
        let mut pc = 0usize;
        let mut gas = 0u64;
        let mut steps = 0u64;
        let mut return_value = None;

        loop {
            if steps >= self.max_steps { return Err(VmError::StepLimit); }
            let ins = program.instructions.get(pc).ok_or(VmError::MissingHalt)?;
            let cost = gas_cost(ins);
            gas = gas.checked_add(cost).ok_or(VmError::OutOfGas)?;
            if gas > gas_limit { return Err(VmError::OutOfGas); }
            steps += 1;
            let mut advance = true;
            match ins {
                Instruction::Push(n) => stack.push(*n),
                Instruction::Add => binary(&mut stack, i64::checked_add)?,
                Instruction::Sub => binary(&mut stack, i64::checked_sub)?,
                Instruction::Mul => binary(&mut stack, i64::checked_mul)?,
                Instruction::Div => {
                    let b = stack.pop().ok_or(VmError::StackUnderflow)?;
                    let a = stack.pop().ok_or(VmError::StackUnderflow)?;
                    if b == 0 { return Err(VmError::ArithmeticFault); }
                    stack.push(a.checked_div(b).ok_or(VmError::ArithmeticFault)?);
                }
                Instruction::Equal => binary(&mut stack, |a,b| Some((a == b) as i64))?,
                Instruction::LessThan => binary(&mut stack, |a,b| Some((a < b) as i64))?,
                Instruction::Dup => { let v = *stack.last().ok_or(VmError::StackUnderflow)?; stack.push(v); }
                Instruction::Drop => { stack.pop().ok_or(VmError::StackUnderflow)?; }
                Instruction::Load(key) => stack.push(*working.get(key).unwrap_or(&0)),
                Instruction::Store(key) => {
                    let value = stack.pop().ok_or(VmError::StackUnderflow)?;
                    if !working.contains_key(key) && working.len() >= MAX_STORAGE_ENTRIES { return Err(VmError::StorageLimit); }
                    working.insert(key.clone(), value);
                }
                Instruction::Emit(topic) => {
                    if topic.len() > MAX_LOG_BYTES { return Err(VmError::LogLimit); }
                    let value = *stack.last().ok_or(VmError::StackUnderflow)?;
                    logs.push(LogEntry { topic: topic.clone(), value });
                }
                Instruction::Jump(target) => { pc = *target as usize; advance = false; }
                Instruction::JumpIfZero(target) => {
                    let cond = stack.pop().ok_or(VmError::StackUnderflow)?;
                    if cond == 0 { pc = *target as usize; advance = false; }
                }
                Instruction::Halt => {
                    return_value = stack.last().copied();
                    self.storage = working;
                    return Ok(ExecutionReceipt { success: true, gas_used: gas, steps, return_value, logs });
                }
            }
            if advance { pc += 1; }
        }
    }
}

fn stack_effect(ins: &Instruction) -> (usize, isize) {
    match ins {
        Instruction::Push(_) | Instruction::Load(_) => (0, 1),
        Instruction::Add | Instruction::Sub | Instruction::Mul | Instruction::Div |
        Instruction::Equal | Instruction::LessThan => (2, -1),
        Instruction::Dup => (1, 1),
        Instruction::Drop | Instruction::Store(_) | Instruction::JumpIfZero(_) => (1, -1),
        Instruction::Emit(_) | Instruction::Jump(_) | Instruction::Halt => (0, 0),
    }
}
fn gas_cost(ins: &Instruction) -> u64 {
    match ins {
        Instruction::Push(_) | Instruction::Load(_) | Instruction::Store(_) => 2,
        Instruction::Add | Instruction::Sub | Instruction::Equal | Instruction::LessThan => 3,
        Instruction::Mul | Instruction::Div => 5,
        Instruction::Dup | Instruction::Drop => 1,
        Instruction::Emit(topic) => 5 + topic.len() as u64,
        Instruction::Jump(_) | Instruction::JumpIfZero(_) => 2,
        Instruction::Halt => 0,
    }
}
fn binary<F>(stack: &mut Vec<i64>, f: F) -> Result<(), VmError>
where F: FnOnce(i64, i64) -> Option<i64> {
    let b = stack.pop().ok_or(VmError::StackUnderflow)?;
    let a = stack.pop().ok_or(VmError::StackUnderflow)?;
    stack.push(f(a, b).ok_or(VmError::ArithmeticFault)?);
    Ok(())
}
fn enqueue_target(
    target: usize, depth: usize, n: usize,
    depths: &mut [Option<usize>], queue: &mut VecDeque<usize>,
) -> Result<(), VmError> {
    if target >= n { return Err(VmError::InvalidInstruction); }
    match depths[target] {
        Some(existing) if existing != depth => Err(VmError::StackShapeMismatch),
        Some(_) => Ok(()),
        None => { depths[target] = Some(depth); queue.push_back(target); Ok(()) }
    }
}
fn take<'a>(bytes: &'a [u8], pos: &mut usize, n: usize) -> Result<&'a [u8], VmError> {
    let end = pos.checked_add(n).ok_or(VmError::MalformedBytecode)?;
    if end > bytes.len() { return Err(VmError::MalformedBytecode); }
    let out = &bytes[*pos..end]; *pos = end; Ok(out)
}
fn put_u16_bytes(out: &mut Vec<u8>, bytes: &[u8]) -> Result<(), VmError> {
    let n = u16::try_from(bytes.len()).map_err(|_| VmError::CodeTooLarge)?;
    out.extend_from_slice(&n.to_be_bytes()); out.extend_from_slice(bytes); Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn bytecode_roundtrip_is_canonical() {
        let p = Program { instructions: vec![Instruction::Push(20), Instruction::Push(22), Instruction::Add, Instruction::Halt] };
        let bytes = p.encode().unwrap();
        assert_eq!(Program::decode(&bytes).unwrap(), p);
        assert_eq!(Program::decode(&bytes).unwrap().encode().unwrap(), bytes);
    }

    #[test]
    fn deterministic_execution_and_gas() {
        let p = Program { instructions: vec![Instruction::Push(20), Instruction::Push(22), Instruction::Add, Instruction::Halt] };
        let mut a = Vm::default(); let mut b = Vm::default();
        let ra = a.execute(&p, 100).unwrap(); let rb = b.execute(&p, 100).unwrap();
        assert_eq!(ra, rb);
        assert_eq!(ra.return_value, Some(42));
        assert_eq!(ra.gas_used, 7); // 2 + 2 + 3 + 0 (Halt costs 0 per the 1.3 gas table)
    }

    #[test]
    fn storage_commits_on_success() {
        let p = Program { instructions: vec![Instruction::Push(99), Instruction::Store(b"counter".to_vec()), Instruction::Halt] };
        let mut vm = Vm::default();
        vm.execute(&p, 20).unwrap();
        assert_eq!(vm.get(b"counter"), Some(99));
    }

    #[test]
    fn out_of_gas_rolls_back_storage() {
        let p = Program { instructions: vec![Instruction::Push(99), Instruction::Store(b"counter".to_vec()), Instruction::Halt] };
        let mut vm = Vm::default();
        assert_eq!(vm.execute(&p, 2), Err(VmError::OutOfGas));
        assert_eq!(vm.get(b"counter"), None);
    }

    #[test]
    fn arithmetic_fault_rolls_back_storage() {
        let p = Program { instructions: vec![
            Instruction::Push(99), Instruction::Store(b"k".to_vec()),
            Instruction::Push(1), Instruction::Push(0), Instruction::Div, Instruction::Halt,
        ]};
        let mut vm = Vm::default();
        assert_eq!(vm.execute(&p, 100), Err(VmError::ArithmeticFault));
        assert_eq!(vm.get(b"k"), None);
    }

    #[test]
    fn verifier_rejects_underflow_and_bad_jump() {
        let underflow = Program { instructions: vec![Instruction::Add, Instruction::Halt] };
        assert_eq!(underflow.verify(), Err(VmError::StackUnderflow));
        let bad_jump = Program { instructions: vec![Instruction::Jump(9)] };
        assert_eq!(bad_jump.verify(), Err(VmError::InvalidInstruction));
    }

    #[test]
    fn verifier_checks_stack_depth_at_control_flow_merge() {
        // Taken branch reaches Halt at depth 0 (JumpIfZero pops, no push);
        // fall-through reaches it at depth 1 (Push(1)). The join disagrees.
        let p = Program { instructions: vec![
            Instruction::Push(0), Instruction::JumpIfZero(3),
            Instruction::Push(1), Instruction::Halt,
        ]};
        assert_eq!(p.verify(), Err(VmError::StackShapeMismatch));
    }

    #[test]
    fn loops_are_bounded_by_step_limit() {
        // Push(1) / JumpIfZero pops 1 (never zero, never jumps to Halt) /
        // Jump(0): loops forever with Halt reachable but never taken.
        let p = Program { instructions: vec![
            Instruction::Push(1), Instruction::JumpIfZero(3),
            Instruction::Jump(0), Instruction::Halt,
        ]};
        let mut vm = Vm::default(); vm.max_steps = 10;
        assert_eq!(vm.execute(&p, 100), Err(VmError::StepLimit));
    }

    #[test]
    fn rejects_trailing_or_unknown_bytes() {
        let p = Program { instructions: vec![Instruction::Halt] };
        let mut bytes = p.encode().unwrap(); bytes.push(0);
        assert_eq!(Program::decode(&bytes), Err(VmError::MalformedBytecode));
        let mut bad = p.encode().unwrap(); *bad.last_mut().unwrap() = 0x42;
        assert_eq!(Program::decode(&bad), Err(VmError::InvalidInstruction));
    }
}
