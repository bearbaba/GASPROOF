import unittest
from copy import deepcopy
from gasproof.ledger import budget_oracle,reconcile,validator_bond_oracle

def event(n,role,addr,**kw):
    return dict(sequence_id=n,role=role,address=addr,cost=0,earned=0,staked=0,burned=0,slashed=0)|kw

def example():
    return [event(1,None,"v",staked=1000),event(2,"SENDER","s",cost=100),event(3,"APPEALANT","a",cost=20),event(4,"VALIDATOR","v",earned=60,burned=30),event(5,"APPEALANT","a",burned=10),event(6,"SENDER","s",earned=50)]

class LedgerTests(unittest.TestCase):
    def test_budget_normal(self):self.assertEqual(budget_oracle(100,200,0,[0]),1100)
    def test_budget_rotations(self):self.assertEqual(budget_oracle(100,200,0,[2]),3300)
    def test_budget_appeal(self):self.assertEqual(budget_oracle(100,200,1,[0,0]),8350)
    def test_odd_reward_floor(self):self.assertEqual(budget_oracle(1,2,1,[0,0]),83)
    def test_clean(self):self.assertTrue(all(reconcile(example(),"s",100)["checks"].values()))
    def test_stake_penalty_separate(self):
        a=reconcile(example(),"s",100);self.assertEqual(a["stake_burns"],30);self.assertEqual(a["delta"],0)
    def test_mutant_credit(self):
        e=example();e[3]["earned"]+=1;self.assertFalse(reconcile(e,"s",100)["checks"]["exact_fee_pot"])
    def test_mutant_refund(self):
        e=example();e[-1]["earned"]+=1;self.assertFalse(reconcile(e,"s",100)["checks"]["exact_fee_pot"])
    def test_mutant_deposit(self):
        e=example();e[1]["cost"]+=1;self.assertFalse(reconcile(e,"s",100)["checks"]["sender_deposit"])
    def test_mutant_recipient(self):
        e=example();e[-1]["address"]="x";self.assertFalse(reconcile(e,"s",100)["checks"]["refund_destination"])
    def test_mutant_sequence(self):
        e=example();e[3]["sequence_id"]=3;self.assertFalse(reconcile(e,"s",100)["checks"]["ordered_event_ids"])
    def test_negative_amount(self):
        e=example();e[3]["earned"]=-1
        with self.assertRaises(ValueError):reconcile(e,"s",100)
    def test_bool_amount(self):
        e=example();e[3]["earned"]=True
        with self.assertRaises(ValueError):reconcile(e,"s",100)

    def test_first_validator_appeal(self):self.assertEqual(validator_bond_oracle(["NORMAL","APPEAL_VALIDATOR_SUCCESSFUL"],200),{1:1400})
    def test_consecutive_appeal_brake(self):self.assertEqual(validator_bond_oracle(["NORMAL","APPEAL_VALIDATOR_UNSUCCESSFUL","APPEAL_VALIDATOR_SUCCESSFUL"],200),{1:1400,2:2200})
    def test_unsupported_appeal(self):
        with self.assertRaises(ValueError):validator_bond_oracle(["NORMAL","APPEAL_LEADER_SUCCESSFUL"],200)
