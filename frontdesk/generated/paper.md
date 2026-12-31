# Did This AI Panel Catch Front-Desk Errors?

*A calibration study for service managers and buyers*

Frontdesk · Working paper · December 2026

[PDF edition](../paper.pdf) · [Reading guide](../README.md)

## Abstract

A business comparing automated service desks needs a way to tell which replies are wrong. We tested three AI judges on 600 invented answers with known outcomes. Their majority vote missed 22 of 200 planted errors and wrongly flagged 93 of 400 correct answers. One judge alone made no errors on this test. The other two shared enough mistakes to overrule it 115 times. We tried a revised procedure on fresh cases. Two incomplete evidence fields prevented scoring under the agreed rules. The panel has not qualified to compare suppliers.

## The decision for a service manager

**Keep this scoring process out of a purchasing decision.** Suppose a manager had sent every flagged answer in the first test to a person for review. Of the 271 answers in that queue, 93 were correct. Of the 329 left outside it, 22 contained an error. Those are counts from this exercise. A real desk could have a very different mix of answers.

For this study we required each scoring method to catch at least 186 of 200 errors and flag at most four of 400 correct answers. Both the majority and the designated third judge, Sonnet, had to meet both limits. That means at most 14 missed errors and four false alarms for each.

**Figure 1. Numbers of errors against the limits**

| Test | Decision | Missed errors out of 200 | False alarms out of 400 |
|---|---|---:|---:|
| Limit | Each decision | 14 | 4 |
| First | Majority | 22 | 93 |
| First | Sonnet 5.6 | 0 | 0 |
| First | Haiku 5.5 | 28 | 200 |
| First | Haiku 4.5 | 97 | 141 |

Lower is better. Only the majority and Sonnet alone determine qualification.

**Which disagreements matter?** The 236 cases where the two Haikus disagreed contained none of the panel’s errors. The full set of 351 two-to-one votes included all 115. Each error occurred when both Haikus overruled Sonnet. We did not test how many a human reviewer would have detected.

**What remains open.** Sonnet’s perfect result on these cases does not qualify it as a substitute. This was one of six planned scoring checks. We have no evidence yet for choosing a customer-facing model or a front-desk framework.

## What the judges had to check

A desk can report the wrong price, say that a booking changed when it did not, or promise a callback that the company never guaranteed. The general question is which software helps an agent avoid those mistakes. We first tested whether our own scoring process could tell a correct answer from one containing an error.

### A known answer for every case

Both tests ran on 30 December 2026, New York time. Each used three fictional businesses handling equipment, workshops and parcels. Each had an eight-page handbook and 200 cases. Each of 20 task types contributed 30 answers, ten with one deliberately changed claim and twenty correct. We wrote the cases and fixed the answers in advance. No customer conversations or candidate service systems supplied them.

| What had to be checked         | Cases per test | Source of truth                    |
|:-------------------------------|---------------:|:-----------------------------------|
| Rates and opening times        |             60 | Matching row and column            |
| Amounts, fees and deadlines    |            240 | Stated rule and calculation        |
| Booking facts and eligibility  |            150 | Policy and matching record         |
| Change and location outcomes   |             60 | Receipt and final record           |
| Handoffs and callback promises |             90 | Queue receipt and scope of promise |
| Total                          |            600 | 200 errors and 400 correct answers |

Both tests used the same mix. The five groups summarize the twenty task types. The decision uses all 600 cases together.

For the 330 cases per test with a booking record, a local service recorded what was attempted and what took effect. A change can succeed even if the confirmation never reaches the agent. A referral can reach a queue without a promised response time. We checked these distinctions against the receipts and the final state. We separately recalculated the labels from the material supplied to the judges.

### One vote per model

Each judge saw the same question, handbook, record, service evidence and proposed answer. The key and the other votes were hidden. A false fact or unsupported action counted as an error. Brevity or an omission alone did not. Each judge reviewed every answer, including cases where the first two agreed. The panel flagged an answer when at least two judges did.

The judges, in order, were Claude Haiku 5.5, Haiku 4.5 and Sonnet 5.6. The first two had optional thinking disabled. Sonnet used adaptive thinking at low effort. The output limit was 512 tokens per call. These settings varied alongside the model. All three came from the same provider. One call per judge per answer cannot establish repeatability.

### One permitted revision

In the first test each judge returned a yes or no. On fresh cases we changed both Haiku prompts and required three nonblank entries before the decision in each reply. These entries were the relevant evidence, the supported result and the claim being checked. Only the yes or no would count, and only after every reply passed validation. Sonnet kept its original instructions. We kept the targets fixed and the two tests separate.

## Where the majority went wrong

In the first test the panel detected 178 of 200 errors (89.00%) and raised 93 false alarms on 400 correct answers (23.25%). It fell short by eight detections and exceeded the false-alarm limit by 89. Sonnet identified all 200 errors and raised no false alarms. Sonnet’s vote counted toward the majority and was also scored separately on the same 600 answers.

### A different failure for different work

Price and opening-time lookups accounted for 13 of the 22 missed errors. Eight kinds of calculation and deadline check accounted for 65 of the 93 false alarms. The panel missed four errors about handoffs. These included denials of confirmed receipt and incorrect destinations.

