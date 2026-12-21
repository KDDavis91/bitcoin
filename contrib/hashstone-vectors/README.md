# Hashstone | Shared script tests

The [Bitcoin Core fork](https://github.com/bitcoin-hashcover/bitcoin/tree/a1ccb975db4e16aa95f54bbc741a4b2460e0c4b8) and [rbitcoin](https://github.com/rbitcoin-org/rbitcoin/tree/e3b2f3ed59581627aeadb33c5d6021864a67823a) agreed on all **104 shared cases** on 21 December 2026. Both returned the expected verdict for every case. The tests also checked the expected rejection reasons.

| Shared case prefix | Both accepted | Both rejected | Total |
| --- | ---: | ---: | ---: |
| `p2mr/` | 11 | 18 | 29 |
| `checkshrincs/` | 47 | 28 | 75 |
| **Total** | **58** | **46** | **104** |

[View the per-case results](results/2026-12-21.json). Each entry includes the expected verdict and the two observed verdicts. Rejections include both implementations’ own error messages.

rbitcoin also ran **49 additional cases** (23 accepted, 26 rejected). Those cases include 44 with the `p521/` prefix and five with `p2mr/`. They have no counterpart in this Core snapshot and are excluded from the table. This run establishes compatibility on these published fixtures only. In particular, it cannot establish P-521 interoperability across the two implementations or full Hashstone consensus compatibility.

## Reproduce the native run

Run from this directory on Linux. The runner downloads and compiles pinned third-party source code, so use a disposable build environment. It runs local unit tests without starting a node or using a wallet.

The recorded run used Python 3.12, GCC/G++ 14.2 (C++20), Boost 1.83 headers, CMake 3.31, Ninja 1.13 and Rust/Cargo 1.100.1 on Debian 13 x86-64. The Rust project specifies 1.99.1 in its toolchain file. Cargo uses its checked-in lockfile.

```sh
python3 -m unittest -v
python3 native.py --jobs 3 --output native-results.json
cmp native-results.json results/2026-12-21.json
```

Allow room for temporary builds under the current directory. To use local source archives, pass `--archives DIR` with both GitHub tarballs named `bitcoin-<full commit>.tar.gz` and `rbitcoin-<full commit>.tar.gz`. Cargo still needs a registry connection or a populated cache. The runner verifies the archive digests, embedded Git revisions and fixture digests before compiling. A repackaged archive will fail the digest check.

### What actually runs

1. [compare.py](compare.py) pairs rows by unique comment and checks every input and expected result before the native run.
2. [native.py](native.py) builds a focused Boost.Test executable from [Core’s asset test](https://github.com/bitcoin-hashcover/bitcoin/blob/a1ccb975db4e16aa95f54bbc741a4b2460e0c4b8/src/test/pq_script_assets_tests.cpp#L74) and the upstream flag parser. It links the production script verifier. The test completed 1,065 assertions, including additional flag combinations. The report counts only the call using each case’s listed flags.
3. Cargo runs [rbitcoin’s matching test](https://github.com/rbitcoin-org/rbitcoin/blob/e3b2f3ed59581627aeadb33c5d6021864a67823a/crates/rbitcoin-consensus/tests/script/pq_script_assets.rs#L232) on its full fixture set. The test checks its native errors against [rbitcoin’s own mapping](https://github.com/rbitcoin-org/rbitcoin/blob/e3b2f3ed59581627aeadb33c5d6021864a67823a/crates/rbitcoin-consensus/tests/script/pq_script_assets.rs#L33). For example, Core reports `Invalid Schnorr signature` where rbitcoin reports `tapscript CHECKSIG failed`.
4. The runner adds logging only to the temporary test sources. It records each verifier’s return value before the native assertions and leaves the production code and fixtures unchanged. A failing test, skipped case, duplicate name, unexpected verdict or missing result stops report generation.

## Compare the fixture files alone

The [draft BIP](https://github.com/bitcoin-hashcover/bips/blob/p2mr-checkshrincs/bip-checkshrincs.md#test-vectors) identifies the Core snapshot. To check the JSON data without compiling either project, use

```sh
python3 compare.py
python3 compare.py --json > comparison.json
```

| Fixture set | Cases | Expected success | Expected failure |
| --- | ---: | ---: | ---: |
| [Bitcoin Core fork](https://github.com/bitcoin-hashcover/bitcoin/blob/a1ccb975db4e16aa95f54bbc741a4b2460e0c4b8/src/test/data/pq_script_assets.json) | 104 | 58 | 46 |
| [rbitcoin](https://github.com/rbitcoin-org/rbitcoin/blob/e3b2f3ed59581627aeadb33c5d6021864a67823a/crates/rbitcoin-consensus/tests/fixtures/pq_script_assets/pq_script_assets.json) | 153 | 81 | 72 |

The comparison ignores row and object-key order and preserves array order, including witness order. A renamed comment appears as a removal and an addition. The JSON report lists extra cases by name and changed fields by case.

Downloads are checked against pinned SHA-256 digests. To supply other files without digest checks, use `python3 compare.py --files core.json rbitcoin.json`. Exit 0 means all Core cases are present and identical. Exit 1 indicates a missing or changed case, or any extra case with `--strict`. Exit 2 indicates an input or download error. The pinned fixtures return 0 by default and 1 in strict mode.
