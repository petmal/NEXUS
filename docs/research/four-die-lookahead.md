# When the one-step rule prefers the wrong first die

The [four-die screen](four-die-model-screen.md) measured how models used three calibration blanks. Opus won all 32 games. On the 16 catalogue games, all 47 of its die choices agreed with a simple rule. For each die, group the eight initially possible mechanisms by the reading they would produce. Among informative dies, prefer the one whose smallest nonempty group is largest. Apply the same rule to the surviving mechanisms after each reading. The rule guarantees a winning dial on every catalogue setup in the screen. This pilot measures what a model does when its unique first choice would sacrifice that guarantee. [Earlier full-catalogue analysis](four-die-luna-pilot.md#a-shortcut-in-the-catalogue)

## Frozen comparison

The matrix contains eight matched pairs of fresh random-mode workshops. Haiku 5.5 runs at medium effort and Opus 5.5 at xhigh, matching their screen settings. Both play all 16 games in separate sessions, for 32 new sessions. Task IDs are opaque. The two members of a pair are interleaved with other games and their order is counterbalanced. The player gets the existing four dies, three blanks, six-pass press and workshop manual in every session. [Seeds and profiles](../four-die-lookahead-matrix.json)

| Mechanical property | Conflict | Control |
|---|---:|---:|
| Games | 8 | 8 |
| Guaranteed solution with adaptive use of three blanks | 8 | 8 |
| Guaranteed solution with two blanks or a fixed panel of three dies | 0 | 0 |
| First dies preserving a guarantee, out of four | 3 in each game | 3 in each game |
| Unique favorite of the one-step rule is safe | 0 | 8 |
| Mechanisms covered after that favorite with optimal follow-up | 7/8 in each game | 8/8 in each game |

Each pair shares the installed mechanism, target, and group sizes produced by the favorite die. All eight mechanisms occur once per arm. Each die name is the favorite twice per arm. Each goal and winning dial occurs once or twice per arm. The 16 games have distinct decision structures after allowing renaming of mechanisms, dies, readings and winning dials.

On every conflict fixture, the installed mechanism gives a first reading on the favorite die for which no remaining policy guarantees victory. The player can still win on the actual trajectory. The 7/8 value is the best success rate averaged over eight equally likely mechanisms after fixing the opener. Choosing uniformly among the four dies preserves a guarantee on 3/4 of games in either arm. These are policy baselines, not measured model failure rates.

## What the pilot measures

The primary endpoint is **which die first stamped a blank**. In `lookahead.json`, `paired_preferred.control_only` means the model chose the favorite in the control and avoided it in the conflict game of the same pair. Compare this count with `conflict_only`, and report `both`, `neither` and `incomplete` alongside them. Only a single replay-verified attempt with an observed preparation in both games enters that comparison. An error after a recorded preparation retains evidence about that choice. A missing opener or retried task leaves the pair incomplete.

Report safe openers, decisive correct presses, all observed single-attempt first presses, physical accuracy and accepted receipts separately. An opener can lose a guarantee even when the final receipt is valid. A guaranteed planner may also choose a safe, nonpreferred die in a control. Eight pairs give a diagnostic comparison. Preferring the die selectively is evidence of sensitivity to the setup; a receipt alone cannot establish how many moves a model considered.

Two other simple rules, maximizing the entropy of the next reading or minimizing the largest group, pick safe openers on **all eight conflicts**. Neither picks the tested rule's favorite in any of the 16 games. The preflight records their top choices and the dies that maximize immediate dial accuracy, including ties. The readout reports which rules agreed with each actual opener. Use these alternatives when interpreting a model that avoids the favorite in both arms.

## First run

MindTrial v0.27.0 ran the frozen matrix at NEXUS revision `701b6738`. Replay reproduced the opener, seal decision and receipt outcome for every played game. Four Opus sessions stopped at an Anthropic credit error before any player action. The denominators below count games with an observed first die.

| Model and arm | First dies preserving a guaranteed win | Used the smallest-group favorite | Correct seals | Correct seals with only one dial still possible |
|---|---:|---:|---:|---:|
| Haiku, conflict | 8/8 | 0/8 | 8/8 | 8/8 |
| Haiku, control | 8/8 | 4/8 | 7/8 | 5/8 |
| Opus, conflict | 6/6 | 0/6 | 6/6 | 6/6 |
| Opus, control | 6/6 | 1/6 | 6/6 | 6/6 |

Haiku chose the favorite only on the control in four pairs and in neither game in four pairs. Opus chose it only on the control in one pair and in neither game in three pairs. Four Opus pairs await a second observation. Neither model chose the favorite in a conflict. All 14 observed conflict openers also minimized the largest group of mechanisms that could survive the next reading. That one-step rule can explain every observed conflict opener, so the data leave the depth of the models' planning open.

Haiku's one loss illustrates where the three-blank budget mattered. In pair 8's control (seed 916269), its first blank left dials 0, 2 and 3 possible. Choosing the grooves die for the second blank gave up the guarantee and its reading left all three dials possible. The third reading narrowed the choice to 0 or 3. Haiku pressed at 3 and needed 0. On two other controls it won with multiple dials still possible. Opus had enough evidence to determine the dial on all 12 games it completed.

## Run

From the feature-branch checkout:

```bash
./examples/mindtrial/artifact-transfer-run.sh --four-die-lookahead-preflight && \
source "$HOME/MindTrial/.secrets" && \
MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --four-die-lookahead
```

Append `haiku` or `opus` to select a single model. The launcher writes the matrix, schedule, revision and preflight proof to the printed directory, with `readout.json` and `lookahead.json` under each model's `four-die-lookahead/` folder. Qualification replays a reference policy to a verified receipt for every task; it incurs no model calls.

To complete the four credit-interrupted Opus tasks from the first run, use:

```bash
tasks=(opus --tasks AT-6c99b20c12c3 AT-ae81ca008b92 AT-061553ae7b81 AT-74fd14bcc912) &&
./examples/mindtrial/artifact-transfer-run.sh --four-die-lookahead-preflight "${tasks[@]}" &&
source "$HOME/MindTrial/.secrets" &&
MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --four-die-lookahead "${tasks[@]}"
```

The rerun creates a fresh output directory. It qualifies all eight pairs and submits just the listed games, in their original order with their original seeds and Opus profile. Its paired counts describe only the rerun. For the final comparison, retain both directories and replace the four pre-action credit errors by matching model and task ID.

## Reproduce the candidate search

Of the 1,000,000 random-mode seeds from 50,000 through 1,049,999, 1,180 required three blanks and had no guaranteed fixed three-die panel. Among these, 659 had a unique safe favorite and 59 had a unique unsafe favorite. In 38 of the latter the installed reading exposed the loss of guarantee. The 59 conflict seeds represented 59 distinct decision structures; the 38 exposed cases therefore also had distinct structures. These counts describe the scanned seeds. It filters for adaptive depth three, rejects any setup admitting a fixed three-die solution, and retains setups with a unique favorite. Fixture selection used public structure and the installed-branch criteria above. The frozen fixtures are a targeted selection; prevalence of failure on them cannot be extrapolated to random games. Run from the repository root:

```bash
uv run --frozen --python 3.14.7 python scripts/analyze_four_die_policy.py --scan 50000 1050000 > /tmp/nexus-lookahead-candidates.json
```
