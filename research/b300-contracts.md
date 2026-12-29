# Buying GPU capacity for a seven-day job

*Cohort Lens · Two B300 agreements · 29 December 2026*

Suppose you need eight GPU servers for a job that runs for seven days without interruption. Two clusters each have **716 hours of joint availability** in a 30-day month. Only one has a long enough stretch to finish the job.

This hypothetical example points to two questions for a buyer. **When does billing start? How long must all the servers be usable together?** Public disclosures from Unity Group and Axe Compute show why each question needs its own evidence.

## Unity Group and Multipolar — what counts as available?

On 20 March 2026, Unity Group Holdings International Limited signed a three-year agreement with PT Multipolar Technology Tbk to supply computing services for resale in Indonesia. The [23 March announcement, pages 2–4](https://www.hkexnews.hk/listedco/listconews/sehk/2026/0323/2026032301010.pdf#page=2) ties the start of the term to availability for resale **and** the end user’s ability to access and use the service. Unity disclosed a monthly fee of USD 3,438,592. Over 36 months that gives USD 123,789,312 in expected revenue. Signing alone does not establish when billing began or what a customer paid.

The same announcement sets a **99.5% availability target per individual GPU server per service cycle**. Scheduled maintenance and certain agreed events are excluded. A shortfall triggers a rebate mechanism and does not by itself constitute default. The summary leaves open how long the cycle is and whether a buyer can claim a remedy when a distributed job cannot run even though each server meets its target.

The unit also matters. The [6 March memorandum, pages 1–2](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0306/2026030600473.pdf) referred to capacity for 1,024 GPUs. The 23 March announcement described 1,024 HGX B300 eight-GPU units. The [30 November results, page 39](https://www.hkexnews.hk/listedco/listconews/sehk/2026/1130/2026113001582.pdf#page=39) and the [interim report filed 18 December, PDF page 24](https://www.unitygroup.eco/upload/files/financial_report/2026/20261218045532_19_en.pdf#page=24) specify **1,024 GPU servers**. Eight GPUs per server would imply 8,192 GPUs. The installed count is unverified, so a per-GPU price would be speculative.

The interim report describes negotiations over hosting and capacity supply. A check of [Unity’s announcements](https://www.unitygroup.eco/ir-company-announcements.php?lang=en) through 29 December found no later confirmation of commencement or cancellation. Ask for a signed inventory and dated proof of end-user access.

## How 716 available hours can leave no seven-day window

**Hypothetical scenario.** A job needs the same eight servers for 168 uninterrupted hours within a 30-day window. It cannot checkpoint, migrate or use spares. Assume no exclusions, no restart overhead and one 30-minute outage on each server. Allow any start time that lets the job finish within the month. The schedules below are invented for this example.

Each server is available for 43,170 of 43,200 minutes, or **99.931%**, above a 99.5% per-server target in every row. The outages differ only in timing.

| Outage timing | Joint uptime | Longest usable window | Seven-day job fits? |
| --- | ---: | ---: | :---: |
| All at once at hour 0 | 99.931% | 719.5 h | Yes |
| Back to back at the start | 99.444% | 716 h | Yes |
| Every 72 h from hour 72 | 99.444% | 143.5 h | No |

To reproduce the table, start at hour 0. Merge overlapping outages so each unavailable minute counts once. Joint uptime is `(43,200 − merged downtime in minutes) / 43,200`, expressed as a percentage. The longest window is the largest gap without any outage, including gaps at the start and end of the month.

In the last two rows, downtime totals `8 × 30 = 240` minutes. Both leave 716 usable hours. In the last row the eighth outage ends at hour `8 × 72 + 0.5 = 576.5`. The longest gap runs from there to hour 720, leaving **143.5 hours**, 24.5 hours short of the job’s requirement.

> The table shows when a job could have fit in hindsight. To schedule it in advance, ask the operator to guarantee all eight servers together for 168 continuous hours, starting no later than hour 552 (720 − 168). Agree how much advance notice the operator must give.

## Axe Compute and Duos — which agreement governs acceptance?

In Georgia, the GPU count stayed the same while the contract term and the reseller arrangement changed.

- **22 April.** [Axe Compute disclosed](https://www.sec.gov/Archives/edgar/data/1446159/000117184326002636/f8k_042226.htm) approximately USD 260 million over 36 months for 2,304 B300 GPUs and high-speed storage. The original terms included a deposit, prepayment and monthly advance payments on a take-or-pay basis. On [27 May](https://investors.axecompute.com/node/16316/pdf), Axe reported a USD 43 million receipt ahead of planned monthly billing at go-live.
- **30 September.** [Duos sold the entity](https://www.sec.gov/Archives/edgar/data/1396536/000107997326001318/duot_8k.htm) holding 288 Supermicro B300 servers. [Axe’s quarterly filing](https://www.sec.gov/Archives/edgar/data/1446159/000117184326007507/agpu20260930_10q.htm) identifies eight GPUs per server and says a five-year contract replaced the April agreement. The filing also says Axe ended its direct agreement with Meta 1 Network Group Limited in October. Axe supplies Duos Edge AI, which resells the capacity to Meta 1.
- **November.** [The Duos quarterly filing](https://www.sec.gov/Archives/edgar/data/1396536/000107997326001535/duos_10q-093026.htm) describes fixed monthly end-customer fees based on full utilization for 60 months regardless of actual usage, with credits for availability shortfalls. [Axe reported on 17 November](https://www.sec.gov/Archives/edgar/data/1446159/000117184326007509/exh_991.htm) that customer acceptance was underway. The cluster had yet to enter service on 30 September.
- **2 December.** [Axe announced](https://investors.axecompute.com/news-releases/news-release-details/axe-computes-2304-gpu-nvidia-b300-ai-factory-georgia-live-and) that all 288 nodes in Columbus, Georgia, had entered service after acceptance on customer workloads. It reported a five-year contract worth USD 352.6 million and revenue recognition beginning in the fourth quarter. The announcement gives no reproducible workload thresholds or measured results.

The risk section of Axe’s quarterly filing mentions both arrangements. The management discussion explicitly says the five-year contract replaced the three-year one, so we count one deployment. The [5 October revenue projection](https://www.sec.gov/Archives/edgar/data/1446159/000117184326006386/exh_991.htm) of USD 364.6 million exceeds the December contract figure by USD 12.0 million. The reviewed disclosures do not reconcile those figures or establish a discount. Ask for the current payment schedule and the treatment of earlier advances.

The [23 December expansion announcement](https://ir.duostechnologies.com/news-events/press-releases/detail/865/duos-technologies-signs-five-year-127-million-agreement) concerns an additional 10 MW. [Axe’s 28 December filing](https://www.sec.gov/Archives/edgar/data/1446159/000117184326008281/f8k_122826.htm) describes a USD 40 million obligation toward the deferred acquisition price. The expansion and acquisition payments are separate from the end user’s GPU service fees.

## What to put in the acceptance schedule

1. **Define the allocation.** Record the server model and count, GPUs per server, CPU, usable memory, power limits, network topology, location and substitution rights. Specify whether all nodes must be in one fabric.
2. **Identify the billing trigger.** Timestamp provisioning, end-user access, the first correct result, formal acceptance and the first charge. Agree who pays during a failed start or a retest.
3. **Test at the contracted scale.** Pin the image, driver and workload versions. Agree minimum useful throughput, maximum interruptions and a quality floor. For serving, specify request lengths, concurrency and tail-latency limits. For a long job, record the longest uninterrupted run across the required nodes.
4. **Assign the remedy.** Agree who supplies incident timestamps, which events are excluded and whether a missed window leads to replacement time, a credit or termination. Name the party responsible when a reseller sits between buyer and operator.

For an example of how to document test scope, see [NVIDIA’s Nebius B300 qualification record](https://docs.nvidia.com/aicr/integrator-guide/nebius-b-300-inference). Eight single-GPU workers ran Qwen3-8B on one node. The record explicitly leaves cross-node communication unqualified and calls for a new qualification after software changes. A buyer of multiple nodes should request an equivalent record covering the actual interconnect and deployment versions.

## Method and limits

This independent review followed two publicly disclosed B300 arrangements through 29 December 2026. It traced quantities, contract revisions, counterparties and service milestones across issuer announcements and regulatory filings. The cases were selected because they describe different parts of acceptance. They cannot establish market-wide practice.

The review used no private customer data and included no hardware tests. The disclosures do not support conclusions about delivered performance, savings or contractual compliance.

*ChatGPT/Codex assisted with source research, drafting and arithmetic checks. Cohort Lens is independent of the organizations discussed. Result not verified by MLCommons Association. Third-party materials and trademarks remain subject to their respective terms.*
