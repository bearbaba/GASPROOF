"""Run the actual upstream engine at an immutable revision, with independent checks."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from itertools import product
from .ledger import budget_oracle,reconcile,validator_bond_oracle

PIN="101c31ea73c393ff1de546bdadf4addd520a56cd"
AGREE="LEADER_RECEIPT_MAJORITY_AGREE"
DISAGREE="LEADER_RECEIPT_MAJORITY_DISAGREE"
SCENARIOS={
 "basic":[AGREE],
 "timeout":["LEADER_TIMEOUT"],
 "successful_appeal":[AGREE,"VALIDATOR_APPEAL_SUCCESSFUL",DISAGREE],
 "complex":[AGREE,"VALIDATOR_APPEAL_UNSUCCESSFUL","VALIDATOR_APPEAL_SUCCESSFUL",AGREE],
}
PARAMS=[(100,200),(101,201),(1,1),(17,3),(999,1001),(200,100)]

def canonical(p):
    return json.dumps(p,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()

def run(upstream, experimental=False):
    upstream=Path(upstream).resolve()
    sha=subprocess.check_output(["git","-C",str(upstream),"rev-parse","HEAD"],text=True).strip()
    if sha!=PIN or subprocess.check_output(["git","-C",str(upstream),"status","--porcelain","--untracked-files=no"],text=True).strip():
        raise ValueError("Upstream checkout must match pinned clean source")
    patch_digest=None
    if experimental:
        from .experiment import apply
        patch_digest=hashlib.sha256(apply(upstream).encode()).hexdigest()
    sys.path.insert(0,str(upstream))
    from src.fee_simulator.core.path_to_transaction import path_to_transaction_results
    from src.fee_simulator.core.transaction_processing import process_transaction
    from src.fee_simulator.specification.invariants.checker import check_all_invariants
    addresses=["0x"+format(i,"040x") for i in range(1,1001)]
    rows=[]
    for (name,nodes),(leader,validator) in product(SCENARIOS.items(),PARAMS):
        path=["START",*nodes,"END"]
        try:
            tx,b=path_to_transaction_results(path=path,addresses=addresses,sender_address=addresses[-1],appealant_address=addresses[-2],leader_timeout=leader,validators_timeout=validator)
            events,labels=process_transaction(addresses,tx,b)
            ok,violations=check_all_invariants(events,b,tx,labels)
            data=[e.model_dump(mode="json") for e in events]
            expected=budget_oracle(leader,validator,b.appealRounds,b.rotations)
            audit=reconcile(data,b.senderAddress,expected)
            expected_bonds=validator_bond_oracle(labels,validator)
            actual_bonds={}
            for ev in data:
                if ev["role"]=="APPEALANT" and ev["cost"]>0:
                    idx=ev["round_index"]
                    actual_bonds[idx]=actual_bonds.get(idx,0)+ev["cost"]
            audit["checks"]["validator_bonds"]=actual_bonds==expected_bonds
            audit["expected_bonds_by_round"]=expected_bonds
            audit["actual_bonds_by_round"]=actual_bonds
            # Known outcomes for the two single-round official examples.
            if name=="basic":
                audit["checks"]["known_basic_reward"]=audit["refund"]==2*validator and audit["prior_credits"]==leader+3*validator
            if name=="timeout":
                audit["checks"]["known_timeout_reward"]=audit["prior_credits"]==leader//2 and audit["refund"]==expected-leader//2
            rows.append({"id":f"{name}-{leader}-{validator}","path":path,"leader_timeout":leader,"validator_timeout":validator,"budget":b.model_dump(mode="json"),"round_labels":labels,"event_count":len(data),"events_sha256":hashlib.sha256(canonical(data)).hexdigest(),"audit":audit,"upstream_ok":ok,"upstream_violations":violations,"pass":bool(ok and all(audit["checks"].values()))})
        except Exception as exc:
            # A rejected simulator scenario is evidence; never drop it or mark it PASS.
            rows.append({"id":f"{name}-{leader}-{validator}","path":path,"leader_timeout":leader,"validator_timeout":validator,"status":"EXECUTION_ERROR","error_type":type(exc).__name__,"error":str(exc)[:2000],"upstream_ok":False,"upstream_violations":[],"audit":{"checks":{}},"pass":False})
    p={"schema":1,"mode":"EXPERIMENTAL_LOCAL_PATCH" if experimental else "PINNED_OFFICIAL_SIMULATOR_OFFLINE","patch_sha256":patch_digest,"upstream_commit":PIN,"unit":"simulator_integer_time_unit","live_testnet":"NOT_RUN","rows":rows,"summary":{"scenarios":len(rows),"passed":sum(r["pass"] for r in rows),"execution_errors":sum(r.get("status")=="EXECUTION_ERROR" for r in rows),"independent_checks":sum(len(r["audit"]["checks"]) for r in rows),"independent_passed":sum(sum(r["audit"]["checks"].values()) for r in rows)}}
    return {"payload":p,"sha256":hashlib.sha256(canonical(p)).hexdigest()}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--upstream",required=True)
    parser.add_argument("--experimental",action="store_true")
    parser.add_argument("--out",default="gasproof-report.json")
    a=parser.parse_args()
    r=run(a.upstream,a.experimental)
    with Path(a.out).open("x",encoding="utf8") as f:
        json.dump(r,f,indent=2)
    print(json.dumps(r["payload"]["summary"]),r["sha256"])
    for row in r["payload"]["rows"]:
        if not row["pass"]:
            print(row["id"],row.get("error",""),row["upstream_violations"],[k for k,v in row["audit"]["checks"].items() if not v])
    return int(r["payload"]["summary"]["scenarios"]!=r["payload"]["summary"]["passed"])
if __name__=="__main__":
    raise SystemExit(main())
