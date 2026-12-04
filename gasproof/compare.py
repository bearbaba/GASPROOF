"""Compare paired reports without discarding failed cases."""
import argparse
import hashlib
import json
from pathlib import Path
from html import escape
from .campaign import canonical,PIN

def load(path,mode):
    r=json.loads(Path(path).read_text(encoding="utf8"))
    p=r["payload"]
    if hashlib.sha256(canonical(p)).hexdigest()!=r["sha256"] or p["mode"]!=mode or p["upstream_commit"]!=PIN:
        raise ValueError("Invalid report")
    rows=p["rows"]
    if len(rows)!=24 or len({x["id"] for x in rows})!=24:
        raise ValueError("Incomplete campaign")
    return r

def compare(a,b):
    x={r["id"]:r for r in a["payload"]["rows"]}
    y={r["id"]:r for r in b["payload"]["rows"]}
    if set(x)!=set(y):raise ValueError("Case mismatch")
    rows=[]
    for k,r in x.items():
        s=y[k]
        if any(r[f]!=s[f] for f in ("path","leader_timeout","validator_timeout")):raise ValueError("Inputs mismatch")
        def status(v):
            return "PASS" if v["pass"] else v.get("status","INVARIANT_FAIL")
        rows.append({"id":k,"baseline":status(r),"experimental":status(s),"unchanged_existing_events":r.get("events_sha256")==s.get("events_sha256") if "events_sha256" in r else None,"baseline_violations":r["upstream_violations"],"baseline_error":r.get("error"),"experimental_violations":s["upstream_violations"],"experimental_error":s.get("error"),"baseline_audit":r["audit"],"experimental_audit":s["audit"]})
    return {"schema":1,"mode":"OFFLINE_EXPERIMENT_COMPARISON","baseline_sha256":a["sha256"],"experimental_sha256":b["sha256"],"patch_sha256":b["payload"]["patch_sha256"],"summary":{"cases":len(rows),"baseline_pass":sum(r["baseline"]=="PASS" for r in rows),"experimental_pass":sum(r["experimental"]=="PASS" for r in rows),"unchanged_existing_events":sum(r["unchanged_existing_events"] is True for r in rows),"existing_event_changes":sum(r["unchanged_existing_events"] is False for r in rows)},"rows":rows,"live_testnet":"NOT_RUN"}

def render(p):
    e=lambda x:escape(str(x),quote=True)
    s=p["summary"]
    rows="".join("<tr><td>"+e(r["id"])+"</td><td>"+e(r["baseline"])+"</td><td>"+e(r["experimental"])+"</td><td>"+e(r["unchanged_existing_events"])+"</td><td>"+e("; ".join(r["baseline_violations"]) or r["baseline_error"] or "-")+"</td><td>"+e("; ".join(r["experimental_violations"]) or r["experimental_error"] or "-")+"</td></tr>" for r in p["rows"])
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>GASPROOF | Fee verification</title><style>body{{background:#f5f4ef;color:#242d39;font:15px/1.55 system-ui;margin:0}}main{{max-width:1250px;margin:auto;padding:28px}}header{{background:#192b39;color:white;border-radius:12px;padding:26px}}h1{{font-size:36px;margin:0}}.tiles{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:14px;margin:18px 0}}.tile,section{{background:white;padding:18px;border:1px solid #dedfd8;border-radius:10px}}.tile strong{{display:block;font-size:30px}}.scroll{{overflow:auto}}table{{border-collapse:collapse;width:100%;font-size:13px}}td,th{{padding:12px;text-align:left;vertical-align:top;border-bottom:1px solid #ddd}}th{{background:#edf0ee}}code{{overflow-wrap:anywhere}}footer{{margin-top:24px}}</style><main><header><small>GASPROOF / REPRODUCIBLE FEE ACCOUNTING</small><h1>Baseline vs experimental patch</h1><p>Official pinned simulator · integer time units · OFFLINE ONLY</p></header><div class="tiles"><div class="tile">Baseline passes<strong>{s["baseline_pass"]}/{s["cases"]}</strong></div><div class="tile">Experimental passes<strong>{s["experimental_pass"]}/{s["cases"]}</strong></div><div class="tile">Previously emitted ledgers unchanged<strong>{s["unchanged_existing_events"]}</strong></div></div><section><h2>Paired scenario results</h2><p>Experimental changes are local, not merged upstream. No deployed contract or Testnet parity claim.</p><div class="scroll"><table><thead><tr><th>Scenario</th><th>Baseline</th><th>Experimental</th><th>Existing ledger unchanged</th><th>Baseline evidence</th><th>Experimental evidence</th></tr></thead><tbody>{rows}</tbody></table></div></section><footer>Baseline SHA-256: <code>{e(p["baseline_sha256"])}</code><br>Experimental SHA-256: <code>{e(p["experimental_sha256"])}</code><br>Patch SHA-256: <code>{e(p["patch_sha256"])}</code></footer></main></html>"""

def main():
    p=argparse.ArgumentParser();p.add_argument("baseline");p.add_argument("experimental");a=p.parse_args()
    r=compare(load(a.baseline,"PINNED_OFFICIAL_SIMULATOR_OFFLINE"),load(a.experimental,"EXPERIMENTAL_LOCAL_PATCH"))
    Path("comparison.json").write_text(json.dumps(r,indent=2),encoding="utf8")
    Path("index.html").write_text(render(r),encoding="utf8")
    print(json.dumps(r["summary"]))
    return int(r["summary"]["experimental_pass"]!=24 or r["summary"]["baseline_pass"]!=2 or r["summary"]["existing_event_changes"]!=0)
if __name__=="__main__":raise SystemExit(main())
