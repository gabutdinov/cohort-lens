"""Cross-check the pinned snapshot with official JSON, run files and SQLite.

Uses the CLI's hash-checking transport only. No Python matching functions used.
"""

import argparse
import json
import re
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from lens import REV, obtain


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def verify(cache, report, fetch):
    lock = json.loads(Path(__file__).with_name("verification.json").read_text())
    require(lock["revision"] == REV == report["revision"], "revision")
    files = lock["sha256"]
    with ThreadPoolExecutor(4) as ex:
        blobs = dict(
            zip(
                files,
                ex.map(lambda p: obtain(cache, p, files[p], fetch), files),
                strict=True,
            )
        )
    source = json.loads(blobs["summary.json"]).values()
    db = sqlite3.connect(":memory:")
    db.execute(
        "create table entries (id text primary key, org, chip, layout, cpu, software, details)"
    )

    def key(record, names):
        return json.dumps(
            [" ".join(str(record[n]).lower().split()) for n in names.split()]
        )

    checked = 0
    held = set()
    for r in source:
        if (
            r["version"],
            r["Model"],
            r["MlperfModel"],
            r["Scenario"],
            r["Units"],
            r["Availability"],
            r["Division"],
            r["SystemType"],
            r["inferred"],
            r["errors"],
            r["compliance"],
        ) != (
            "v6.1",
            "gpt-oss-120b",
            "gpt-oss-120b",
            "Server",
            "Tokens/s",
            "available",
            "closed",
            "datacenter",
            0,
            0,
            "closed",
        ):
            continue
        checked += 1
        org = r["Organization"]
        platform = r["Platform"]
        uid = org + "/" + platform
        base = r["Location"].removeprefix("./")
        run = blobs[base + "/mlperf_log_summary.txt"].decode()
        for field, value in [
            ("Scenario", "Server"),
            ("Result is", "VALID"),
            ("Mode", "PerformanceOnly"),
            ("performance_sample_count", "6396"),
        ]:
            require(
                re.search(
                    "^" + field + r"[ \t]*:[ \t]*" + value + r"[ \t]*$",
                    run,
                    re.MULTILINE,
                ),
                uid + " " + field,
            )
        m = json.loads(
            blobs[base.removesuffix("/performance/run_1") + "/measurements.json"]
        )
        require(
            m["weight_data_types"].lower() == r["weight_data_types"].lower(),
            uid + " weights",
        )
        s = json.loads(blobs[f"closed/{org}/systems/{platform}.json"])
        if (
            re.search(r" \+ | and ", s["accelerator_model_name"], re.IGNORECASE)
            or s["operating_system"] != r["operating_system"]
        ):
            held.add(uid)
            continue
        require(
            int(s["number_of_nodes"]) * int(s["accelerators_per_node"])
            == int(r["total_accelerators"]),
            uid + " nodes",
        )
        require(
            s["submitter"] == org
            and s["system_type"] == "datacenter"
            and s["status"] == "available"
            and s["division"] == "closed",
            uid + " scope",
        )
        columns = (
            "host_memory_capacity accelerator_memory_capacity accelerator_interconnect"
        )
        detail = (
            key(s, columns)
            if all(
                str(s.get(n)).strip().lower()
                not in ("none", "", "na", "n/a", "unknown")
                for n in columns.split()
            )
            else None
        )
        db.execute(
            "insert into entries values(?,?,?,?,?,?,?)",
            (
                uid,
                org.lower(),
                s["accelerator_model_name"].casefold(),
                key(s, "number_of_nodes accelerators_per_node"),
                key(
                    s,
                    "host_processor_model_name host_processors_per_node host_processor_core_count",
                ),
                key({**s, **m}, "framework operating_system weight_data_types"),
                detail,
            ),
        )
    require(
        checked == report["selected"]
        and held == {a["org"] + "/" + a["platform"] for a in report["held"]},
        "held records",
    )
    sql = """
    SELECT a.id, COUNT(DISTINCT b.org),
      COUNT(DISTINCT CASE WHEN a.layout=b.layout THEN b.org END),
      COUNT(DISTINCT CASE WHEN a.layout=b.layout AND a.cpu=b.cpu THEN b.org END),
      COUNT(DISTINCT CASE WHEN a.layout=b.layout AND a.software=b.software THEN b.org END),
      COUNT(DISTINCT CASE WHEN a.layout=b.layout AND a.cpu=b.cpu AND a.software=b.software THEN b.org END),
      COUNT(DISTINCT CASE WHEN a.layout=b.layout AND a.cpu=b.cpu AND a.software=b.software AND a.details=b.details THEN b.org END)
    FROM entries a LEFT JOIN entries b ON a.org<>b.org AND a.chip=b.chip GROUP BY a.id"""
    counts = {k: v for k, *v in db.execute(sql)}
    stages = ["label", "shape", "host", "stack", "joint", "extra"]
    actual = {
        a["org"] + "/" + a["platform"]: [a["support"][k] for k in stages]
        for a in report["records"]
    }
    require(
        counts == actual and len(counts) == len(report["records"]) == report["total"],
        "SQL support mismatch",
    )
    require(len(source) == report["inventory"], "inventory")
    require(
        db.execute("select count(distinct org) from entries").fetchone()[0]
        == report["orgs"],
        "organization count",
    )
    coverage = {
        stage: sum(v[j] > 0 for v in counts.values()) for j, stage in enumerate(stages)
    }
    require(coverage == report["coverage"], "aggregate coverage mismatch")
    states = {}
    for a in report["records"]:
        chip, shape, host, stack, joint, _ = counts[a["org"] + "/" + a["platform"]]
        expected = (
            "matched"
            if joint
            else "split"
            if host and stack
            else "gap"
            if shape
            else "size"
            if chip
            else "alone"
        )
        require(expected == a["state"], "platform state mismatch")
        states[expected] = states.get(expected, 0) + 1
    require(states == report["states"], "aggregate state mismatch")
    pairs = list(
        db.execute("""SELECT a.id,b.id FROM entries a JOIN entries b
        USING (chip,layout,cpu,software) WHERE a.org<b.org""")
    )
    require(len(pairs) == report["pairs"], "pair count")
    by_org = {(a.split("/")[0].lower(), b.split("/")[0].lower()) for a, b in pairs}
    require(len(by_org) == report["org_pairs"], "organization pair count")
    split = sum(bool(h and s and not j) for _, _, h, s, j, _ in counts.values())
    require(split == report["states"].get("split", 0), "split count")
    print(
        f"Checked {checked} run summaries and weight declarations. SQL verified {len(counts)} records, {len(pairs)} pairs, {split} split cases."
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--cache", type=Path, default=Path("source-cache"))
    cli.add_argument("--report", type=Path, default=Path("review/cohorts.json"))
    cli.add_argument("--fetch", action="store_true")
    opts = cli.parse_args()
    verify(opts.cache, json.loads(opts.report.read_text(encoding="utf8")), opts.fetch)
