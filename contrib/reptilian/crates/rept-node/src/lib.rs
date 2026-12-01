//! Single-process, single-node Reptilian ledger prototype (1.5).
use rept_chain::{Address, Block, BlockHeader, ChainId, ReceiptLog, Transaction, TransactionReceipt, PROTOCOL_VERSION};
use rept_crypto::{sha256, Hash32};
use serde::{Deserialize, Serialize};
use std::{collections::{BTreeMap, BTreeSet, VecDeque}, fs, io::{Read, Write}, net::{TcpListener, TcpStream}, path::{Path, PathBuf}, time::{SystemTime, UNIX_EPOCH}};
use thiserror::Error;

const EMPTY_STATE: &[u8] = b"REPT-STATE-V1-EMPTY";
#[derive(Debug, Clone, Serialize, Deserialize, Default, PartialEq, Eq)]
pub struct Account { pub balance: u128, pub nonce: u64 }
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ChainStore { pub chain_id: ChainId, pub blocks: Vec<Block>, pub accounts: BTreeMap<String, Account>, pub state_root: Hash32 }
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct NodeConfig { pub chain_id: ChainId, pub max_block_transactions: usize, pub max_mempool_transactions: usize, pub gas_price: u128 }
impl Default for NodeConfig { fn default()->Self { Self { chain_id: ChainId(1337), max_block_transactions: 1000, max_mempool_transactions: 10000, gas_price: 1 } } }
#[derive(Debug, Error)] pub enum NodeError {
 #[error("I/O error: {0}")] Io(#[from] std::io::Error), #[error("serialization error: {0}")] Serde(#[from] serde_json::Error),
 #[error("chain validation error: {0}")] Chain(String), #[error("wrong chain id")] WrongChain, #[error("mempool is full")] MempoolFull,
 #[error("duplicate transaction")] Duplicate, #[error("nonce mismatch: expected {expected}, got {actual}")] Nonce{expected:u64,actual:u64},
 #[error("insufficient balance")] InsufficientBalance, #[error("fee limit below node minimum")] FeeTooLow, #[error("invalid block state root")] StateRoot,
 #[error("no pending transactions")] EmptyMempool, #[error("invalid RPC request")] RpcRequest, #[error("invalid amount")] Amount,
}
#[derive(Debug, Clone, Serialize, Deserialize)] pub struct NodeStatus { pub chain_id:u64, pub height:u64, pub mempool_len:usize, pub accounts:usize, pub state_root:String }
#[derive(Debug, Clone, Serialize, Deserialize)] pub struct SubmitResult { pub transaction_id:String, pub accepted:bool }
#[derive(Debug, Clone, Serialize, Deserialize)] pub struct BlockResult { pub height:u64, pub hash:String, pub included:usize, pub state_root:String }
#[derive(Debug, Clone, Serialize, Deserialize)] pub struct RpcRequest { pub jsonrpc:String, pub id:serde_json::Value, pub method:String, #[serde(default)] pub params:Vec<serde_json::Value> }
#[derive(Debug, Clone, Serialize, Deserialize)] pub struct RpcResponse { pub jsonrpc:String, pub id:serde_json::Value, #[serde(skip_serializing_if="Option::is_none")] pub result:Option<serde_json::Value>, #[serde(skip_serializing_if="Option::is_none")] pub error:Option<RpcError> }
#[derive(Debug, Clone, Serialize, Deserialize)] pub struct RpcError { pub code:i64, pub message:String }

