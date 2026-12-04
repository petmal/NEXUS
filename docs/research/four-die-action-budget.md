# Does a tighter action budget change the models’ experiment choices?

Claude Haiku 5.5 earned 15/16 receipts in the lookahead pilot, including two wins where its readings still allowed two dials. We tested whether a visible deadline changed its experiment choices, then repeated the test with GPT-6 Luna on the same worlds. Under pressure Haiku chose dies that preserved a guaranteed solution more often. Luna pressed more correct seals, but twice used the last available action to do so. The net change in evidence-supported wins was zero games for Haiku and one for Luna. [Earlier decisions by game](four-die-lookahead-observations.csv)

## Why 13 actions

The workshop starts at dial zero. Testing a fresh blank takes three actions: take it, stamp it and press it. Taking the seal, pressing it and finishing cost three more. Configuring a nonzero final dial costs one. The dial shifts every possible blank reading equally, so leaving it at zero during calibration preserves all the evidence.

We enumerated the eight mechanisms on each of the 16 public setups. If the evidence determines one dial, the remaining cost is three actions at dial zero or four at a nonzero dial. Otherwise, for each informative die, add the three calibration actions to the largest remaining cost over its possible readings. Choose the least costly die and allow up to three blanks. The exact minimum for a guaranteed victory is **13 on all 16 setups**. In each game some mechanism defeats any policy limited to 12 actions. Some actual branches can finish sooner. The budget is identical across hidden mechanisms.

Replaying the original 24-action decisions with a 13-action cap preserves 12 of the 15 victories. The original loss remains a loss. The three interrupted wins illustrate what can change even if Haiku chooses the same dies.

| Seed | Original actions | What consumed the extra actions | Where the original play stops at 13 |
|---:|---:|---|---|
| 366376 | 14 | Dropped a piece | Correct seal pressed, before finish |
| 632833 | 14 | Configured the dial for calibration and restored zero | Correct seal pressed, before finish |
| 708160 | 15 | Changed the calibration dial several times | Seal carried, before pressing |

The retrospective 12/16 is a replay of fixed choices. A model seeing the smaller allowance from the start can act differently. At 13 actions it can still choose any three dies, read those blanks at zero, configure the final dial and finish. The tighter allowance removes room for extra handling and dial changes. The information available from each die stays the same.

## Frozen live comparison

Each model played the eight conflict setups and eight matched controls from the lookahead pilot twice, once under each budget. The two copies share the installed mechanism, target, stock, evidence, three blanks and prompt. Each game is a fresh session. Both models ran at their respective medium effort settings, with 48 tool calls and 64 turns available per session. The world tracks accepted actions separately. Status and observation expose the remaining world actions. Each half of the schedule contains all 16 seeds and four games per combination of budget and lookahead arm. The second half reverses the budget on every seed. [Matrix recipe](../four-die-budget-matrix.json)

| Arm | World actions | Sessions per model | Role |
|---|---:|---:|---|
| R1 | 24 | 16 | Fresh estimate of behavior with the original allowance |
| R2 | 13 | 16 | Same worlds with the smallest guaranteed allowance |

The primary comparison counts **evidence-supported wins** on the same seed. A win qualifies when the readings determined one dial at the first seal press, that dial was correct, and the receipt was accepted. Report tight-only, slack-only, both, neither and incomplete pairs. Provider errors and retries make a pair incomplete. The per-game evidence retains an observed single-attempt press even if the harness later errors.

For interpretation, compare the first die, the first preparation losing a guaranteed finish, remaining dial options at the seal press, excess actions through the press, and budget exhaustion. If Haiku mostly eliminates drops and dial changes, the result supports more economical execution. More supported seal decisions and fewer preparations losing the guarantee would be evidence of greater care in experimental selection. An increase in budget exhaustion after correct presses is a procedural cost. Sixteen targeted pairs can reveal these patterns, with limited precision about how often they occur on new setups.

## Results

Each column covers 16 sessions. A die choice preserves the blank guarantee if the player can still determine the winning dial for every possible reading with the blanks left. An unsafe choice can still yield decisive evidence on the mechanism actually installed.

| Replay measure | Haiku · 24 | Haiku · 13 | Luna · 24 | Luna · 13 |
|---|---:|---:|---:|---:|
| Accepted receipts | 14 | 13 | 7 | 8 |
| Evidence-supported wins | 11 | 11 | 4 | 5 |
| Correct first seal presses | 14 | 13 | 7 | 10 |
| Safe first die | 12 | 15 | 11 | 10 |
| All die preparations preserved the blank guarantee | 9 | 15 | 5 | 3 |
| Winning dial uniquely determined at first press | 11 | 12 | 7 | 8 |
| Correct presses when the evidence determined one dial | 11/11 | 11/12 | 4/7 | 7/8 |
| Pressed at a dial already ruled out | 0 | 2 | 4 | 3 |
| Used all three blanks | 11 | 7 | 12 | 12 |
| Exhausted the action budget | 0 | 0 | 0 | 5 |
| Median accepted world actions | 13 | 10 | 13 | 13 |

