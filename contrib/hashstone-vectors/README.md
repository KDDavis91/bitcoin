# CHECKSHRINCS fixture comparison

An independent check of the published script fixtures used by two projects relevant to Hashstone. The [draft BIP](https://github.com/bitcoin-hashcover/bips/blob/p2mr-checkshrincs/bip-checkshrincs.md#test-vectors) points to the Bitcoin Core fork snapshot below.

## Reproduce

From this directory with Python 3.10 or newer, run

```sh
python3 -m unittest -v
python3 compare.py
python3 compare.py --json > comparison.json
```

The default run downloads two pinned JSON files and verifies their SHA-256 digests. For local snapshots use `python3 compare.py --files core.json rbitcoin.json`. Local files are intentionally independent of the pinned digests.

## Result on 21 December 2026

| Fixture set | Cases | Expected success | Expected failure |
| --- | ---: | ---: | ---: |
| [Bitcoin Core fork](https://github.com/bitcoin-hashcover/bitcoin/blob/a1ccb975db4e16aa95f54bbc741a4b2460e0c4b8/src/test/data/pq_script_assets.json) | 104 | 58 | 46 |
| [rbitcoin](https://github.com/rbitcoin-org/rbitcoin/blob/e3b2f3ed59581627aeadb33c5d6021864a67823a/crates/rbitcoin-consensus/tests/fixtures/pq_script_assets/pq_script_assets.json) | 153 | 81 | 72 |

All 104 shared records match field for field. The extra rbitcoin cases have comment prefixes `p521/` (44) and `p2mr/` (5). These labels describe coverage and do not establish which rules a particular network has adopted.

The comparison pairs records by unique comment, ignoring row and object-key order. It preserves witness order and compares every field, including flags, expected errors and transaction bytes. A renamed comment appears as a removal and an addition. The JSON report lists extra cases by name and changed fields by case.

Exit 0 means all Core cases are present and identical. Exit 1 indicates a missing or changed case, or any extra case with `--strict`. Exit 2 indicates an input or download error. The pinned snapshots therefore return 0 by default and 1 in strict mode.

This checks fixture agreement only. Expected outcomes come from the files. No Bitcoin scripts are executed. Running each implementation against the same inputs is a separate validation step.
