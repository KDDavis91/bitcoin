# Hashstone | Script interoperability report

**21 December 2026** · The [P-521 Core fork](https://github.com/rbitcoin-org/bitcoin/tree/823292296d5f9aa67df697d483589313d7bb5458) and [rbitcoin](https://github.com/rbitcoin-org/rbitcoin/tree/e3b2f3ed59581627aeadb33c5d6021864a67823a) agreed on **153 of 153 published cases**. Both implementations accepted 81 spends and rejected 72. All rejection reasons passed the native tests. Two local builds produced byte-identical reports.

[Full results by case](results/p521-2026-12-21.json) · [Original 104-case report](results/2026-12-21.json)

## What the P-521 run adds

The [original Core fork](https://github.com/bitcoin-hashcover/bitcoin/tree/a1ccb975db4e16aa95f54bbc741a4b2460e0c4b8) had 104 cases in common with rbitcoin. The P-521 fork adds 49. All 104 earlier verdicts and recorded error messages were unchanged.

| Cases | Both accepted | Both rejected | Total |
| --- | ---: | ---: | ---: |
| Original CHECKSHRINCS cases | 47 | 28 | 75 |
| Original P2MR cases | 11 | 18 | 29 |
| Additional P-521 cases | 20 | 24 | 44 |
| Additional P2MR cases with P-521 | 3 | 2 | 5 |
| **All cases** | **81** | **72** | **153** |

The 49 additional cases list `P521` in their deployment metadata. Of those, 47 run with the P-521 flag enabled (21 accepted and 26 rejected). Two deliberately exercise the inactive rules and both were accepted. The report preserves `requires` and records `p521_enabled` from the flags supplied to the verifier.

This is a regression check of the listed script inputs and flags. Both projects share the same [fixture source](https://github.com/rbitcoin-org/rbitcoin/blob/e3b2f3ed59581627aeadb33c5d6021864a67823a/crates/rbitcoin-consensus/tests/fixtures/README.md#L10). Agreement is evidence of consistent behaviour on these examples. It cannot establish full consensus equivalence, network activation or cryptographic security.

## Reproduce the results

Use a disposable Linux build environment. The runner downloads pinned third-party sources, verifies them and compiles the native tests in temporary directories under the working directory. It needs no node, wallet or blockchain data.

The local runs used Debian 13 x86-64, Python 3.12, GCC/G++ 14.2, Boost 1.83 headers, CMake 3.31, Ninja 1.13 and Rust/Cargo 1.100.1. Cargo uses the upstream lockfile. From `contrib/hashstone-vectors` run

```sh
python3 -m unittest -v
python3 compare.py --profile p521 --strict
python3 native.py --profile p521 --jobs 3 --output native-results.json
cmp native-results.json results/p521-2026-12-21.json
```

The two P-521 runs produced the following SHA-256 digest for the results file.

```text
dbe09257af4fe4405aea832542c589ef34e25438d0aad83ec7a2588c7943d5cd
```

The default profile remains `hashcover`. Reproduce the earlier comparison with

```sh
python3 native.py --profile hashcover --jobs 3 --output hashcover-results.json
cmp hashcover-results.json results/2026-12-21.json
```

For local source archives, pass `--archives DIR` with the matching GitHub tarballs named `bitcoin-<full commit>.tar.gz` and `rbitcoin-<full commit>.tar.gz`. Cargo still needs registry access or a populated cache. The runner checks each archive digest, embedded Git revision and fixture digest. Repackaged archives can fail the digest check.

## How the tests work

1. [compare.py](compare.py) pairs fixtures by unique comment and compares every field. Array order, including witness order, matters. JSON object key order and row order do not. The P-521 profile requires identical case sets for native replay.
2. [native.py](native.py) builds a focused Boost.Test target using [Core’s script test](https://github.com/rbitcoin-org/bitcoin/blob/823292296d5f9aa67df697d483589313d7bb5458/src/test/pq_script_assets_tests.cpp#L76) and flag parser. It links the production verifier. The P-521 run passed 1,841 assertions, including extra flag combinations. Each reported verdict is the call with the case’s listed flags.
3. Cargo runs [rbitcoin’s matching test](https://github.com/rbitcoin-org/rbitcoin/blob/e3b2f3ed59581627aeadb33c5d6021864a67823a/crates/rbitcoin-consensus/tests/script/pq_script_assets.rs#L232). It checks rejection reasons using [rbitcoin’s mapping](https://github.com/rbitcoin-org/rbitcoin/blob/e3b2f3ed59581627aeadb33c5d6021864a67823a/crates/rbitcoin-consensus/tests/script/pq_script_assets.rs#L33). Each row preserves both error descriptions, omitting the Rust transaction identifier suffix.
4. Test-only logging captures the verifiers’ return values before the native assertions. Production code and fixtures remain unchanged. Failed tests, skipped inputs, duplicate names and unexpected verdicts stop report generation.

## Pinned fixtures

| Implementation | Cases | Reference file |
| --- | ---: | --- |
| P-521 Core fork | 153 | [rbitcoin-org/bitcoin at 823292296d](https://github.com/rbitcoin-org/bitcoin/blob/823292296d5f9aa67df697d483589313d7bb5458/src/test/data/pq_script_assets.json) |
| Rust | 153 | [rbitcoin-org/rbitcoin at e3b2f3ed59](https://github.com/rbitcoin-org/rbitcoin/blob/e3b2f3ed59581627aeadb33c5d6021864a67823a/crates/rbitcoin-consensus/tests/fixtures/pq_script_assets/pq_script_assets.json) |
| Original Core fork | 104 | [bitcoin-hashcover/bitcoin at a1ccb975db](https://github.com/bitcoin-hashcover/bitcoin/blob/a1ccb975db4e16aa95f54bbc741a4b2460e0c4b8/src/test/data/pq_script_assets.json) |

For an input-only check, `python3 compare.py --profile p521 --json` lists changed fields and extra cases. Use `--files core.json rbitcoin.json` to supply other files without download digest checks. Exit 0 means all Core cases are identical in rbitcoin. Exit 1 signals a difference, including extra Rust cases when `--strict` is set. Exit 2 signals an input or download error. Strict mode reports the 49 extra Rust cases on the original profile.
