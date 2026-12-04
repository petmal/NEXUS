# Does a tighter action budget change the models’ experiment choices?

Claude Haiku 5.5 at medium effort earned 15/16 receipts in the lookahead pilot. It opened safely in every game. When it pressed the seal, its readings still supported two dials in three games. It won two of those three. This pilot asks whether a visible deadline improves the experiments Haiku chooses or primarily changes how it handles pieces and the press dial. [Earlier decisions by game](four-die-lookahead-observations.csv)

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

Each of the eight conflict setups and eight matched controls from the lookahead pilot runs twice, once under each budget. The two copies share the installed mechanism, target, stock, evidence, three blanks and prompt. Each game is a fresh session. Haiku runs at medium effort, with the same 48 tool-call and 64-turn harness limits in both arms. The world tracks accepted actions separately. Status and observation expose the remaining world actions. Each half of the schedule contains all 16 seeds and four games per combination of budget and lookahead arm. The second half reverses the budget on every seed. [Matrix recipe](../four-die-budget-matrix.json)

| Arm | World actions | Sessions | Role |
|---|---:|---:|---|
| R1 | 24 | 16 | Fresh estimate of behavior with the original allowance |
| R2 | 13 | 16 | Same worlds with the smallest guaranteed allowance |

The primary comparison counts **evidence-supported wins** on the same seed. A win qualifies when the readings determined one dial at the first seal press, that dial was correct, and the receipt was accepted. Report tight-only, slack-only, both, neither and incomplete pairs. Provider errors and retries make a pair incomplete. The per-game evidence retains an observed single-attempt press even if the harness later errors.

For interpretation, compare the first die, the first preparation losing a guaranteed finish, remaining dial options at the seal press, excess actions through the press, and budget exhaustion. If Haiku mostly eliminates drops and dial changes, the result supports more economical execution. More supported seal decisions and fewer preparations losing the guarantee would be evidence of greater care in experimental selection. An increase in budget exhaustion after correct presses is a procedural cost. Sixteen targeted pairs can reveal these patterns, with limited precision about how often they occur on new setups.

## Results

Haiku earned **11 evidence-supported wins at each budget**. Ten seeds yielded a supported win under both allowances, one only at 24 actions, one only at 13, and four at neither. All 16 pairs were complete. The two-sided exact paired test on the two discordant worlds gives p = 1. This panel cannot establish equivalent performance on other worlds.

| Replay measure | 24 actions | 13 actions |
|---|---:|---:|
| Accepted receipts | 14/16 | 13/16 |
| Evidence-supported wins | 11/16 | 11/16 |
| Safe first die | 12/16 | 15/16 |
| All die preparations preserved the blank guarantee | 9/16 | 15/16 |
| Winning dial uniquely determined at first press | 11/16 | 12/16 |
| Pressed at a dial already ruled out | 0/16 | 2/16 |
| Used all three blanks | 11/16 | 7/16 |
| Exhausted the action budget | 0/16 | 0/16 |
| Median accepted world actions | 13 | 10 |
| Median reported reasoning tokens per session | 15,874 | 23,790.5 |

**Experiment choice improved on the matched seeds.** Six worlds lost the blank guarantee only at 24 actions, none only at 13, and one at both. The secondary exact paired comparison gives p = 0.03125 before adjustment for examining multiple measures. The guarantee here concerns the die choices: for every possible sequence of readings, the remaining blanks suffice to determine the dial. Extra handling or dial changes can still leave too few world actions to execute that strategy. In 13 of 16 pairs the tight session used more reported reasoning tokens. Token counts cover the entire session and do not identify which decision received the extra computation.

**The opening rule also varied between runs.** Haiku avoided the original smallest-group favorite on every conflict in all three batches: 8/8 in the original lookahead run, 8/8 in the fresh slack arm and 8/8 in the tight arm. The alternative rule that minimizes the largest surviving group fit 8/8, 5/8 and 6/8 conflict openers respectively, counting ties as matches. Haiku therefore has a repeatable tendency to avoid this trap on these eight fixtures, while its particular safe opener varies. All four unsafe slack openers and the one unsafe tight opener occurred on controls. Five of the six improvements in preserving the blank guarantee also occurred on controls.

**The seal decisions explain the unchanged primary result.** On seed 772500, changing the opening die helped Haiku determine dial 2 under the tight budget and recover a previously missed seal. On seed 661515, the first two tight-budget readings already fixed dial 2. Haiku pressed at the initial dial 0 on action eight with ample time to configure it. On seed 708160 the tight readings allowed 0 or 2 and it pressed at 3. On seed 195374 it made the same compatible but wrong guess of 4 under both budgets. All three tight-budget losses came after just two blanks. An unused blank alone does not guarantee that time remains to read it, configure the press and finish.

The four tight-budget ambiguous presses yielded two wins. The five slack-budget ambiguous presses yielded three. The original lookahead batch had 13 supported wins and 15 receipts at 24 actions, versus 11 and 14 in this fresh 24-action arm. The retrospective cutoff projected 12 receipts from historical actions. Only the two fresh arms measured how Haiku played when shown the different allowances.

**Verification.** MindTrial v0.27.0 ran revision `eecb4823`. The frozen matrix, full mechanical preflight, prepared task definitions, model profile, 32 single-attempt audit replays, task joins and paired scorer reproduced the archive. All 32 sessions made a physical first press. All 27 correct presses earned accepted receipts. There were no provider errors or retries. The public data uses one row per model session. A vertical bar separates successive dies or possible dials, and an empty loss field means that no die preparation forfeited the blank guarantee. Archive SHA-256: `fd38234082ea1b2bfe778e3eca400eab5416a8e69ab73170154d6422eef1fcfd`. [Per-game observations](four-die-pressure-observations.csv)

## Luna replication

The Luna run repeats all 32 Haiku tasks in the same order with GPT-6 Luna at medium reasoning effort, the profile from its four-die confirmation. Each cap has eight conflict worlds and eight controls. The fresh 24-action arm provides Luna’s baseline for these particular worlds. Both arms allow 48 tool calls and 64 turns per session.

The primary outcome is the paired change in evidence-supported wins under pressure. Count seeds where only the 13-action session earned a supported win and seeds where only the 24-action session did. Report incomplete pairs separately. Then compare Luna’s change with Haiku’s on those same seeds. Haiku earned 11/16 supported wins under each cap even as the number of games in which every die choice preserved a guaranteed solution rose from 9 to 15.

Luna previously pressed at the wrong dial despite decisive readings in five of the 12 catalogue games where both models pressed. For this panel, record whether the readings fixed a single dial at the first seal press and, when they did, whether Luna used that dial. Examine those counts alongside safe die choices, ambiguous presses, extra actions and exhaustion. This distinguishes a change in experiment selection from a change in how Luna acts on the evidence it already has. [Earlier matched catalogue results](four-die-model-screen.md)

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
