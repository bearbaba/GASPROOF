# GASPROOF — Fee Distribution Verification Lab

Independent verification of the official GenLayer fee simulator, pinned to [101c31e](https://github.com/genlayerlabs/genlayer-fee-distribution-simulator/tree/101c31ea73c393ff1de546bdadf4addd520a56cd).

The initial campaign runs the actual upstream engine for four official example paths across six timeout pairs, checks the upstream invariant checker's returned boolean (not merely its process exit code), and independently reconstructs the integer sender budget and fee pot from emitted events. Validator stake penalties are separate from appeal-bond burns. Known basic/timeout outcomes are independently checked. Mutation unit tests exercise detection of altered credits, refunds, deposits, recipients and sequence IDs.

## Reproduce
Python 3.12. Clone the upstream repo into upstream, checkout the pinned commit above, install its requirements, then run:
```sh
python -m unittest discover -s tests -v
python -m gasproof.campaign --upstream upstream
```
See CI for executed outcomes. The JSON report preserves failures and distinguishes offline time-unit accounting from on-chain gas. No real tokens, signatures, network transaction or Testnet settlement verified. Testnet comparison requires compatible finalized fee-event evidence, not a generic explorer gas-used field.

Proposed category: Gas Fees Simulator Tests. This initial offline campaign is not a completed Testnet submission.

## Initial observation

[Initial CI](https://github.com/bearbaba/GASPROOF/actions/runs/47309726089): 13 independent ledger unit tests passed. The actual pinned simulator raised a Pydantic integer validation error in leader_timeout_50_percent.py for a fractional earned value 50.5. The harness now records each scenario exception independently, preserving failure evidence instead of aborting before report creation. This is an offline simulator observation, not an on-chain finding.

## Full matrix results

[Verified run](https://github.com/bearbaba/GASPROOF/actions/runs/47309942623): 24 attempted, 2 full passes, 18 upstream invariant failures, 4 execution errors. 128/128 independent ledger checks passed on the 20 executed scenarios. See [findings](docs/FINDINGS.md). The red CI status is intentional evidence of failed cases, not a release success claim. Testnet parity not verified.

## Paired experimental campaign

A separate checkout of the same upstream commit receives four exact text edits covering three findings. No change to the official repository. Run `python -m gasproof.campaign --upstream experiment --experimental --out experimental.json` after cloning a second clean pinned checkout. Compare with `python -m gasproof.compare baseline.json experimental.json`. CI preserves expected-red baseline and fails unless the comparison gate passes. The narrow checker experiments cover the selected validator appeal paths only; they are not a general upstream fix or evidence of Solidity parity.

## Verified offline release

[Immutable source](https://github.com/bearbaba/GASPROOF/tree/ea86e2a0b4b87c8924b7a82175ea8d8ae4bac80b) · [Paired CI evidence](https://github.com/bearbaba/GASPROOF/actions/runs/47310892109) · [Release](docs/RELEASE.md).

Windows and Ubuntu: 16/16 unit tests, original 2/24 complete passes (18 invariant failures and 4 execution errors), experimental 24/24, 180/180 independent checks, 20/20 existing event digests preserved. Both platforms produced identical report digests. Download the standalone HTML and JSON reports from CI artifacts. This is an offline experimental result, not upstream acceptance or Testnet validation.

## Testnet adapter and public evidence viewer

`python -m gasproof.testnet` performs a bounded read-only Bradbury observation. [First live attempt](https://github.com/bearbaba/GASPROOF/actions/runs/47312841855): 26/26 unit tests, RPC unavailable, settlement parity NOT_VERIFIED. See docs/TESTNET.md. The static public/ viewer displays the verified offline snapshot, not a live feed. Complete reports remain in pinned CI artifacts.

Current network docs require the published Phase 3 node endpoint or a qualified node; the old Bradbury RPC is only a historical candidate. `python -m gasproof.chain_identity` independently observes the current documented base-chain identity and registry code presence without proving fee settlement. Website https://gasproof.vercel.app/.
