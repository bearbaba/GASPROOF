"""Bounded read-only Bradbury evidence acquisition. Not a settlement parity proof."""
import argparse
import datetime
import hashlib
import json
import re
import urllib.request
from pathlib import Path

RPC="https://rpc-bradbury.genlayer.com"
MAX_BYTES=4*1024*1024
HASH=re.compile(r"^0x[0-9a-fA-F]{64}$")
DECIMAL=re.compile(r"^(0|[1-9][0-9]{0,77})$")
METHODS={"eth_chainId","eth_blockNumber","gen_getLogs","gen_getTransactionStatus","gen_getTransactionReceipt"}
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        raise ValueError("Redirect refused")

def rpc(method,params):
    if method not in METHODS:raise ValueError("Read-only methods only")
    body=json.dumps({"jsonrpc":"2.0","id":1,"method":method,"params":params}).encode()
    req=urllib.request.Request(RPC,data=body,headers={"Content-Type":"application/json","Accept":"application/json"},method="POST")
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=12) as r:
        data=r.read(MAX_BYTES+1)
    if len(data)>MAX_BYTES:raise ValueError("Response too large")
    v=json.loads(data)
    if type(v) is not dict or v.get("id")!=1 or v.get("jsonrpc")!="2.0" or "error" in v or "result" not in v:
        raise ValueError("RPC response unavailable")
    return v["result"]

def amount(v):
    if type(v) is not str or not DECIMAL.fullmatch(v) or int(v)>=2**256:
        raise ValueError("Expected uint256 decimal string")
    return int(v)

def inspect(txid,receipt,status):
    result={"txid":txid,"classification":"INSUFFICIENT_EVIDENCE","settlement_parity":"NOT_VERIFIED"}
    if type(receipt) is not dict or type(receipt.get("id")) is not str or receipt["id"].lower()!=txid.lower():
        return result|{"reason":"RECEIPT_ID_MISMATCH"}
    if type(status) is not dict or status.get("status")!="Finalized" or receipt.get("statusName")!="Finalized":
        return result|{"reason":"FINALITY_NOT_CORROBORATED"}
    fees=receipt.get("fees")
    if type(fees) is not dict:return result|{"reason":"FEE_ECHO_UNAVAILABLE"}
    try:
        d=fees["distribution"];locked=fees["locked"];c=fees["consumed"]
        fields={"deposit_wei":amount(fees["deposit"]),"leader_units":amount(d["leaderTimeunitsAllocation"]),"validator_units":amount(d["validatorTimeunitsAllocation"]),"funded_appeals":amount(d["appealRounds"]),"price_wei_per_unit":amount(locked["genPerTimeUnit"]),"execution_consumed_wei":amount(c["executionConsumed"]),"storage_used_wei":amount(c["storageFeeUsed"]),"message_consumed_wei":amount(c["messageFeesConsumed"]),"message_budget_wei":amount(c["messageFeesBudgetTotal"])}
        if not isinstance(receipt.get("roundData"),list):raise ValueError("round data absent")
    except (KeyError,ValueError,TypeError):
        return result|{"reason":"FEE_FIELDS_INCOMPLETE"}
    return result|{"classification":"FINALIZED_RECEIPT_FEE_FIELDS_OBSERVED","reason":"HISTORICAL_SETTLEMENT_EVENTS_AND_DEPLOYMENT_MAPPING_REQUIRED","fields":{k:str(v) for k,v in fields.items()},"round_count":len(receipt["roundData"]),"price_nonzero":fields["price_wei_per_unit"]>0}

def collect(explicit=(),call=rpc):
    # Historical endpoint candidate; never attest Phase 3 from this endpoint.
    p={"schema":1,"mode":"PUBLIC_READ_ONLY_TESTNET_OBSERVATION","network":"Bradbury legacy public endpoint candidate","rpc":RPC,"observed_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"chain_id":None,"candidates":[],"discovery":"NOT_RUN","settlement_parity":"NOT_VERIFIED"}
    try:
        chain=call("eth_chainId",[])
        p["chain_id"]=chain
        if chain!="0x107d":
            p["discovery"]="CHAIN_ID_MISMATCH"
            return p
        txids=list(explicit)
        if not txids:
            head=int(call("eth_blockNumber",[]),16)
            p["block_range"]=[max(0,head-1999),head]
            logs=call("gen_getLogs",[{"fromBlock":hex(p["block_range"][0]),"toBlock":hex(head),"status":["finalized"]}])
            if type(logs) is not list:raise ValueError("Bad log result")
            txids=list(dict.fromkeys(x["transactionHash"].lower() for x in logs if isinstance(x,dict) and isinstance(x.get("transactionHash"),str) and HASH.fullmatch(x["transactionHash"]) and x.get("status")=="finalized" and x.get("removed") is False))[-3:]
            p["discovery"]="FINALIZED_IC_LOG_SAMPLE" if txids else "NO_CANDIDATES_IN_BOUNDED_RANGE"
        else:p["discovery"]="EXPLICIT_PUBLIC_TX_IDS"
        for tx in txids[:3]:
            try:
                status=call("gen_getTransactionStatus",[{"txId":tx}])
                receipt=call("gen_getTransactionReceipt",[{"txId":tx}])
                item=inspect(tx,receipt,status)
                item["receipt_sha256"]=hashlib.sha256(json.dumps(receipt,sort_keys=True,separators=(",",":")).encode()).hexdigest()
                item["receipt"]=receipt
                item["status_response"]=status
            except Exception as exc:item={"txid":tx,"classification":"RPC_UNAVAILABLE","reason":type(exc).__name__,"settlement_parity":"NOT_VERIFIED"}
            p["candidates"].append(item)
    except Exception as exc:
        p["discovery"]="RPC_UNAVAILABLE";p["error_type"]=type(exc).__name__
    return p

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--tx",action="append",default=[])
    p.add_argument("--out",default="testnet-observation.json")
    a=p.parse_args()
    if len(a.tx)>3 or any(not HASH.fullmatch(v) for v in a.tx):p.error("Maximum three public transaction IDs")
    payload=collect(a.tx)
    raw=json.dumps(payload,sort_keys=True,separators=(",",":")).encode()
    with Path(a.out).open("x",encoding="utf8") as f:json.dump({"payload":payload,"sha256":hashlib.sha256(raw).hexdigest()},f,indent=2)
    print(json.dumps({k:payload[k] for k in ("network","chain_id","discovery","settlement_parity")}))
    print(json.dumps([{k:v for k,v in row.items() if k not in ("receipt","status_response")} for row in payload["candidates"]]))
if __name__=="__main__":main()