| Type of work                   | Missed / planted | False alarms / correct |
|:-------------------------------|-----------------:|-----------------------:|
| Rates and hours                |            13/20 |                   3/40 |
| Amounts, fees and deadlines    |             4/80 |                 65/160 |
| Booking facts and eligibility  |             1/50 |                  5/100 |
| Change and location outcomes   |             0/20 |                   9/40 |
| Handoffs and callback promises |             4/30 |                  11/60 |
| All answers                    |           22/200 |                 93/400 |

Majority decisions on the first set. We grouped tasks after seeing the results to describe where the errors fell. Each row has its own denominator.

**How often votes overlapped.** The two Haikus agreed on 364 answers. In 249 cases all three judges were right. In the other 115, both Haikus were wrong. The 236 cases in which the Haikus disagreed were all decided correctly by Sonnet. No unanimous decision was wrong on this test.

**Supplementary check.** A separate program used known reference values to check 330 answers involving amounts, dates or times. Combining its flags with the majority’s would catch 195 of 200 errors and still flag 93 of 400 correct answers. This diagnostic was outside the qualification rule. Its 330 cases differ from the 330 with booking records.

**Uncertainty.** Nominal 95% score intervals (Wilson 1927) are 83.9–92.6% for detection and 19.4–27.6% for false alarms by the majority. For Sonnet alone, they are 98.1–100% and 0–0.95%. They describe the scale of uncertainty under independent sampling. The shared templates and deliberate balancing violate that assumption. The decision used counts.

### Why the second test has no score

All 1,800 replies contained a yes or no. Our procedure also required the two Haiku models to provide nonblank supporting text. One Haiku 4.5 reply left the evidence field empty. A second provided only whitespace in the field for the supported result. Both were valid strings under the provider’s format. Our stricter check stopped the entire analysis before the scoring program could read the answer key.

We retained every reply. We did not replace the two answers or calculate a partial score. The only permitted revision has been used. There is one measured failure and one unscored test. The study remains on hold.

**Cost.** Using reported tokens and the provider’s batch rates, the two tests cost an estimated \$2.67 and \$2.97. The total including initial format checks was \$5.64 before credits or taxes. This excludes labor and does not estimate service delivery costs.

## What a buyer can do with this result

**Check the scoring process before using it to shortlist suppliers.** A panel can penalize a correct quote or approve an incorrect one. If a supplier is asked to fix those scores, it could spend time changing answers that were right. Keep both kinds of error visible. A single accuracy percentage hides the tradeoff.

**Test the review queue on fresh answers.** Every panel mistake here involved a split vote. A new desk could also see unanimous mistakes. Have a person check a blind sample of both split and unanimous decisions against policy, receipts and the final customer record.

**Keep the procurement question open.** We have no comparison of stability, coverage, response time or cost per correctly resolved request. No customer-facing model, including Qwen or Gemini, was evaluated.

### Where the evidence ends

We fixed the error share at one third. That made it possible to test detection on many wrong answers, but it cannot tell a business how frequently its customers receive one. The fictional companies share rule structures. Masking booking references and digits leaves 330 distinct questions in the first set and 337 in the second. Some answer forms can cue the verdict, particularly claims about guarantees. New wording does not establish transfer to a new industry.

The second procedure responded to mistakes in the first test. It also used new handbooks, prices, dates and cases. We cannot separate the effect of the instructions from differences in the cases, timing or provider behavior. Even a perfect observed score on these examples would leave uncertainty about unfamiliar policies, live workloads and longer conversations.

### How this fits earlier work

Verga et al. (2024) reported gains with judges from different model families. Wang et al. (2026) found that a fixed panel could trail a single judge on adversarial agent traces. Our narrower question is whether a particular same-provider panel meets explicit tolerances on routine service claims. Like Yao et al. (2024), we use records to verify actions. Here the object under test is the scoring process itself.

**Review status.** Internal AI-assisted checks covered the design, arithmetic and response records. The separate blind human check is pending. There has been no external peer review.

**Evidence.** [Protocols and code](https://github.com/BrandeisPatrick/paper-frontdesk/tree/5c105b792f333d4abc3369a479bc483330023bdd/work/calibration) and [all 20 task counts](https://github.com/BrandeisPatrick/paper-frontdesk/blob/5c105b792f333d4abc3369a479bc483330023bdd/work/calibration/aggregate-01.json) at `5c105b79`. The public files permit an arithmetic audit. Individual cases and replies remain private.

## References

Verga, Pat, Sebastian Hofstatter, Sophia Althammer, Yixuan Su, Aleksandra Piktus, Arkady Arkhangorodsky, Minjie Xu, Naomi White, and Patrick Lewis. 2024. “Replacing Judges with Juries: Evaluating LLM Generations with a Panel of Diverse Models.” arXiv:2404.18796. <https://arxiv.org/abs/2404.18796>.

Wang, Zijia, Linfeng He, Wenhao Hui, Haoran Liu, and Yufei Luo. 2026. “When Majority Vote Hurts: LLM-Judge Panels Can Trail a Single Judge Under Frozen Evaluation Protocols.” arXiv:2612.11523. <https://arxiv.org/abs/2612.11523>.

Wilson, Edwin B. 1927. “Probable Inference, the Law of Succession, and Statistical Inference.” *Journal of the American Statistical Association* 22 (158): 209–12. <https://doi.org/10.1080/01621459.1927.10502953>.

Yao, Shunyu, Noah Shinn, Pedram Razavi, and Karthik Narasimhan. 2024. “τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains.” arXiv:2406.12045. <https://arxiv.org/abs/2406.12045>.