pub struct Node { config:NodeConfig, store:ChainStore, mempool:VecDeque<Transaction>, pending_ids:BTreeSet<String>, path:PathBuf }
impl Node {
 pub fn open(path:impl AsRef<Path>,config:NodeConfig)->Result<Self,NodeError>{ let path=path.as_ref().to_path_buf();
  let mut store=if path.exists(){ serde_json::from_slice::<ChainStore>(&fs::read(&path)?)? }else{ ChainStore{chain_id:config.chain_id,blocks:vec![],accounts:BTreeMap::new(),state_root:sha256(EMPTY_STATE)} };
  if store.chain_id!=config.chain_id{return Err(NodeError::WrongChain)};
  if state_root(&store.accounts)?!=store.state_root{return Err(NodeError::StateRoot)};
  // Validate the persisted linked chain and each committed state root.
  let mut parent=[0u8;32]; for (i,b) in store.blocks.iter().enumerate(){ if b.header.height!=i as u64+1{return Err(NodeError::Chain("non-contiguous block height".into()))}; b.validate_structure(config.chain_id,parent).map_err(|e|NodeError::Chain(e.to_string()))?; parent=b.hash().map_err(|e|NodeError::Chain(e.to_string()))?; }
  Ok(Self{config,store,mempool:VecDeque::new(),pending_ids:BTreeSet::new(),path}) }
 pub fn fund_genesis(&mut self,address:Address,amount:u128)->Result<(),NodeError>{ if !self.store.blocks.is_empty(){return Err(NodeError::Chain("genesis funding is closed after first block".into()))}; let a=self.store.accounts.entry(address.to_hex()).or_default(); a.balance=a.balance.checked_add(amount).ok_or(NodeError::Amount)?; self.store.state_root=state_root(&self.store.accounts)?; self.persist() }
 pub fn status(&self)->NodeStatus{NodeStatus{chain_id:self.store.chain_id.0,height:self.store.blocks.len() as u64,mempool_len:self.mempool.len(),accounts:self.store.accounts.len(),state_root:hex(&self.store.state_root)}}
 pub fn balance(&self,address:Address)->Account{self.store.accounts.get(&address.to_hex()).cloned().unwrap_or_default()}
 pub fn block(&self,height:u64)->Option<&Block>{if height==0{None}else{self.store.blocks.get((height-1) as usize)}}
 pub fn submit(&mut self,tx:Transaction)->Result<SubmitResult,NodeError>{tx.verify(self.config.chain_id).map_err(|e|NodeError::Chain(e.to_string()))?; let id=hex(&tx.id().map_err(|e|NodeError::Chain(e.to_string()))?); if self.pending_ids.contains(&id)||self.store.blocks.iter().any(|b|b.transactions.iter().any(|t|t.id().ok().map(|x|hex(&x))==Some(id.clone()))){return Err(NodeError::Duplicate)} if self.mempool.len()>=self.config.max_mempool_transactions{return Err(NodeError::MempoolFull)} if tx.max_fee_per_gas<self.config.gas_price{return Err(NodeError::FeeTooLow)}
  let mut expected=self.store.accounts.get(&tx.from.to_hex()).map(|a|a.nonce).unwrap_or(0); for p in &self.mempool{if p.from==tx.from{expected=expected.checked_add(1).ok_or(NodeError::Amount)?}} if tx.nonce!=expected{return Err(NodeError::Nonce{expected,actual:tx.nonce})};
  let pending_cost=self.mempool.iter().filter(|p|p.from==tx.from).try_fold(0u128,|v,p|v.checked_add(p.value).and_then(|x|x.checked_add((p.gas_limit as u128).checked_mul(p.max_fee_per_gas)?))).ok_or(NodeError::Amount)?;
  let need=tx.value.checked_add((tx.gas_limit as u128).checked_mul(tx.max_fee_per_gas).ok_or(NodeError::Amount)?).and_then(|x|x.checked_add(pending_cost)).ok_or(NodeError::Amount)?;
  if self.balance(tx.from).balance<need{return Err(NodeError::InsufficientBalance)} self.pending_ids.insert(id.clone()); self.mempool.push_back(tx); Ok(SubmitResult{transaction_id:id,accepted:true}) }
 pub fn produce_block(&mut self,proposer:Address,timestamp:u64)->Result<BlockResult,NodeError>{if self.mempool.is_empty(){return Err(NodeError::EmptyMempool)} let count=self.config.max_block_transactions.max(1); let mut txs=Vec::new(); for _ in 0..count{if let Some(t)=self.mempool.pop_front(){self.pending_ids.remove(&hex(&t.id().unwrap_or([0;32])));txs.push(t)}else{break}}
  let mut accounts=self.store.accounts.clone(); let mut receipts=Vec::new(); let mut cumulative=0u64;
  for tx in &txs {let id=tx.id().map_err(|e|NodeError::Chain(e.to_string()))?;let sender=accounts.entry(tx.from.to_hex()).or_default();let gas=21_000u64.min(tx.gas_limit);let fee=(gas as u128).checked_mul(self.config.gas_price).ok_or(NodeError::Amount)?;let total=tx.value.checked_add(fee).ok_or(NodeError::Amount)?;
   let success=sender.nonce==tx.nonce && sender.balance>=total && tx.to.is_some() && tx.payload.is_empty();
   if success {sender.balance-=total;sender.nonce=sender.nonce.checked_add(1).ok_or(NodeError::Amount)?;let recipient=accounts.entry(tx.to.unwrap().to_hex()).or_default();recipient.balance=recipient.balance.checked_add(tx.value).ok_or(NodeError::Amount)?;}
   else if sender.nonce==tx.nonce && sender.balance>=fee {sender.balance-=fee;sender.nonce=sender.nonce.checked_add(1).ok_or(NodeError::Amount)?;}
   cumulative=cumulative.checked_add(gas).ok_or(NodeError::Amount)?; receipts.push(TransactionReceipt{transaction_id:id,success,gas_used:gas,cumulative_gas_used:cumulative,logs:Vec::<ReceiptLog>::new()}); }
  let state=state_root(&accounts)?; let parent=self.store.blocks.last().map(|b|b.hash().unwrap_or([0;32])).unwrap_or([0;32]);
  let mut block=Block{header:BlockHeader{protocol_version:PROTOCOL_VERSION,chain_id:self.config.chain_id,height:self.store.blocks.len() as u64+1,parent_hash:parent,transaction_root:[0;32],receipt_root:[0;32],state_root:state,timestamp,proposer,extra_data:b"rept-node-1.5".to_vec()},transactions:txs,receipts};
  block.header.transaction_root=block.transaction_root().map_err(|e|NodeError::Chain(e.to_string()))?;block.header.receipt_root=block.receipt_root().map_err(|e|NodeError::Chain(e.to_string()))?;
  block.validate_structure(self.config.chain_id,parent).map_err(|e|NodeError::Chain(e.to_string()))?; let hash=block.hash().map_err(|e|NodeError::Chain(e.to_string()))?; self.store.accounts=accounts;self.store.state_root=state;self.store.blocks.push(block);self.persist()?;
  Ok(BlockResult{height:self.store.blocks.len() as u64,hash:hex(&hash),included:self.store.blocks.last().unwrap().transactions.len(),state_root:hex(&state)}) }
 fn persist(&self)->Result<(),NodeError>{if let Some(p)=self.path.parent(){fs::create_dir_all(p)?};let bytes=serde_json::to_vec(&self.store)?;let tmp=self.path.with_extension("tmp");{let mut f=fs::File::create(&tmp)?;f.write_all(&bytes)?;f.sync_all()?;}fs::rename(tmp,&self.path)?;Ok(())}
 pub fn serve(&mut self,addr:&str)->Result<(),NodeError>{let listener=TcpListener::bind(addr)?;for stream in listener.incoming(){if let Ok(mut s)=stream{let _=self.handle_stream(&mut s);}}Ok(())}
 fn handle_stream(&mut self,s:&mut TcpStream)->Result<(),NodeError>{let mut buf=[0u8;65536];let n=s.read(&mut buf)?;let raw=&buf[..n];let split=raw.windows(4).position(|w|w==b"\r\n\r\n").ok_or(NodeError::RpcRequest)?;let body=&raw[split+4..];let req:RpcRequest=serde_json::from_slice(body).map_err(|_|NodeError::RpcRequest)?;let id=req.id.clone();let result=self.rpc(req);let response=match result{Ok(v)=>RpcResponse{jsonrpc:"2.0".into(),id,result:Some(v),error:None},Err(e)=>RpcResponse{jsonrpc:"2.0".into(),id,result:None,error:Some(RpcError{code:-32000,message:e.to_string()})}};let body=serde_json::to_vec(&response)?;let head=format!("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: {}\r\nConnection: close\r\n\r\n",body.len());s.write_all(head.as_bytes())?;s.write_all(&body)?;Ok(())}
 fn rpc(&mut self,r:RpcRequest)->Result<serde_json::Value,NodeError>{match r.method.as_str(){"rept_status"=>Ok(serde_json::to_value(self.status())?),"rept_sendRawTransaction"=>{let tx:Transaction=serde_json::from_value(r.params.get(0).cloned().ok_or(NodeError::RpcRequest)?)?;Ok(serde_json::to_value(self.submit(tx)?)?)},"rept_getBalance"=>{let a:Address=serde_json::from_value(r.params.get(0).cloned().ok_or(NodeError::RpcRequest)?)?;Ok(serde_json::to_value(self.balance(a))?)},"rept_getBlock"=>{let h=r.params.get(0).and_then(|v|v.as_u64()).ok_or(NodeError::RpcRequest)?;Ok(serde_json::to_value(self.block(h))?)},"rept_produceBlock"=>{let p:Address=serde_json::from_value(r.params.get(0).cloned().ok_or(NodeError::RpcRequest)?)?;let now=SystemTime::now().duration_since(UNIX_EPOCH).unwrap_or_default().as_secs();Ok(serde_json::to_value(self.produce_block(p,now)?)?)},_=>Err(NodeError::RpcRequest)}}
}
pub fn state_root(accounts:&BTreeMap<String,Account>)->Result<Hash32,NodeError>{if accounts.is_empty(){return Ok(sha256(EMPTY_STATE))}Ok(sha256(&serde_json::to_vec(accounts)?))}
pub fn hex(b:&[u8])->String{const H:&[u8;16]=b"0123456789abcdef";let mut s=String::with_capacity(b.len()*2);for x in b{s.push(H[(x>>4) as usize] as char);s.push(H[(x&15) as usize] as char)}s}
