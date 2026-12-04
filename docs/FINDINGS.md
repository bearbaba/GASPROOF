# Offline findings — pinned upstream only

Exact upstream: 101c31ea73c393ff1de546bdadf4addd520a56cd. [Full run](https://github.com/bearbaba/GASPROOF/actions/runs/47309942623).

| ID | Observation | Scope |
|---|---|---|
| GP-01 | Four odd leader timeout inputs rejected by FeeEvent integer validation | Execution error |
| GP-02 | Conservation checker reports refund=0 on settled ledgers with nonzero refund | Suspected checker inconsistency |
| GP-03 | Validator appeal bond check expects leader+validator fees but engine charges validator-only | Suspected checker inconsistency |

GP-01: path START -> LEADER_TIMEOUT -> END with L=101, V=201 produces earned=50.5. The pinned [timeout transformer](https://github.com/genlayerlabs/genlayer-fee-distribution-simulator/blob/101c31ea73c393ff1de546bdadf4addd520a56cd/src/fee_simulator/core/round_fee_distribution/leader_timeout_50_percent.py) uses true division; FeeEvent requires an integer. A proposed floor-division change needs independent confirmation against the deployed Solidity implementation. No upstream patch applied.

GP-02: basic L=100 V=200: deposit=1100, non-sender credits=700, final refund=400. Independent exact balance passes. [Conservation checker](https://github.com/genlayerlabs/genlayer-fee-distribution-simulator/blob/101c31ea73c393ff1de546bdadf4addd520a56cd/src/fee_simulator/specification/invariants/definitions/conservation_of_value.py) recomputes refund over the already-settled event list; the refund implementation counts every earned credit, including the refund itself. It then reports refund=0 and a delta of 400. Small residuals may pass upstream tolerance=10. This evidence does not demonstrate lost funds.

GP-03: successful validator appeal L=100 V=200: observed bond=1400, checker expects=1500. The pinned [bond implementation](https://github.com/genlayerlabs/genlayer-fee-distribution-simulator/blob/101c31ea73c393ff1de546bdadf4addd520a56cd/src/fee_simulator/core/bond_computing.py) explicitly excludes leader fee from validator appeal quotes. Checker expectation appears inconsistent with that implementation. Confirm against the matching protocol revision before suggesting a fix.

The independent fee-pot audit checks exact balance of emitted events, not individual entitlement or independent consensus correctness. These observations are not claims of deployed vulnerabilities, confirmed upstream defects, or new independent exploits. No upstream issue has been filed.

## Testnet evidence gate

The fee simulator represents integer time-unit work accounting. A live comparison requires a finalized transaction on a fee-compatible deployment, exact consensus version and deployment identity, locked prices, round/appeal/rotation configuration, actual fee settlement, and a documented mapping of storage, receipt, message and reward routing buckets. A base-chain gas receipt alone is insufficient. See https://docs.genlayer.com/developers/decentralized-applications/fees-and-transaction-kit and https://docs.genlayer.com/api-references/genlayer-node/gen/gen_getTransactionReceipt. No Testnet evidence has been collected yet.

### GP-03 extension: consecutive appeals

The first experimental run recovered all four execution errors and passed 18/24 cases while preserving all 20 existing event digests. Six complex paths still failed both bond checkers: second appeal size 13 versus engine size 11. The pinned utils_round_sizes.py documents a -2 rule following an unsuccessful appeal. GASPROOF now independently reconstructs per-round validator bonds using that rule and applies matching narrow checker changes in the experimental checkout. This remains a limited offline experiment; no claim about other appeal types or deployed contracts.

Final paired experiment: all 24 selected cases pass after the isolated changes, 180/180 independent checks, 20 existing ledgers retain exact event hashes. Both Windows and Ubuntu confirm the same result. The correction is deliberately restricted to the tested scenarios; this is not general proof of all fee paths, upstream acceptance, or deployed Solidity parity. [Evidence](https://github.com/bearbaba/GASPROOF/actions/runs/47310892109).
