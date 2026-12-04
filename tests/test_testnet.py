import unittest
from gasproof.testnet import inspect,amount,collect
TX="0x"+"1"*64
def sample():
    return {"id":TX,"statusName":"Finalized","roundData":[{}],"fees":{"deposit":"0","distribution":{"leaderTimeunitsAllocation":"100","validatorTimeunitsAllocation":"200","appealRounds":"0"},"locked":{"genPerTimeUnit":"123"},"consumed":{"executionConsumed":"0","storageFeeUsed":"0","messageFeesConsumed":"0","messageFeesBudgetTotal":"0"}}}
class TestReceipt(unittest.TestCase):
    def test_finalized_observation_never_parity(self):
        r=inspect(TX,sample(),{"status":"Finalized"})
        self.assertEqual(r["classification"],"FINALIZED_RECEIPT_FEE_FIELDS_OBSERVED")
        self.assertEqual(r["settlement_parity"],"NOT_VERIFIED")
    def test_missing_fee_echo(self):
        s=sample();s["fees"]=None
        self.assertEqual(inspect(TX,s,{"status":"Finalized"})["reason"],"FEE_ECHO_UNAVAILABLE")
    def test_pending(self):
        self.assertEqual(inspect(TX,sample(),{"status":"Accepted"})["reason"],"FINALITY_NOT_CORROBORATED")
    def test_wrong_id(self):
        self.assertEqual(inspect("0x"+"2"*64,sample(),{"status":"Finalized"})["reason"],"RECEIPT_ID_MISMATCH")
    def test_missing_locked_price(self):
        s=sample();s["fees"]["locked"]=None
        self.assertEqual(inspect(TX,s,{"status":"Finalized"})["reason"],"FEE_FIELDS_INCOMPLETE")
    def test_integer_validation(self):
        for v in (1,True,"01","-1","1.5",str(2**256)):
            with self.assertRaises(ValueError):amount(v)
    def test_exact_bigint(self):self.assertEqual(amount(str(2**256-1)),2**256-1)
    def test_chain_mismatch(self):
        self.assertEqual(collect(call=lambda *x:"0x1")["discovery"],"CHAIN_ID_MISMATCH")
    def test_bounded_no_candidates(self):
        def f(m,p):
            if m=="eth_chainId":return "0x107d"
            if m=="eth_blockNumber":return "0x1000"
            if m=="gen_getLogs":
                self.assertEqual(int(p[0]["toBlock"],16)-int(p[0]["fromBlock"],16),1999)
                return []
            self.fail(m)
        self.assertEqual(collect(call=f)["discovery"],"NO_CANDIDATES_IN_BOUNDED_RANGE")
    def test_rpc_error_stays_unverified(self):
        def f(*a):raise OSError()
        self.assertEqual(collect(call=f)["settlement_parity"],"NOT_VERIFIED")
