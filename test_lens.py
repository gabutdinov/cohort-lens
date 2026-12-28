"""Synthetic records only. No benchmark data needed."""

import json
import tempfile
import unittest
from pathlib import Path

import lens


def sample(org="A", tag="rack", **change):
    row = {
        "Organization": org,
        "Platform": tag,
        "SystemName": tag,
        "Model": "gpt-oss-120b",
        "MlperfModel": "gpt-oss-120b",
        "Scenario": "Server",
        "Units": "Tokens/s",
        "Division": "closed",
        "Availability": "available",
        "SystemType": "datacenter",
        "version": "v6.1",
        "compliance": "closed",
        "errors": "0",
        "inferred": "0",
        "number_of_nodes": "1",
        "accelerators_per_node": "8",
        "total_accelerators": "8",
        "host_processor_model_name": "CPU",
        "host_processors_per_node": "2",
        "host_processor_core_count": "96",
        "accelerator_model_name": "Example X",
        "framework": "Runner 2",
        "operating_system": "Linux 9",
        "weight_data_types": "fp4",
        "Location": f"./closed/{org}/results/{tag}/gpt-oss-120b/Server/performance/run_1",
        "Result": "SECRET_RESULT",
        "notes": "SECRET_NOTE",
        "Accuracy": "SECRET_METRIC",
    }
    row.update(change)
    m = {
        k: row[k]
        for k in (
            "number_of_nodes",
            "accelerators_per_node",
            "host_processor_model_name",
            "host_processors_per_node",
            "host_processor_core_count",
            "accelerator_model_name",
            "framework",
            "operating_system",
        )
    }
    m.update(
        submitter=org,
        system_name=tag,
        division="closed",
        system_type="datacenter",
        status="available",
        accelerator_memory_capacity="50 GB",
        host_memory_capacity="2 TB",
        accelerator_interconnect="Mesh",
        hw_notes="SECRET_TEXT",
    )
    return row, m


def report(*pairs):
    return lens.analyze(
        [x for x, y in pairs], {(x["Organization"], x["Platform"]): y for x, y in pairs}
    )


class Match(unittest.TestCase):
    def test_scope(self):
        for key, value in {
            "Division": "open",
            "Availability": "preview",
            "SystemType": "edge",
            "Scenario": "Offline",
            "version": "v6.0",
            "Model": "gpt-oss-120b-99.9",
            "MlperfModel": "other",
            "Units": "Queries/s",
            "errors": "1",
            "inferred": "1",
            "compliance": "open",
        }.items():
            with self.subTest(key=key):
                self.assertEqual(
                    report(sample(), sample("B", **{key: value}))["total"], 1
                )

    def test_confounds(self):
        for key in (
            "host_processor_model_name",
            "host_processors_per_node",
            "host_processor_core_count",
            "framework",
            "weight_data_types",
            "operating_system",
        ):
            with self.subTest(key=key):
                a = report(sample(), sample("B", **{key: "9"}))["records"][0]
                self.assertEqual(a["support"]["shape"], 1)
                self.assertEqual(a["support"]["joint"], 0)
                self.assertEqual(a["nearest"], [[key]])

    def test_shape(self):
        for override in [
            {"number_of_nodes": "2", "accelerators_per_node": "4"},
            {"accelerators_per_node": "4", "total_accelerators": "4"},
        ]:
            a = report(sample(), sample("B", **override))["records"][0]
            self.assertEqual(a["support"]["label"], 1)
            self.assertEqual(a["support"]["shape"], 0)
            self.assertEqual(a["nearest"], [])

    def test_label(self):
        self.assertEqual(
            report(sample(), sample("B", accelerator_model_name=" EXAMPLE   x "))[
                "pairs"
            ],
            1,
        )
        self.assertEqual(
            report(sample(), sample("B", accelerator_model_name="Example X Max"))[
                "coverage"
            ]["label"],
            0,
        )

    def test_disjoint(self):
        r = report(
            sample(),
            sample("B", framework="Other"),
            sample("C", host_processor_core_count="64"),
        )
        a = r["records"][0]
        self.assertEqual(
            [a["support"][k] for k in ("host", "stack", "joint")], [1, 1, 0]
        )
        self.assertEqual(a["state"], "split")
        self.assertEqual(r["states"]["split"], 1)

    def test_alternative_field_sets(self):
        a = report(
            sample(),
            sample("B", framework="x"),
            sample("C", framework="x", operating_system="x"),
            sample("D", host_processor_core_count="22", host_processors_per_node="1"),
        )["records"][0]
        self.assertEqual(
            a["nearest"],
            [["framework"], ["host_processor_core_count", "host_processors_per_node"]],
        )

    def test_submitter_and_pairs(self):
        r = report(sample(), sample("A", "node2"), sample("B", "n"), sample("B", "n2"))
        self.assertEqual((r["pairs"], r["org_pairs"]), (4, 1))
        self.assertEqual(r["records"][0]["support"]["joint"], 1)
        self.assertEqual(report(sample(), sample("A", "backup"))["pairs"], 0)

    def test_secondary_unknown(self):
        a, b = sample(), sample("B")
        for v in ["", "N/A", None, "Different"]:
            a[1]["accelerator_interconnect"] = b[1]["accelerator_interconnect"] = v
            if v == "Different":
                b[1]["accelerator_interconnect"] = "Mesh"
            r = report(a, b)
            self.assertEqual((r["coverage"]["joint"], r["coverage"]["extra"]), (2, 0))

    def test_missing_invalid_and_mixed(self):
        for invalid in (
            {"operating_system": "n/a"},
            {"host_processors_per_node": "0"},
            {"total_accelerators": "1"},
            {"accelerator_model_name": "X + Y"},
            {"weight_data_types": ""},
            {"number_of_nodes": "1.5"},
        ):
            r = report(sample(), sample("B", **invalid))
            self.assertEqual((r["total"], len(r["held"])), (1, 1))

    def test_conflict(self):
        b = sample("B")
        b[1]["operating_system"] = "Other"
        r = report(sample(), b)
        self.assertEqual(r["total"], 1)
        self.assertIn("operating_system", r["held"][0]["reason"])

    def test_fail_closed(self):
        with self.assertRaises(ValueError):
            report(sample(), sample())
        with self.assertRaises(ValueError):
            report(sample(Location="../fake"))
        with self.assertRaises(ValueError):
            lens.analyze([sample()[0]], {})
        with self.assertRaises(ValueError):
            report(sample(tag="../oops"))

    def test_projection_order_and_scores(self):
        a, b = sample(), sample("B")
        r = report(a, b)
        self.assertNotIn("SECRET", json.dumps(r))
        b[0]["Result"] = "0.0001"
        self.assertEqual(r, report(b, a))

    def test_sha_and_offline(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "s.csv"
            with self.assertRaises(ValueError):
                lens.read_checked(path, "0" * 64)
            path.write_text("changed")
            with self.assertRaises(ValueError):
                lens.read_checked(path, "0" * 64)
