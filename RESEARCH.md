# When two partial matches do not make one deployment

**47 of 50 platforms** had a peer from another submitter with the same accelerator label. Only **4 of 50** had one with the same label, node layout, CPU profile and software stack. The practical question is whether a single record supports the configuration a vendor proposes.

## One eight-device server, two different peers

For [NVIDIA’s B300 platform](https://github.com/mlcommons/inference_results_v6.1/blob/6623c6c8bac460c46a8768ac261bc0889c9c7f13/closed/NVIDIA/systems/B300-SXM-270GBx8_TRT.json), nine other submitters used the same accelerator label and node layout. [Oracle](https://github.com/mlcommons/inference_results_v6.1/blob/6623c6c8bac460c46a8768ac261bc0889c9c7f13/closed/Oracle/systems/B300-SXM-270GBx8_TRT.json) matched the CPU fields. [GigaComputing](https://github.com/mlcommons/inference_results_v6.1/blob/6623c6c8bac460c46a8768ac261bc0889c9c7f13/closed/GigaComputing/systems/G894-AD3-AAX7_B300-SXM-270GBx8_TRT.json) matched the stack fields. No other submitter documented the entire combination in a single record. Three target platforms in the snapshot had this pattern.

**One tag can change the answer.** The only difference between the NVIDIA and Oracle framework strings was a q3vl tag suffix, v6.1 versus v6.0. That tag may refer to another workload. The mismatch does not establish that their GPT-OSS engines differed. Before a pilot, ask which image and engine served GPT-OSS and whether that component participated.

The two matching pairs were [Inventec](https://github.com/mlcommons/inference_results_v6.1/blob/6623c6c8bac460c46a8768ac261bc0889c9c7f13/closed/Inventec/systems/P9000G7-B300-SXM-270GBx8_TRT.json) with [Supermicro](https://github.com/mlcommons/inference_results_v6.1/blob/6623c6c8bac460c46a8768ac261bc0889c9c7f13/closed/Supermicro/systems/SYS-822GS-NB3RT.json) and [Nebius](https://github.com/mlcommons/inference_results_v6.1/blob/6623c6c8bac460c46a8768ac261bc0889c9c7f13/closed/Nebius/systems/GB300-NVL72_GB300-288GB_aarch64x72_TRT.json) with [Oracle](https://github.com/mlcommons/inference_results_v6.1/blob/6623c6c8bac460c46a8768ac261bc0889c9c7f13/closed/Oracle/systems/GB300-NVL72_GB300-288GB_aarch64x72_TRT.json). Both pairs also matched on the declared host memory, accelerator memory and interconnect fields. Runtime equivalence remains untested.

## How the counts were checked

The [analysis plan](PROTOCOL.md) was recorded after inspecting the schema and before counting peers. The [summary](https://github.com/mlcommons/inference_results_v6.1/blob/6623c6c8bac460c46a8768ac261bc0889c9c7f13/summary.csv) had 53 records in scope. Two described mixed accelerators. One reported a different OS in its [system file](https://github.com/mlcommons/inference_results_v6.1/blob/6623c6c8bac460c46a8768ac261bc0889c9c7f13/closed/ASUSTeK/systems/XA_NB3I-E12_B300x8_TRT.json). We held all three for review. This flags a documentation question without judging the measurement.

Of 50 eligible records, 41 had another submitter with the same accelerator label and layout. Within that check, 18 also had CPU support and 12 had stack support. The joint count requires both on one peer. A separate SQLite implementation reproduced the counts from JSON. We checked the run summary headers and weight declarations for all 53 records. Both source formats describe the same submissions.

## A practical next test

Use three anonymized proposals to compare the time required to draft a verifiable vendor question with and without the report. Track cases where formatting or unrelated package versions obscured a real match. Procurement value and commercial demand remain untested.

## Source and scope

MLCommons, MLPerf® Inference v6.1 Closed Datacenter GPT-OSS-120B Server benchmark, Available, Tokens/s, retrieved 28 December 2026 UTC. The counts are unverified, based on declared metadata only. The scope excludes inferred runs. Different submitter names do not prove independence. There are no speed, energy, price or causal estimates here. [Reproduction and limitations](README.md) · [Source rights](THIRD_PARTY_NOTICES.md).

ChatGPT/Codex assisted with the analysis and verification. Cohort Lens is an independent project. Result not verified by MLCommons Association. The MLPerf name and logo are registered and unregistered trademarks of MLCommons Association in the United States and other countries. All rights reserved. Unauthorized use strictly prohibited. See www.mlcommons.org for more information.
