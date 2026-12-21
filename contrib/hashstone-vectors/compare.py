#!/usr/bin/env python3
"""Compare published CHECKSHRINCS fixtures. No node or script interpreter required."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
from urllib.request import urlopen

ROOT = "https://raw.githubusercontent.com/"
CORE = ("bitcoin-hashcover/bitcoin/a1ccb975db4e16aa95f54bbc741a4b2460e0c4b8/"
        "src/test/data/pq_script_assets.json",
        "94add2cb3418f610ce8e1c1971f7690fc0e0cdd23a5a82c767cae80fdb2018e0")
RUST = ("rbitcoin-org/rbitcoin/e3b2f3ed59581627aeadb33c5d6021864a67823a/"
        "crates/rbitcoin-consensus/tests/fixtures/pq_script_assets/pq_script_assets.json",
        "3c2ef72e854a3b143cd20dc30164f66fc66874d41b7077ee471286975eae2aaa")


def download(source):
    path, digest = source
    with urlopen(ROOT + path, timeout=45) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"unexpected file digest for {path}")
    return data


def unique_fields(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON field")
    return result


def index(data):
    rows = json.loads(data, object_pairs_hook=unique_fields)
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected a nonempty array")
    result = {}
    for n, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError(f"row {n}: expected an object")
        name = row.get("comment")
        if not isinstance(name, str) or not name.strip() or name in result:
            raise ValueError(f"row {n}: missing or duplicate comment")
        if ("success" in row) == ("failure" in row):
            raise ValueError(f"{name}: expected one outcome")
        if not {"tx", "flags", "prevouts", "index", "requires"} <= row.keys():
            raise ValueError(f"{name}: incomplete fixture")
        result[name] = row
    return result


def compare(core, rust):
    shared = core.keys() & rust.keys()
    changed = {}
    for name in sorted(shared):
        a, b = core[name], rust[name]
        fields = sorted(k for k in a.keys() | b.keys()
                        if k not in a or k not in b or
                        json.dumps(a[k], sort_keys=True) != json.dumps(b[k], sort_keys=True))
        if fields:
            changed[name] = fields
    extras = sorted(rust.keys() - core.keys())
    return {
        "core_count": len(core), "rbitcoin_count": len(rust),
        "identical": len(shared) - len(changed),
        "changed_fields": changed, "missing_in_rbitcoin": sorted(core.keys() - rust.keys()),
        "extra_in_rbitcoin": extras,
        "extra_by_prefix": dict(Counter(k.split("/", 1)[0] for k in extras)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", nargs=2, type=Path, metavar=("CORE", "RBITCOIN"))
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true", help="require identical case sets")
    args = parser.parse_args()
    try:
        data = ([p.read_bytes() for p in args.files] if args.files
                else [download(s) for s in (CORE, RUST)])
        report = compare(*(index(blob) for blob in data))
    except (ValueError, OSError) as exc:
        print(exc, file=sys.stderr)
        return 2
    output = dict(report)
    if not args.json:
        output["extra_in_rbitcoin"] = len(report["extra_in_rbitcoin"])
    print(json.dumps(output, indent=2, sort_keys=True))
    return int(bool(report["changed_fields"] or report["missing_in_rbitcoin"]
                    or (args.strict and report["extra_in_rbitcoin"])))


if __name__ == "__main__":
    sys.exit(main())
