"""Cohort Lens. Immutable, metadata-only deployment evidence audit."""

import argparse
import csv
import hashlib
import io
import json
import re
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REV = "6623c6c8bac460c46a8768ac261bc0889c9c7f13"
REPO = "mlcommons/inference_results_v6.1"
WEB = f"https://github.com/{REPO}/blob/{REV}/"
RAW = f"https://raw.githubusercontent.com/{REPO}/{REV}/"
LOCK = Path(__file__).with_name("sources.json")
SCOPE = {
    "version": "v6.1",
    "Division": "closed",
    "SystemType": "datacenter",
    "Availability": "available",
    "Model": "gpt-oss-120b",
    "MlperfModel": "gpt-oss-120b",
    "Scenario": "Server",
    "Units": "Tokens/s",
    "errors": "0",
    "inferred": "0",
    "compliance": "closed",
}
CHIP = "accelerator_model_name"
SHAPE = ("number_of_nodes", "accelerators_per_node", "total_accelerators")
HOST = (
    "host_processor_model_name",
    "host_processors_per_node",
    "host_processor_core_count",
)
STACK = ("framework", "operating_system", "weight_data_types")
EXTRA = (
    "host_memory_capacity",
    "accelerator_memory_capacity",
    "accelerator_interconnect",
)
STAGES = ("label", "shape", "host", "stack", "joint", "extra")
CHECK = {
    "Division": "division",
    "SystemType": "system_type",
    "Organization": "submitter",
    "Availability": "status",
    "SystemName": "system_name",
}
CHECK.update({k: k for k in (CHIP, *SHAPE[:2], *HOST, *STACK[:2])})
NULLS = {
    "",
    "n/a",
    "na",
    "none",
    "unknown",
    "null",
    "-",
    "not available",
    "not specified",
    "tbd",
}


def norm(value):
    if not isinstance(value, (str, int)) or isinstance(value, bool):
        return ""
    return " ".join(str(value).casefold().split())


def known(value):
    return norm(value) not in NULLS


def system_path(key):
    org, platform = key
    if not all(
        isinstance(v, str) and re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", v)
        for v in key
    ):
        raise ValueError("Unexpected platform path")
    return f"closed/{org}/systems/{platform}.json"


def prepare(rows):
    selected = {}
    for r in rows:
        if not all(r.get(k) == v for k, v in SCOPE.items()):
            continue
        key = (r["Organization"], r["Platform"])
        system_path(key)
        loc = (
            f"./closed/{key[0]}/results/{key[1]}/gpt-oss-120b/Server/performance/run_1"
        )
        if key in selected or r["Location"] != loc:
            raise ValueError("Duplicate or inconsistent platform path")
        selected[key] = r
    return selected


def reason(r, system):
    if any(not known(r.get(k)) for k in (CHIP, *SHAPE, *HOST, *STACK, "SystemName")):
        return "missing declaration"
    if any(x in norm(r[CHIP]) for x in (" + ", " and ")):
        return "mixed accelerators"
    if any(not re.fullmatch("[1-9][0-9]{0,8}", r[k]) for k in SHAPE + HOST[1:]):
        return "invalid counts"
    nodes, devices, total = (int(r[k]) for k in SHAPE)
    if nodes * devices != total:
        return "inconsistent device count"
    conflicts = [k for k, v in CHECK.items() if norm(r[k]) != norm(system.get(v))]
    if conflicts:
        return "CSV / system JSON: " + ", ".join(conflicts)
    return None


def differences(a, b, keys):
    return sorted(
        k
        for k in keys
        if not known(a[k]) or not known(b[k]) or norm(a[k]) != norm(b[k])
    )


def compare(records, i):
    """At each stage a single witness must satisfy every requirement."""
    a = records[i]
    vals = a["fields"]
    seen = {k: set() for k in STAGES}
    witnesses = []
    alternatives = set()
    for j, b in enumerate(records):
        org = norm(b["org"])
        other = b["fields"]
        if org == norm(a["org"]) or norm(vals[CHIP]) != norm(other[CHIP]):
            continue
        seen["label"].add(org)
        shape = differences(vals, other, SHAPE)
        if shape:
            witnesses.append({"index": j, "kind": "shape", "diff": shape})
            continue
        seen["shape"].add(org)
        h = differences(vals, other, HOST)
        s = differences(vals, other, STACK)
        if not h:
            seen["host"].add(org)
        if not s:
            seen["stack"].add(org)
        if not h and not s:
            seen["joint"].add(org)
            extra = differences(vals, other, EXTRA)
            if not extra:
                seen["extra"].add(org)
            witnesses.append({"index": j, "kind": "joint", "diff": extra})
        else:
            alternatives.add(frozenset(h + s))
            witnesses.append({"index": j, "kind": "recipe", "diff": sorted(h + s)})
    if seen["joint"]:
        state = "matched"
    elif seen["host"] and seen["stack"]:
        state = "split"
    elif seen["shape"]:
        state = "gap"
    elif seen["label"]:
        state = "size"
    else:
        state = "alone"
    # A smaller mismatch set dominates its supersets. Keep all incomparable sets.
    front = (
        []
        if seen["joint"]
        else sorted(
            (sorted(v) for v in alternatives if not any(u < v for u in alternatives)),
            key=lambda x: (len(x), x),
        )
    )
    return {
        "support": {k: len(v) for k, v in seen.items()},
        "state": state,
        "nearest": front,
        "witnesses": witnesses,
    }


