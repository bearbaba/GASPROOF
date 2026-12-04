"""Observe current base-chain identity, without treating it as fee settlement."""
import hashlib
import json
import datetime
from pathlib import Path
from .testnet import NoRedirect,MAX_BYTES
import urllib.request
RPC="https://rpc.testnet-chain.genlayer.com"
GENESIS="0x17d89764d4f4f963158fc4c5e8f2cb670c2837740b35f37081c12860c3df97e4"
REGISTRIES={"Bradbury Phase 3":"0x0192C6C9482251790965B7136352B26234d81d79","Clarke":"0xA79dA7c238905fD0F10298cD579B0733ad1B1d0E"}

def rpc(method,params):
    if method not in {"eth_chainId","eth_getBlockByNumber","eth_getCode"}:raise ValueError("Read-only")
    req=urllib.request.Request(RPC,data=json.dumps({"jsonrpc":"2.0","id":1,"method":method,"params":params}).encode(),headers={"Content-Type":"application/json"},method="POST")
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=10) as r:
        data=r.read(MAX_BYTES+1)
    if len(data)>MAX_BYTES:raise ValueError("Too large")
    v=json.loads(data)
    if v.get("id")!=1 or v.get("jsonrpc")!="2.0" or "error" in v or "result" not in v:raise ValueError("RPC error")
    return v["result"]

def collect(call=rpc):
    p={"mode":"BASE_CHAIN_IDENTITY_ONLY","rpc":RPC,"observed_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"chain":"UNKNOWN","genesis":"UNKNOWN","registries":{},"settlement_parity":"NOT_VERIFIED"}
    try:
        p["chain"]="PASS" if call("eth_chainId",[])=="0x107d" else "FAIL"
        block=call("eth_getBlockByNumber",["0x0",False])
        p["genesis"]="PASS" if block.get("hash","").lower()==GENESIS else "FAIL"
        if p["chain"]!="PASS" or p["genesis"]!="PASS":return p
        for name,address in REGISTRIES.items():
            code=call("eth_getCode",[address,"latest"])
            valid=isinstance(code,str) and code.startswith("0x") and len(code)>2 and len(code)%2==0
            if valid:
                try:bytes.fromhex(code[2:])
                except ValueError:valid=False
            p["registries"][name]={"address":address,"code_presence":"PASS" if valid else "FAIL","code_sha256":hashlib.sha256(bytes.fromhex(code[2:])).hexdigest() if valid else None}
    except Exception as exc:p["error_type"]=type(exc).__name__
    return p

if __name__=="__main__":
    p=collect()
    digest=hashlib.sha256(json.dumps(p,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    with Path("chain-observation.json").open("x",encoding="utf8") as f:json.dump({"payload":p,"sha256":digest},f,indent=2)
    print(json.dumps(p))
