"""Integer accounting independent of upstream refund/budget functions.

Model applies to the pinned simulator's time-unit fee pot, not total gas.
Stake penalties are deliberately kept outside the fee pot.
"""
def budget_oracle(leader, validator, appeals, rotations):
    if any(type(x) is not int or x < 0 for x in [leader, validator, appeals, *rotations]):
        raise ValueError("nonnegative integer required")
    if appeals > 8:
        raise ValueError("scope limited to eight appeals")
    normal = lambda i: 6 * 2**i - 1
    appeal = lambda i: 6 * 2**i + 1
    price = lambda i: (1 + (rotations[i] if i < len(rotations) else 0)) * (leader + normal(i)*validator)
    return (sum(price(i) for i in range(appeals+1))
            + sum(leader + appeal(i)*validator for i in range(appeals))
            + sum((5*price(i+1))//2-price(i+1) for i in range(appeals)))

def reconcile(events, sender, expected_deposit):
    if not events:
        raise ValueError("empty ledger")
    amounts=("cost","earned","staked","burned","slashed")
    for e in events:
        if any(type(e[k]) is not int or e[k]<0 for k in amounts):
            raise ValueError("invalid amount")
    final=events[-1]
    sender_deposit=sum(e["cost"] for e in events if e["role"]=="SENDER" and e["address"]==sender)
    bonds=sum(e["cost"] for e in events if e["role"]=="APPEALANT")
    other_cost=sum(e["cost"] for e in events)-sender_deposit-bonds
    credits_before_refund=sum(e["earned"] for e in events[:-1])
    bond_burns=sum(e["burned"] for e in events if e["role"]=="APPEALANT")
    stake_burns=sum(e["burned"] for e in events if e["role"]!="APPEALANT")
    residue=sender_deposit+bonds-credits_before_refund-bond_burns
    refund=final["earned"]
    checks={
      "ordered_event_ids":[e["sequence_id"] for e in events]==list(range(1,len(events)+1)),
      "sender_deposit":sender_deposit==expected_deposit,
      "single_sender_debit":sum(e["role"]=="SENDER" and e["address"]==sender and e["cost"]>0 for e in events)==(1 if expected_deposit else 0),
      "no_unclassified_debits":other_cost==0,
      "refund_destination":final["role"]=="SENDER" and final["address"]==sender and all(final[k]==0 for k in ("cost","burned","slashed","staked")),
      "exact_fee_pot":residue==refund and residue>=0,
    }
    return {"checks":checks,"deposit":sender_deposit,"appeal_bonds":bonds,"prior_credits":credits_before_refund,"bond_burns":bond_burns,"stake_burns":stake_burns,"refund":refund,"expected_refund":residue,"delta":residue-refund}


def validator_bond_oracle(labels, validator):
    """Independent limited-domain oracle: only validator appeals, at most eight."""
    bonds={}
    for i,label in enumerate(labels):
        if label.startswith("APPEAL_"):
            if not label.startswith("APPEAL_VALIDATOR_") or len(bonds)>=8:
                raise ValueError("outside oracle scope")
            size=6*2**len(bonds)+1
            if i and labels[i-1].startswith("APPEAL_") and "UNSUCCESSFUL" in labels[i-1]:
                size-=2
            bonds[i]=size*validator
    return bonds
