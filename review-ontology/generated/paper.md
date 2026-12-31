# Can supplier records support a fair test of graph retrieval?

**Review Ontology · Working draft · 31 December 2026 · Engineering feasibility only**

[PDF](../paper.pdf) · [Figure values](figures.md) · [Reading guide](../README.md)

**Abstract.** Can a procurement team test a knowledge graph fairly against search and SQL? We checked the record types and supplier identifiers available for 260 planned question slots. When linked records had to come from different source types, 159 slots drew on just 157 suppliers under a cautious screening rule. Allowing two firms to appear twice in the hidden test closed that gap in one arrangement. It needed every eligible firm in those groups. No benchmark question has been written or validated. No system has been scored.

## Why a supplier can count twice
A buyer may need to connect a contract to payments filed under another spelling of a supplier's name. A graph could help if it joins the right records. A benchmark can make that job artificially easy if a firm used for tuning appears again in the hidden test.

The 60 practice questions and 200 hidden questions must involve different suppliers. Their record collections overlap. A supplier may appear in up to two hidden questions. We first tried a stricter test. Could every planned question have its own supplier? We call its stored company identifier the anchor for that slot. A real question may involve several suppliers or none.

## Figure 1. Slots and distinct suppliers

| Question type | Practice | Hidden | Total |
|---|---:|---:|---:|
| Field | 8 | 25 | 33 |
| Notice | 10 | 30 | 40 |
| Two records | 16 | 65 | 81 |
| Three or four records | 8 | 30 | 38 |
| Collection | 8 | 20 | 28 |
| Missing fact | 10 | 30 | 40 |

The notice and two linked categories need 159 slots. Their union has 157 eligible suppliers under the cautious source screen. The other categories need 101 slots. Eligibility overlaps, so individual category counts do not sum to the union.

## Where the shortage appeared
Each category looked large enough on its own. The cautious screen found 121 firms with a notice in the main collection, well above the 30 hidden notice slots. Many of those firms were also needed for questions linking records.

We found 57 candidates for double use. Each had a notice and two further records. Those two came from different source types, and at least one was a contract or notice. One arrangement used two of those firms twice each, once for notice text and once for a two-source link, both in the hidden test.

That filled all 260 slots with 258 distinct anchors. All 95 hidden linked slots had different anchors. No anchor crossed between practice and the hidden test. In the 159 constrained slots, 155 firms appeared once and two appeared twice. Losing one firm would break this arrangement. Other arrangements might work.

**For buyers.** Verify the supporting facts before paying for a graph trial. A count for each category alone missed the competition for the same suppliers. The eventual purchasing decision depends on correct answers, repeatability and the costs of setup, updates and use.

## How we checked the records
Eight public sources provided 2,717 short records about Trafford Council suppliers. We used a subset of 1,242 for practice eligibility and all 2,717 for hidden eligibility. We set aside another 190 for an update test. Across all 2,907 records, a privacy check masked 20 occurrences in nine records and retained all rows. An independent replay confirmed that dates, amounts and stored supplier links stayed unchanged. The records remain pseudonymized.

We counted a company number once per eligible category and question set. A broad screen accepted stored links, including awards with several winners. A cautious screen required a single fully linked supplier per record and excluded doubtful or name-derived links, indexed near copies and records edited in this review.

We required a structured source for a field, a notice for prose, two rows for a collection and any supplier record for a missing-fact request. Links required a contract or notice and at least two records for a short link or three for a longer one. We repeated the check requiring distinct source types. Three records alone cannot establish a four-record proof.

## Table 1. Distinct suppliers, single use

| Screen | Linked records must differ by | Maximum filled | Gap |
|---|---|---:|---:|
| Broad | Record ID | 260 | 0 |
| Broad | Source type | 260 | 0 |
| Cautious | Record ID | 260 | 0 |
| Cautious | Source type | 258 | 2 |

Each supplier could be used once in this table. Only the last row fell short. The later check with two paired uses was separate.

One program matched suppliers to slots. Another checked all 4,096 subsets of the 12 groups formed by six categories and two question sets. In each subset it compared demand with the number of distinct eligible suppliers. The largest shortfall agreed with the matching. We then combined two hidden notice slots and two hidden short links into two pairs. This gave 13 groups and 8,192 subsets. Both methods agreed again. We expanded the pairs and verified the original quotas.

## What remains unknown
These counts cover one council. The cautious screen could exclude difficult cases and is only a diagnostic. Masking affected six of 298 records with a named but unlinked supplier and three of 2,275 fully linked records. We still need independent checks of every supplier role, each fact and any alternative evidence. Following work on shortcuts [[1]](https://aclanthology.org/2022.tacl-1.31/), we plan to test whether removing a required record leaves a question answerable.

Earlier comparisons used synthetic company files [[2]](https://arxiv.org/abs/2607.26497v3) and product pages [[3]](https://aclanthology.org/2026.findings-emnlp.1319/). Our planned test compares GraphRAG, HippoRAG 2, LinearRAG, Wikontic and Lightfoot with the stronger practice search option and separately with SQL. Both search controls retrieve records for a single answer. One uses keywords. The other combines keyword and semantic search, then reranks the results. Our own design is untested.

**Study status.** Claude Haiku 5.5 screened seven public abstracts. Local programs computed the counts. No framework or answer model ran on these records. Checkpoint 2 remains open. The next step is planning private evidence checks. See [methods and results at revision cf730b9](https://github.com/BrandeisPatrick/review-ontology/blob/cf730b9aa740f1d9536eb4791d28d98c352c22a6/checkpoints/02-source-capacity.md).

## References

1. Harsh Trivedi et al. (2022). [MuSiQue: Multihop Questions via Single-hop Question Composition](https://aclanthology.org/2022.tacl-1.31/).
2. Pengyu Wang et al. (2026). [BM25 Wins at Scale: A Scaling Study of Retrieval-Augmented Generation Paradigms](https://arxiv.org/abs/2607.26497v3).
3. Mateusz Czyżnikiewicz et al. (2026). [Query Symbolically or Retrieve Semantically? A Dataset and Method for Semi-Structured Question Answering](https://aclanthology.org/2026.findings-emnlp.1319/).
