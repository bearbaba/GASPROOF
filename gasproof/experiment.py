"""Three narrowly scoped experimental changes, on a separate pinned checkout."""
from pathlib import Path
import subprocess
from .campaign import PIN

ROOT="src/fee_simulator/"
PATCHES=[
 ("core/round_fee_distribution/leader_timeout_50_percent.py","earned=budget.leaderTimeout / 2,","earned=budget.leaderTimeout // 2,"),
 ("specification/invariants/definitions/conservation_of_value.py","sender_refund = compute_sender_refund(\n        transaction_budget.senderAddress, fee_events, transaction_budget, round_labels\n    )","sender_refund = sender_earnings"),
 ("specification/invariants/definitions/appellant_consistency.py","+ transaction_budget.leaderTimeout\n            )","+ (0 if label.startswith(\"APPEAL_VALIDATOR\") else transaction_budget.leaderTimeout)\n            )"),
 ("specification/invariants/definitions/appeal_bond_consistency.py","+ transaction_budget.leaderTimeout\n                    )","+ (0 if label.startswith(\"APPEAL_VALIDATOR\") else transaction_budget.leaderTimeout)\n                    )"),
]

def apply(root):
    root=Path(root).resolve()
    if subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()!=PIN:
        raise ValueError("Wrong upstream revision")
    if subprocess.check_output(["git","-C",str(root),"status","--porcelain","--untracked-files=no"],text=True).strip():
        raise ValueError("Expected clean checkout")
    for rel,old,new in PATCHES:
        p=root/ROOT/rel
        s=p.read_text(encoding="utf8")
        if s.count(old)!=1:
            raise ValueError("Unexpected source: "+rel)
        s=s.replace(old,new)
        if rel.endswith("appellant_consistency.py"):
            needle="            expected_bond = (\n                expected_size * transaction_budget.validatorsTimeout"
            replacement="            if label.startswith(\"APPEAL_VALIDATOR\") and round_idx > 0 and round_labels[round_idx-1].startswith(\"APPEAL_\") and \"UNSUCCESSFUL\" in round_labels[round_idx-1]:\n                expected_size = max(1, expected_size - 2)\n"+needle
            if s.count(needle)!=1:raise ValueError("Unexpected appellant checker")
            s=s.replace(needle,replacement)
        if rel.endswith("appeal_bond_consistency.py"):
            needle="                    expected_bond = (\n                        expected_size * transaction_budget.validatorsTimeout"
            replacement="                    if label.startswith(\"APPEAL_VALIDATOR\") and i > 0 and round_labels[i-1].startswith(\"APPEAL_\") and \"UNSUCCESSFUL\" in round_labels[i-1]:\n                        expected_size = max(1, expected_size - 2)\n"+needle
            if s.count(needle)!=1:raise ValueError("Unexpected bond checker")
            s=s.replace(needle,replacement)
        p.write_text(s,encoding="utf8",newline="\n")
    return subprocess.check_output(["git","-C",str(root),"diff","--no-ext-diff"],text=True)
