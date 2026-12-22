# Response Openings and Code Extraction Across Six Claude Opus Releases

[Read the paper](paper.pdf) · [Reflowable text](generated/paper.md) · [Figures and numerical values](generated/figures.md) · [OpenBench study](https://github.com/BrandeisPatrick/openbench/tree/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/shift) · [Controlled follow-up](https://github.com/BrandeisPatrick/openbench/tree/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/delivery)

**Working paper, December 2026.** The prespecified transition from Opus 4.8 to 5 scored 3.23 similarity units below its neighbors’ average. Openings changed most from 4.7 to 4.8. Under a 512-token cap, the share of coding replies with an extractable function dropped by 15.89 percentage points from 4.8 to 5. On different problems the drop was 3.125 points and failed the replication criterion.

Requiring an intact, parseable block increased the estimated gap by 31.51 points on the first set and 15.63 on the held-out set. These are secondary comparisons on identical replies. The experiments concern response format and code structure. They do not establish program correctness or reveal a private training method.

## Reading guide

| Pages | Evidence |
|---|---|
| 1–3 | Six releases, the matched tasks and the [preselected comparison](https://github.com/BrandeisPatrick/openbench/blob/6d4883b469c963e2faba8467cdf6ed081b20da55/experiments/shift/protocol.md) |
| 4–6 | Code extraction, the [48-problem follow-up](https://github.com/BrandeisPatrick/openbench/blob/20a969802550807d0e11307510b942d468d42aaa/experiments/delivery/protocol.md), and checks on interpretation |
| 7–8 | Sensitivity and specificity on open checkpoints, prior work and limitations |
| 9 | References |
| 10–12 | API settings, accounting, estimators and all open comparisons |
| 13–16 | Teacher scores, extraction rules, robustness checks and the full intervention table |

The [first study](https://github.com/BrandeisPatrick/openbench/tree/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/shift/results) used 7,488 API requests, including its pilot and thinking controls. The follow-up added 1,536. Earlier open-model outputs were reused. The [public data](https://github.com/BrandeisPatrick/openbench/tree/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/delivery/results) allow recalculation of all comparisons, with numerical indicators in place of raw replies. The [parser examples](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/delivery/examples.json) are synthetic. The text edition includes equations in words and numerical equivalents for the plots.

## Build

The PDF builds from the checked-in source and exhibits with Tectonic 0.17.0. From this directory, run

```sh
tectonic --keep-intermediates paper.tex
```

To regenerate the exhibits and text edition, use the clean OpenBench checkout at [45c1080e3](https://github.com/BrandeisPatrick/openbench/tree/45c1080e32a1ceb7c2baf38ad114c06494f942b3). We used Python 3.12, NumPy 2.3.5 and ReportLab 4.4.10.

```sh
python import_results.py ../../openbench
tectonic --keep-intermediates paper.tex
```

The importer checks the analyses offline and records the [revision and input hashes](generated/inputs.json). In the OpenBench repository, `uv run python -m experiments --check` verifies all the public numerical analyses. Neither command places an inference order.

## Earlier version

The [previous working paper](https://github.com/BrandeisPatrick/manuscripts/blob/26c0c97983e97b4f8aca3bec8fd10cfef1525bb4/openbench/paper.pdf) and [its buildable sources](https://github.com/BrandeisPatrick/manuscripts/tree/26c0c97983e97b4f8aca3bec8fd10cfef1525bb4/openbench) preserve the full open-model exploration, including the unsuccessful tests and the reanalysis of published grades. This revision concentrates on the matched release experiment and its controls.
