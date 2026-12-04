import unittest
from gasproof.chain_identity import collect,GENESIS
class TestIdentity(unittest.TestCase):
    def test_valid_identity_does_not_prove_settlement(self):
        def call(m,p):
            return {"eth_chainId":"0x107d","eth_getBlockByNumber":{"hash":GENESIS},"eth_getCode":"0x1234"}[m]
        r=collect(call)
        self.assertEqual(r["chain"],"PASS")
        self.assertEqual(r["genesis"],"PASS")
        self.assertEqual(len(r["registries"]),2)
        self.assertEqual(r["settlement_parity"],"NOT_VERIFIED")
    def test_wrong_genesis_stops_registry_probes(self):
        def call(m,p):
            if m=="eth_chainId":return "0x107d"
            if m=="eth_getBlockByNumber":return {"hash":"wrong"}
            self.fail(m)
        r=collect(call)
        self.assertEqual(r["genesis"],"FAIL")
        self.assertEqual(r["registries"],{})
