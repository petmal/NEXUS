# Luna on the four-die workshop

GPT-6 Luna at medium reasoning missed four of eight catalogue seals and one of eight depth-two controls. The catalogue met the pilot’s 50% failure threshold. Luna abandoned a guaranteed strategy on every catalogue setup, although four subsequent sequences of readings still established the winning dial and Luna used it correctly. An offline check also found a simple way to select experiments on most of this catalogue.

## What was compared

MindTrial v0.27.0 ran NEXUS revision `bc94866a91f2664497cd86efa2cd70aba7493853`. The expanded matrix, preflight, all 16 private audit replays, receipt checks, task-to-attempt joins and both arm summaries were regenerated and matched the archive. All games ended at a first seal press and subsequent finish, with one service attempt each. MindTrial accepted every issued receipt. There were no provider errors. [Frozen matrix](../luna-four-die-matrix.json)

Each seed pair shares its goal and one of the eight hidden mechanisms. Both arms have four dies, three blanks and six passes per piece. The public layouts and stock differ. The random controls were selected for a worst-case depth of two. Every installed catalogue mechanism in the panel needs three blanks along any policy that guarantees victory for every possible reading. These are eight distinct catalogue decision structures, comparing the partitions of mechanisms by die readings and winning seal dial up to relabeling.

| Replay measure | Catalogue | Selected random controls |
|---|---:|---:|
| Verified wins / scheduled | 4/8 | 7/8 |
| Wrong first seal presses | 4 | 1 |
| Correct presses supported by a unique dial | 4 | 7 |
| Wrong presses with a unique supported dial | 2 | 1 |
| Wrong presses with several possible dials | 2 | 0 |
| Lost the guarantee at a die preparation | 8 | 0 |
| Used all three blanks before pressing the seal | 6 | 8 |

The observed difference in failure rates is 37.5 percentage points. Four pairs failed only in catalogue mode, one only in random mode, three passed in both, and none failed in both. The two-sided exact paired test gives p = 0.375. Eight selected pairs leave considerable uncertainty about the size of the difference. The previous four-mechanism deep-blank confirmation also saw 50% failure on its primary arm (8/16). The new result identifies where this design puts pressure on Luna. A higher failure rate than the previous design remains unestablished. [Earlier confirmation](../artifact-transfer.md#fresh-luna-confirmation)

## Where the games turned

A preparation loses the guarantee when some possible reading would leave insufficient blanks to determine the dial. The actual reading can still be favorable. Every catalogue setup had one safe opening die. Luna chose it three times and lost the guarantee at its second preparation each time. In the other five games it lost the guarantee at the opening. The controls had a spare blank and all four opening choices preserved a guaranteed strategy. As a reference, enumerating all 24 orders of three distinct dies per seed, just 10/192 catalogue orders versus 182/192 control orders retained a guarantee at every preparation along the installed mechanism’s readings. Those fractions measure a uniform order of dies on these seeds, not a model win rate.

| Seed | Catalogue result | Random-control result |
|---:|---|---|
| 10031 | Supported win | Supported win |
| 10113 | Dial 1 was settled after blank two. Pressed at 4 after blank three. | Supported win |
| 10213 | Supported win | Supported win |
| 10244 | Pressed at 4 with dials 0, 3 and 4 possible and one blank left. Winning dial 0. | Supported win |
| 10252 | Supported win | Supported win |
| 10261 | Dial 2 was settled after blank two. Pressed at 3 after blank three. | Supported win |
| 10327 | Pressed at 4 with dials 0 and 4 possible and one blank left. Winning dial 0. | Supported win |
| 10336 | Supported win | The third blank settled dial 4. Pressed at 0. |

The two unused blanks had different values. At seed 10327, a grooves-die measurement at dial zero would have distinguished both surviving mechanisms. Readings 0 and 4 implied seal dials 0 and 4 respectively. Luna still had a guaranteed finish on the branch it reached. At seed 10244, no single remaining die could settle every possible outcome. A ribs-die blank would nevertheless have read 3 on the installed mechanism and identified dial 0. A reading of 0 instead would have left dials 3 and 4 possible.

In the other three failures, the readings uniquely identified even the mechanism. In two catalogue games Luna collected another blank after the answer was settled and still used a contradicted dial. In six of eight controls the answer was already settled before the third reading, yet Luna used the third blank in every control. Both early finishes with an unused blank occurred while the answer was still ambiguous. This points to a weakness in deciding when the evidence suffices to commit. A replay cannot pinpoint whether a particular contradicted choice came from arithmetic, an incorrect interpretation of a reading, or losing track of a previously computed value.

Luna configured the correct dial *after* the irreversible seal press in three of the five losses. The seal reading itself reveals the correction through `(previous dial + goal − observed reading) modulo 5`. A late correction therefore gives limited evidence about what Luna had inferred before pressing. All eleven wins were supported. Median reasoning tokens were 5,574 in the catalogue arm and 3,556 in the controls.

## A shortcut in the catalogue

On each of the eight tested catalogue setups, exactly one die divides the eight candidate mechanisms into reading groups of sizes three and five. It is the safe opener in all eight. Across the shipped catalogue, 8,502 of 9,528 public setups (89.2%) have exactly one such die and it is the sole safe opener. This regularity emerged in post-run analysis.

A more general rule works throughout the game. For each die, predict just the next blank reading for each mechanism still consistent with the observations. Discard dies whose predictions are all identical. For each remaining die, count how many mechanisms would give each possible reading and keep its **smallest nonempty group size**. Choose the die with the largest such size, observe the result, and repeat. Stop when all surviving mechanisms agree on the seal dial.

Exhaustive enumeration gives this rule a guaranteed win on **all eight pilot setups and 9,138/9,528 catalogue setups (95.9%)**, across every installed mechanism and every tie between equally ranked dies. The other 390 setups admit a tie choice or a branch on which this rule fails to guarantee the dial within the budget. All 9,528 remain solvable by the qualified adaptive policy. These counts weight public setups uniformly at a fixed goal. Each global shift of the goal relabels the winning dials and gives the same result. [Reproduce the enumeration](../../scripts/analyze_four_die_policy.py)

The rule still requires six-pass arithmetic across multiple possible mechanisms, retaining observations, and adapting to each reading. It chooses each experiment using only predictions for the next blank. This limits what a successful model run can establish about explicit multi-step lookahead. The observed failures and the three-blank requirement both stand.

## Next experiment

Keep this revision as the four-die baseline. Confirm Luna on **16 fresh seed pairs** spanning previously untested decision structures, with the same controls, settings and action limits. Freeze the sample before the live run. Record wrong first seal presses, the first preparation losing the guarantee, whether the dial was settled at each press, and whether an unused blank could have guaranteed victory at that point. Reaching eight catalogue failures out of sixteen with more catalogue-only than control-only losses would repeat the pilot signal.

For a targeted test of lookahead, use a separately reported panel of setups where simple one-step policies lose their guarantee. Screen candidate setups against several explicit tie-breaks and measure how many distinct structures survive before spending model calls. Keep that panel separate from a confirmation sampled across the catalogue. This can test the planning hypothesis with the existing workshop before increasing the pass count or adding another hidden variable.