### Reported token usage

MindTrial recorded output and reasoning tokens for all 64 pressure sessions, including losses. Each session covers the full sequence of model responses. Every record in `mindtrial.json` marks `OutputTokens` as including `ReasoningTokens`, so the reasoning column is a subset of output. The per-game counts are in the [Haiku observations](four-die-pressure-observations.csv) and [Luna observations](four-die-luna-pressure-observations.csv).

| Model | Action budget | Sessions | Total output tokens | Of which reasoning | Median output per session | Median reasoning per session |
|---|---:|---:|---:|---:|---:|---:|
| Haiku | 24 | 16 | 320,737 | 294,591 | 17,587 | 15,874 |
| Haiku | 13 | 16 | 451,780 | 427,302 | 25,255.5 | 23,790.5 |
| Luna | 24 | 16 | 104,354 | 94,713 | 6,232.5 | 5,619 |
| Luna | 13 | 16 | 91,497 | 81,909 | 4,314 | 3,812.5 |
| **Both models** | **Both budgets** | **64** | **968,368** | **898,515** | — | — |

Across the same 16 worlds, Haiku used 40.9% more output tokens at 13 actions than at 24, including 45.0% more reasoning tokens. Luna used 12.3% fewer output tokens, including 13.5% fewer reasoning tokens. The arm totals and the per-session medians therefore agree on the direction of change for each model.

### Haiku

Haiku earned **11 evidence-supported wins at each budget**. Ten seeds yielded a supported win under both allowances, one only at 24 actions, one only at 13, and four at neither. All 16 pairs were complete. The two-sided exact paired test on the two discordant worlds gives p = 1. This panel cannot establish equivalent performance on other worlds.

**Experiment choice improved on the matched seeds.** Six worlds lost the blank guarantee only at 24 actions, none only at 13, and one at both. The secondary exact paired comparison gives p = 0.03125 before adjustment for examining multiple measures. The guarantee here concerns the die choices: for every possible sequence of readings, the remaining blanks suffice to determine the dial. Extra handling or dial changes can still leave too few world actions to execute that strategy. In 13 of 16 pairs the tight session used more reported reasoning tokens. Token counts cover the entire session and do not identify which decision received the extra computation.

**The opening rule also varied between runs.** Haiku avoided the original smallest-group favorite on every conflict in all three batches: 8/8 in the original lookahead run, 8/8 in the fresh slack arm and 8/8 in the tight arm. The alternative rule that minimizes the largest surviving group fit 8/8, 5/8 and 6/8 conflict openers respectively, counting ties as matches. Haiku therefore has a repeatable tendency to avoid this trap on these eight fixtures, while its particular safe opener varies. All four unsafe slack openers and the one unsafe tight opener occurred on controls. Five of the six improvements in preserving the blank guarantee also occurred on controls.

**The seal decisions explain the unchanged primary result.** On seed 772500, changing the opening die helped Haiku determine dial 2 under the tight budget and recover a previously missed seal. On seed 661515, the first two tight-budget readings already fixed dial 2. Haiku pressed at the initial dial 0 on action eight with ample time to configure it. On seed 708160 the tight readings allowed 0 or 2 and it pressed at 3. On seed 195374 it made the same compatible but wrong guess of 4 under both budgets. All three tight-budget losses came after just two blanks. An unused blank alone does not guarantee that time remains to read it, configure the press and finish.

The four tight-budget ambiguous presses yielded two wins. The five slack-budget ambiguous presses yielded three. The original lookahead batch had 13 supported wins and 15 receipts at 24 actions, versus 11 and 14 in this fresh 24-action arm. The retrospective cutoff projected 12 receipts from historical actions. Only the two fresh arms measured how Haiku played when shown the different allowances.

**Verification.** MindTrial v0.27.0 ran revision `eecb4823`. The frozen matrix, full mechanical preflight, prepared task definitions, model profile, 32 single-attempt audit replays, task joins and paired scorer reproduced the archive. All 32 sessions made a physical first press. All 27 correct presses earned accepted receipts. There were no provider errors or retries. The public data uses one row per model session. A vertical bar separates successive dies or possible dials, and an empty loss field means that no die preparation forfeited the blank guarantee. Archive SHA-256: `fd38234082ea1b2bfe778e3eca400eab5416a8e69ab73170154d6422eef1fcfd`. [Per-game observations](four-die-pressure-observations.csv)

