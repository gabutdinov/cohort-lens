"""Render a self-contained projection. Omit scores, private notes and literal stack strings."""

import hashlib
import json
from html import escape
from pathlib import Path


def render(result):
    if not result["records"]:
        raise ValueError("No eligible platforms")
    payload = {k: v for k, v in result.items() if k != "records"}
    payload["records"] = []
    for record in result["records"]:
        f = record["fields"]
        fields = {
            k: f[k]
            for k in (
                "accelerator_model_name",
                "number_of_nodes",
                "accelerators_per_node",
                "total_accelerators",
                "host_processor_model_name",
                "host_processors_per_node",
                "host_processor_core_count",
                "operating_system",
                "weight_data_types",
            )
        }
        for k in (
            "framework",
            "host_memory_capacity",
            "accelerator_memory_capacity",
            "accelerator_interconnect",
        ):
            fields[k] = (
                "№ "
                + hashlib.sha256(
                    " ".join(f[k].casefold().split()).encode()
                ).hexdigest()[:10]
                if f[k]
                else None
            )
        payload["records"].append({**record, "fields": fields})
    data = (
        json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )
    base = Path(__file__).parent
    return (
        Path(__file__)
        .with_name("page.html")
        .read_text(encoding="utf8")
        .replace("__MIT__", escape((base / "LICENSE").read_text(encoding="utf8")))
        .replace(
            "__APACHE__",
            escape((base / "SOURCE-LICENSE.md").read_text(encoding="utf8")),
        )
        .replace("__DATA__", data)
    )