def analyze(rows, systems):
    rows = list(rows)
    chosen = prepare(rows)
    records = []
    held = []
    for key, r in sorted(chosen.items()):
        system = systems.get(key)
        if system is None or not isinstance(system, dict):
            raise ValueError("Missing system file")
        item = {"org": key[0], "platform": key[1], "source": WEB + system_path(key)}
        why = reason(r, system)
        if why:
            held.append(dict(**item, reason=why))
            continue
        fields = {k: r[k] for k in (CHIP, *SHAPE, *HOST, *STACK)}
        fields.update(
            {k: system.get(k) if known(system.get(k)) else None for k in EXTRA}
        )
        records.append(dict(**item, fields=fields))
    pairs = 0
    org_pairs = set()
    for i, a in enumerate(records):
        a.update(compare(records, i))
        for p in a["witnesses"]:
            if p["index"] > i and p["kind"] == "joint":
                pairs += 1
                org_pairs.add(
                    tuple(sorted((norm(a["org"]), norm(records[p["index"]]["org"]))))
                )
    return {
        "revision": REV,
        "summary": WEB + "summary.csv",
        "scope": SCOPE,
        "inventory": len(rows),
        "selected": len(chosen),
        "total": len(records),
        "held": held,
        "orgs": len({norm(a["org"]) for a in records}),
        "pairs": pairs,
        "org_pairs": len(org_pairs),
        "coverage": {k: sum(bool(a["support"][k]) for a in records) for k in STAGES},
        "states": dict(Counter(a["state"] for a in records)),
        "records": records,
    }


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_checked(path, sha):
    if not path.is_file():
        raise ValueError(f"Missing {path.name}. Use --fetch to populate a fresh cache.")
    data = path.read_bytes()
    if digest(data) != sha:
        raise ValueError(f"SHA-256 mismatch for {path.name}. Use a clean cache.")
    return data


def obtain(root, name, sha, fetch):
    path = root / name
    if fetch and not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        for delay in range(3):
            try:
                with urllib.request.urlopen(
                    RAW + urllib.parse.quote(name), timeout=35
                ) as resp:
                    data = resp.read(2_000_001)
                break
            except OSError:
                if delay == 2:
                    raise
                time.sleep(delay + 1)
        if digest(data) != sha:
            raise ValueError(f"Unexpected bytes for {name}")
        with path.open("xb") as f:
            f.write(data)
    return read_checked(path, sha)


def load(root, fetch=False):
    manifest = json.loads(LOCK.read_text(encoding="utf8"))
    if manifest["revision"] != REV:
        raise ValueError("Wrong source revision")
    lock = manifest["sha256"]
    raw = obtain(root, "summary.csv", lock["summary.csv"], fetch)
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))
    selected = prepare(rows)
    if not selected or {system_path(k) for k in selected} | {"summary.csv"} != set(
        lock
    ):
        raise ValueError("Scope differs from source lock")

    def one(key):
        name = system_path(key)
        return key, json.loads(obtain(root, name, lock[name], fetch))

    with ThreadPoolExecutor(max_workers=4) as pool:
        systems = dict(pool.map(one, selected))
    return analyze(rows, systems)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Find other submitters with the same documented deployment fields."
    )
    parser.add_argument("--cache", type=Path, default=Path("source-cache"))
    parser.add_argument(
        "--fetch", action="store_true", help="download missing pinned public metadata"
    )
    parser.add_argument(
        "--out", type=Path, default=Path("review"), help="new output directory"
    )
    args = parser.parse_args(argv)
    try:
        if args.out.exists():
            raise ValueError("Use a new output directory")
        from presentation import render

        result = load(args.cache, args.fetch)
        files = {
            "cohorts.json": json.dumps(
                result, ensure_ascii=False, indent=2, allow_nan=False
            )
            + "\n",
            "index.html": render(result),
        }
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=args.out.parent) as t:
            pair = Path(t) / "audit"
            pair.mkdir()
            for name, content in files.items():
                (pair / name).write_text(content, encoding="utf8")
            pair.rename(args.out)
        print(
            f"{result['total']} eligible of {result['selected']} in scope. Joint support for {result['coverage']['joint']}."
        )
        print(args.out / "index.html")
        return 0
    except (ValueError, OSError, KeyError, TypeError, csv.Error) as e:
        print(f"Audit stopped: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
