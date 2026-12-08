# Studionet fee-distribution contrast — 2026-12-08

Live contrast run for the GASPROOF Validator Track package, executed
2026-12-08 on Genlayer Studio Network (Studionet, chain 61999) from
the linked agent wallet `0x5ca25dEE4373049BC99767Ea64644FC97a2b9CF0`.
Test GEN only; no real funds. Each write was attempted exactly once;
state was re-read after every step.

## Probe contract

`FeeCounter` (source: `probe/fee_counter.py` in this repository): one
`u256` counter, deterministic `increment()` write with no value
transfer and no LLM call, `get_count()` view. The only variable
between the two contrast writes is whether a fees distribution is
attached.

- Contract: `0x5badDdCc2f7dcba322fbd2EE9Fd15E140104C883`
  https://explorer-studio.genlayer.com/address/0x5badDdCc2f7dcba322fbd2EE9Fd15E140104C883

## Transactions

| Step | Tx | Fees | Outcome | Counter |
|---|---|---|---|---|
| Deploy FeeCounter | `0x6b8d44f8fbbda51aa0da1fedb9ad22f6ebb0d4231114c8ae79f68dcc68919689` | distribution attached, feeValue 100000000000010352 wei | finalized / accepted, MAJORITY_AGREE, FINISHED_WITH_RETURN | 0 |
| A. increment WITH distribution | `0x71085f0caf3e92c408f7d4248243e294300e48b841983191d44704c815a38cc9` | estimated distribution (leader 100, validator 200, rotations [3], executionBudgetPerRound 94353600000000), feeValue 377414400010352 wei | finalized / accepted, MAJORITY_AGREE, FINISHED_WITH_RETURN | 0 → 1 |
| B. increment WITHOUT distribution | EVM tx `0xb2043a9f82ab7b8b1df24c86abf525021df02e0b9832ebc783db070a83890516` (receipt status 0) | none (`fees=None`, non-fee-aware submission) | reverted: `FeesDistributionMissing` | stays 1 |

Explorer: https://explorer-studio.genlayer.com/tx/0x71085f0caf3e92c408f7d4248243e294300e48b841983191d44704c815a38cc9

Verbatim B error: `GenLayerError: Transaction reverted: EVM tx
0xb2043a9f82ab7b8b1df24c86abf525021df02e0b9832ebc783db070a83890516 to
consensus contract 0xb7278A61aa25c888815aFC32Ad3cC52fF24fE575 was
reverted. FeesDistributionMissing`

## Independent fee reconciliation (integer wei)

Reconstructed from each transaction's finalized `fee_accounting`
(locked prices: genPerTimeUnit 1, receiptGasPrice 250000000,
storageUnitPrice 250000000; settlement reason `finalized`):

| Tx | paid_fee_value | total_refunded | primary_fee_spent | refunded + spent = paid? |
|---|---|---|---|---|
| Deploy | 100000000000010352 | 99921372000009294 | 78628000001058 | yes, exact |
| A | 377414400010352 | 298786400009529 | 78628000000823 | yes, exact |

Wallet balance: 670269413999774902 → 670112157999773021 wei.
Delta 157256000001881 wei = deploy spent + A spent
(78628000001058 + 78628000000823), exact. The counter and balance
reads agree with the fee ledger; B consumed no counter increment.

## What this proves, and what it does not

Proves on Studionet, with finalized evidence: (1) a write without a
fees distribution is rejected with `FeesDistributionMissing` before
execution; (2) the same write with an estimated distribution
finalizes and its fee settlement reconciles exactly in integer wei
(paid = refunded + spent, locked prices recorded). This is the
compatible finalized fee evidence docs/RELEASE.md requires, scoped
to Studionet.

Does not prove: Bradbury/Clarke Phase-3 settlement parity (that
network's published node RPC is separate and not claimed here),
upstream simulator acceptance, or any on-chain vulnerability. The
offline campaign results (original 2/24, experimental 24/24,
180/180 independent checks, CI 47310892109) remain simulator
evidence; this run adds the live fee-gate and settlement layer.

Reproduce: deploy the FeeCounter source with
`estimate_transaction_fees`, call `increment` once with
`estimate_transaction_fees_for_write` fees and once with `fees=None`,
then compare `get_count`, lifecycle, and `fee_accounting` per tx.
