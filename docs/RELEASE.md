# GASPROOF — verified offline release

## Evidence

- Pinned official simulator: 101c31ea73c393ff1de546bdadf4addd520a56cd.
- Tested GASPROOF source: https://github.com/bearbaba/GASPROOF/tree/ea86e2a0b4b87c8924b7a82175ea8d8ae4bac80b
- CI: https://github.com/bearbaba/GASPROOF/actions/runs/47310892109
- Original: 2/24 complete passes; 18 invariant failures, 4 execution errors, 148/148 independent checks on 20 executed cases.
- Experimental: 24/24, 180/180 independent checks, 16 unit tests per OS, 20 existing event digests unchanged.
- Baseline and experimental reports have identical SHA-256 across Windows/Linux, listed in EVIDENCE.md. Artifacts include standalone HTML and paired JSON reports.

## Scope and reproducibility

Follow README and pinned CI workflow. The experiment operates on a separate clean checkout; it does not alter the upstream repository. GP-01 concerns fractional timeout compensation rejected by an integer schema. GP-02 concerns refund recomputation over an already settled ledger. GP-03 concerns validator-only bond amounts and the -2 committee rule after unsuccessful appeals. Independent accounting covers the selected synthetic addresses and parameter matrix. Not an exhaustive proof, no upstream patch accepted, no on-chain vulnerability asserted.

## Remaining acceptance gate

Gas Fees Simulator Tests requires compatible Testnet evidence. This release is offline only. Do not substitute generic EVM gas receipts, base-chain connectivity, or simulator output for actual finalized GenLayer fee settlement. Confirm deployment/version, locked time-unit price, fee configuration, and per-role/bucket settlement before claiming parity. No transaction or real GEN spend was made. No contribution submitted. No public website deployed; HTML evidence available in Actions artifacts.