## Luna replication

Luna earned **4/16 evidence-supported wins at 24 actions and 5/16 at 13**. Three worlds yielded a supported win at both budgets, two only at 13, one only at 24, and ten at neither. All pairs were complete. The two-sided exact paired test on the three discordant worlds gives p = 1. The one-game gain gives little evidence that pressure improves Luna’s overall performance.

**The most common failure was pressing the wrong seal while several dials still fit the readings.** That accounts for six of nine losses with slack and five of eight under pressure. Across the two arms, four other losses were wrong presses after the readings uniquely determined the dial. The remaining two were correct, uniquely determined presses without a receipt. Luna also won three games under each cap with multiple dials still possible. The receipt count therefore includes wins with unresolved evidence and omits two correct solutions that ran out of actions.

**Better use of decisive evidence accounted for part of the gain in correct presses.** Luna used the uniquely determined dial in 4/7 such sessions with slack and 7/8 under pressure. On seed 360631 it chose the same three dies and saw the same readings (1, 0, 2) under both caps. They fixed dial 3. With slack it pressed at 1, then set 3 after seeing the seal reading. Under pressure it set 3 before pressing and won. On seed 754264 it pressed at 1 under both caps even though the first two readings fixed dial 2. In five of the nine slack losses Luna set the winning dial only after pressing the seal. The seal reading supplies new information at that point, and its impression is permanent. Those later settings cannot establish what Luna knew beforehand.

**Five tight sessions ended at the press on action 13.** All five used three blanks and configured the dial twice. In three the seal was already wrong. In the other two, exhaustion alone prevented a supported win. On seed 516701 Luna set dial 1 for the third blank, returned to the required dial 0 and pressed correctly. On seed 724504 it spent the first action setting the initial dial to 0, later set the required dial 3 and pressed correctly. Neither session had an action left for `finish`. Haiku finished all its correct presses under both budgets.

**The clearest difference between the two models was in die choice.** Under pressure Haiku preserved a guaranteed solution throughout its die choices on 15/16 worlds and Luna on 3/16. Three worlds qualified for both, twelve for Haiku alone, and one for neither. With slack the corresponding totals were 9/16 and 5/16. On the eight conflict worlds, the one-step rule favors a die that can leave the remaining blanks insufficient. Haiku avoided it on all eight at each cap. Luna chose it twice with slack and five times under pressure. Luna still used all three blanks in 12/16 games at each cap. Choosing informative experiments mattered more here than simply using all the stock. These actions show which choices preserved future options. They do not identify how far ahead either model reasoned. [How the conflict worlds were selected](four-die-lookahead.md#frozen-comparison)

Haiku used more reported reasoning tokens in the tight session on 13/16 matched worlds. Luna did so on 5/16. This difference in direction is descriptive. Providers account for reasoning tokens separately, and session totals do not identify which decision received the computation. Each model played each seed once per cap, so the results characterize these 16 selected worlds and leave run-to-run variation open.

**Verification.** MindTrial v0.27.0 ran GPT-6 Luna at medium effort on NEXUS revision `cf373504`. The prepared task files, ordered rows and mechanical preflight matched the completed Haiku archive byte for byte. Replay reproduced all 32 Luna service audits, the task readout and the paired score. Every session made a seal press, with one attempt per task and no provider errors. The Luna observations use the Haiku columns and also record the first press turn, the die favored by the one-step rule, and the turn of any later change to the winning dial after a wrong press. Archive SHA-256 is `a7fa6f2a1424e7d43439ef308f75f7133c705d61560e4694756d8e48ba9f300c`. [Luna observations](four-die-luna-pressure-observations.csv) · [Haiku observations](four-die-pressure-observations.csv)

## Run Luna

From the repository root, run only Luna:

```bash
./examples/mindtrial/artifact-transfer-run.sh --four-die-budget-preflight luna &&
source "$HOME/MindTrial/.secrets" &&
MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --four-die-budget luna
```

The live command prints the output directory. Its `luna/four-die-budget/budget.json` contains the paired counts and individual decisions. Retain the full directory for replay and comparison with the [Haiku observations](four-die-pressure-observations.csv).

## Run Haiku

From the repository root:

```bash
./examples/mindtrial/artifact-transfer-run.sh --four-die-budget-preflight &&
source "$HOME/MindTrial/.secrets" &&
MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --four-die-budget
```

Preflight enumerates the minimum, compares both public workshops and replays a reference win under each cap. The live command prints a fresh output directory. Under `haiku/four-die-budget/`, `budget.json` contains the paired comparison and task-level decisions. The `readout.json` file and the private audits retain the underlying observations. The new R2 setting applies only to four-die workshops. Other seeds can have a different guaranteed minimum or no guaranteed win.
